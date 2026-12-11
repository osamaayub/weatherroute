# Architecture

## Goals and non-goals

**Goals:** correct risk logic, three genuinely different routes, ETA-aware weather, a responsive map, and a codebase a reviewer can read in one sitting.

**Non-goals:** user accounts, saved trips, truck-legal routing, guaranteed provider uptime.

## System overview

```mermaid
sequenceDiagram
    participant UI as React UI
    participant V as Django view
    participant T as trip_analysis
    participant R as route_analysis
    participant P as providers
    UI->>V: POST /api/trips/analyze/
    V->>V: parse and validate request
    V->>T: analyze_trip_data()
    T->>P: geocode origin, destination (Nominatim)
    T->>P: fetch_routes (OSRM, waypoint fallback)
    loop each of 3 routes
        T->>R: analyze_route()
        R->>R: checkpoints + ETAs from step durations
        R->>P: fetch_weather (Open-Meteo, 40 points per call)
        R->>R: classify, summarise
    end
    T->>T: rank, mark recommended
    V-->>UI: 200 routes, checkpoints, directions, summaries
    Note over UI,V: Slider move (debounced 500 ms)
    UI->>V: POST /api/trips/forecast/ (existing checkpoints + offset)
    V-->>UI: re-scored checkpoints, summaries, recommendation
```

## Backend layers

| Layer | Path | Responsibility | Depends on |
|---|---|---|---|
| HTTP | `views.py`, `serializers.py` | Parse JSON, validate, map exceptions to status codes | services |
| Services | `services/` | Orchestrate one use case: geocode, route, checkpoint, fetch weather, rank | domain, providers |
| Domain | `domain/risk.py` | Pure functions: classify a checkpoint, summarise a route | nothing |
| Providers | `providers/` | One module per external API; retries, timeouts, `ProviderError` | stdlib only |

The domain layer has no I/O and no Django imports, which is why the risk rules can be tested exhaustively without mocks.

## Design decisions

### Stateless API, no database
There are no users or saved trips, so there is nothing to persist. Django runs with an in-memory SQLite stub. This keeps the service horizontally scalable and deployable as a serverless function.

### Forecast slider re-scores instead of re-routing
`/api/trips/forecast/` receives the checkpoints the client already has and only fetches weather. Routing and geocoding are the slow, rate-limited calls; avoiding them makes the slider usable. The client also caches the last three full analyses for five minutes.

Trade-off: the server trusts client-supplied checkpoints. They are bounds-checked (three routes, 2 to 500 checkpoints each, valid coordinates, monotonic distances), but a client could submit a route it invented. Acceptable for a stateless demo; a production system would sign or store the route.

### Slider semantics
The offset shifts the **forecast time**, not the departure: each checkpoint is evaluated at `eta + offset`. It answers "what will conditions be along this route N hours later?" ETAs shown in the UI stay those of the original departure.

### Three distinct routes, never duplicates
OSRM often returns one or two alternatives. The fallback generates up to 24 waypoints at 20/40/60/80% of the trip, offset 5/15/30% of the straight-line distance (capped at 100 miles) on both sides, and routes through them. A candidate is kept only if its average separation from every accepted route, sampled at 10% intervals, is at least `clamp(1.5% of length, 0.5, 15)` miles. If three cannot be found, the API returns `502` rather than padding with a near-duplicate.

### ETAs from step durations
OSRM step durations are distributed linearly within each step. This places a checkpoint 25 miles into a congested city leg much later than distance alone would suggest.

### Errors are explicit
No synthetic weather and no cached stale forecasts. A provider failure returns `502` with the provider's message. A user-correctable problem (unknown place, invalid input, departure out of window) returns `400`.

## Frontend

- `features/trips` owns the form, API client, response validation, in-memory cache and the `useTripAnalysis` hook (request cancellation via `AbortController`, debounced slider).
- `features/map` is lazy-loaded after the first result, which keeps the initial bundle small.
- The heatmap is built from checkpoint risk along each route. It is a route corridor, not a gridded regional forecast.

## Known limitations

| Limitation | Impact | Path forward |
|---|---|---|
| OSRM car profile | No truck restrictions; car-speed ETAs | Self-hosted OSRM truck profile, or openrouteservice `driving-hgv` |
| Nearest-hour weather | Up to 30 minutes of timing error per checkpoint | Interpolate between adjacent hours |
| Sequential waypoint fallback | Worst case 24 OSRM calls; with a slow provider this can approach Vercel's 60 s limit | Parallelise candidate requests, add an overall time budget |
| Per-process rate limiting | Serverless instances do not coordinate; Nominatim's 1 req/s policy is not enforced | Shared cache and limiter (Redis), or a paid geocoder |
| Lexicographic ranking | 0.1 fewer Severe miles beats a much shorter route | Tolerances or a weighted cost, if the product wants it |
| Naive timestamps treated as UTC | A client omitting the offset gets shifted forecasts | Reject naive timestamps (the bundled UI always sends UTC) |
| Broad exception mapping | `KeyError`/`TypeError` inside services surface as `400`, which can mask server bugs | Raise typed validation errors; let unexpected errors return `500` |
