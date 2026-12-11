# WeatherRoute

Weather-aware route comparison for trucks. Given an origin, destination, departure time and load weight, WeatherRoute builds three distinct driving routes, forecasts wind, rain and snow at the time the truck reaches each checkpoint, scores every checkpoint against fixed risk thresholds and recommends the safest route.

Stack: Django 5 (stateless JSON API, no database), React 18 + TypeScript + Vite, Leaflet. Data from OSRM, Nominatim and Open-Meteo. No API keys.

> WeatherRoute is an assessment project, not a certified dispatch or safety system. Treat its output as decision support, not a go/no-go authority.

## Documentation

| Document | Read it for |
|---|---|
| [docs/architecture.md](docs/architecture.md) | Request flow, module boundaries, design decisions, known limitations |
| [docs/risk-model.md](docs/risk-model.md) | Thresholds, boundary handling, load rules, mileage maths, ranking |
| [docs/api.md](docs/api.md) | Endpoint contracts, validation rules, error codes |
| [docs/operations.md](docs/operations.md) | Deployment, configuration, CI, troubleshooting |

## How it works

```mermaid
flowchart LR
    UI["React UI"] -->|"POST /api/trips/analyze/"| API["Django API"]
    UI -->|"POST /api/trips/forecast/ (slider)"| API
    API --> Geo["Nominatim<br/>geocoding"]
    API --> Route["OSRM<br/>routes + step durations"]
    API --> Wx["Open-Meteo<br/>hourly forecast"]
    API --> Domain["Risk classification<br/>and ranking"]
```

1. Geocode both endpoints.
2. Ask OSRM for up to three alternatives. If fewer than three are geometrically distinct, route through generated side waypoints until three are found, or fail with `502`. Duplicates are never returned.
3. Place a checkpoint at mile 0, every 10, 25 or 50 miles, and at the destination. Each checkpoint's ETA comes from OSRM's per-step durations, so slow urban stretches and fast highway stretches are timed correctly.
4. Fetch the hourly forecast at each checkpoint for its ETA plus the slider offset (0 to 48 hours).
5. Classify wind, rain and snow separately and take the worst. Apply the load-weight rules to wind.
6. Each checkpoint's level covers the road up to the next checkpoint. Sum the miles per level and rank by **No Travel miles, Severe miles, High miles, average risk, duration**. The first route is recommended.

Moving the forecast slider calls `/api/trips/forecast/` with the existing checkpoints. Routes are re-scored, not rebuilt.

## Quick start

Requirements: Python 3.10+, Node.js 22+, internet access.

```bash
# Terminal 1: API on http://127.0.0.1:8000
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py runserver 127.0.0.1:8000

# Terminal 2: UI (Vite proxies /api to port 8000)
cd frontend
npm ci
npm run dev
```

No `.env` file is needed for local development.

## Verify

```bash
cd backend && python manage.py test api && python manage.py check
cd frontend && npm run typecheck && npm run build
```

CI runs the same commands on every push and pull request (Python 3.10 and 3.12, Node 22 and 24).

## Repository layout

```text
backend/
  api/
    domain/       Pure risk rules and route summaries. No I/O.
    providers/    HTTP clients for OSRM, Nominatim, Open-Meteo. Retries and error mapping.
    services/     Orchestration: trip analysis, per-route checkpoints, forecast refresh.
    serializers.py, views.py, urls.py
    tests/        Unit and API tests. External calls are mocked.
  weatherroute/   Django settings, URLs, WSGI entry point
frontend/src/
  app/            Page composition and map panel
  features/trips/ Form, route comparison, API client, response cache, types
  features/map/   Leaflet route layers and risk heatmap
  hooks/, lib/    Shared hooks and HTTP client
docs/             Architecture, risk model, API, operations
vercel.json       Two Vercel services: frontend and Django backend
```

## Known limitations

Short list. Reasoning is in [docs/architecture.md](docs/architecture.md#known-limitations).

- OSRM's public server uses a car profile. Truck restrictions (height, weight, hazmat) and truck speeds are not modelled.
- Weather is read at the nearest forecast hour, not interpolated between hours.
- Departures must be within the next 10 days so the trip plus the 48-hour offset fits in Open-Meteo's forecast window.
- Public providers have rate limits and no SLA. Throttling is per process and does not coordinate across serverless instances.
