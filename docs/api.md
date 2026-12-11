# API

Base path `/api/`. JSON in, JSON out. CSRF is disabled on these endpoints because the API is stateless and cookie-free. The TypeScript response model in `frontend/src/features/trips/types.ts` is the reference schema.

## `GET /api/health/`

Liveness only. Does not check providers.

```json
{"status": "ok"}
```

## `POST /api/trips/analyze/`

Builds three routes and scores them.

### Request

```json
{
  "origin": "Chicago, IL",
  "destination": "Denver, CO",
  "departure_at": "2026-12-12T14:00:00Z",
  "load_weight_lb": 42000,
  "interval_miles": 25,
  "forecast_offset_hours": 0
}
```

| Field | Rules |
|---|---|
| `origin`, `destination` | Non-empty free text, geocoded with Nominatim |
| `departure_at` | ISO 8601. Send an offset; naive values are read as UTC. Must be no more than 1 hour in the past and no more than 10 days ahead |
| `load_weight_lb` | `> 0` and `≤ 200000` |
| `interval_miles` | `10`, `25` or `50` |
| `forecast_offset_hours` | Integer `0` to `48`. Default `0` |

### Response (abridged)

```json
{
  "origin_label": "Chicago",
  "destination_label": "Denver",
  "checkpoint_interval_miles": 25,
  "forecast_offset_hours": 0,
  "routes": [
    {
      "id": "route-1",
      "name": "Route 1",
      "recommended": true,
      "distance_miles": 1003.4,
      "duration_seconds": 54120,
      "eta": "2026-12-13T05:02:00+00:00",
      "geometry": [[-87.63, 41.88], "..."],
      "checkpoints": [
        {
          "distance_miles": 25.0,
          "latitude": 41.79,
          "longitude": -88.15,
          "eta": "2026-12-12T14:31:10+00:00",
          "forecast_at": "2026-12-12T14:31:10+00:00",
          "weather": {"wind_mph": 18.2, "rain_in_hr": 0.0, "snow_in_hr": 0.12},
          "risk": "low"
        }
      ],
      "directions": [{"instruction": "Turn left onto I-88", "distance_miles": 3.1, "duration_seconds": 190, "eta": "...", "latitude": 41.8, "longitude": -88.0}],
      "summary": {
        "low_miles": 950.0, "moderate_miles": 53.4, "high_miles": 0.0,
        "severe_miles": 0.0, "no_travel_miles": 0.0,
        "average_risk": 1.053, "dominant_risk": "moderate"
      }
    }
  ]
}
```

Routes are returned in recommendation order. Coordinates are `[longitude, latitude]` (GeoJSON order). Risk levels are `low`, `moderate`, `high`, `severe`, `no_travel`. See [risk-model.md](risk-model.md) for how they are derived.

## `POST /api/trips/forecast/`

Re-scores existing routes for a new forecast offset without re-routing. Used by the slider.

### Request

```json
{
  "load_weight_lb": 42000,
  "forecast_offset_hours": 12,
  "routes": [
    {
      "id": "route-1",
      "distance_miles": 1003.4,
      "duration_seconds": 54120,
      "checkpoints": [
        {"distance_miles": 0, "latitude": 41.88, "longitude": -87.63, "eta": "2026-12-12T14:00:00+00:00"}
      ]
    }
  ]
}
```

| Field | Rules |
|---|---|
| `routes` | Exactly 3, unique `id` (≤ 64 chars) |
| `distance_miles` | `> 0` and `≤ 10000` |
| `duration_seconds` | Positive integer |
| `checkpoints` | 2 to 500 per route, distances non-decreasing and within the route length, valid coordinates |

### Response

`forecast_offset_hours` plus, per route: `id`, `distance_miles`, `duration_seconds`, `checkpoints`, `summary`, `recommended`. Routes are re-ranked; the recommendation can change.

## Errors

All errors use one shape:

```json
{"error": "Human-readable message suitable for display."}
```

| Status | Meaning | Examples |
|---|---|---|
| `400` | Fix the request | Invalid JSON, out-of-range field, unknown place, no drivable route, departure outside the window |
| `405` | Wrong method | `GET` on a `POST` endpoint |
| `502` | Upstream problem, retry later | Provider timeout or outage, persistent `429`, forecast hour missing, fewer than three distinct routes |

Provider calls time out after 30 s. HTTP `429` is retried up to twice, honouring `Retry-After` (capped at 5 s).
