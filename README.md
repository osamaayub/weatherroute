# WeatherRoute

WeatherRoute is a full-stack decision-support demo for comparing truck routes using forecast weather, estimated checkpoint arrival times, and cargo weight. It generates route alternatives, evaluates weather risk along each route, and presents the comparison on an interactive map.

> **Scope:** This project is an assessment/demo application, not a safety-certified dispatch system. Forecasts and routes depend on third-party data and must not be treated as operational guarantees.

## Contents

- [Capabilities](#capabilities)
- [Architecture](#architecture)
- [Risk and recommendation model](#risk-and-recommendation-model)
- [Data providers and privacy](#data-providers-and-privacy)
- [Quick start](#quick-start)
- [HTTP API](#http-api)
- [Project layout](#project-layout)
- [Continuous integration](#continuous-integration)
- [Validation](#validation)
- [Troubleshooting](#troubleshooting)
- [Production considerations](#production-considerations)

## Capabilities

- Collects origin, destination, departure date/time, load weight, and checkpoint interval.
- Returns exactly three distinct driving routes on success. If the routing provider returns fewer or duplicate alternatives, the backend searches an expanded, bounded set of waypoint routes rather than duplicating a route.
- Samples hourly wind, rain, and snowfall forecasts at 10-, 25-, or 50-mile route checkpoints, using the estimated arrival time at each checkpoint.
- Applies the assessment's weather thresholds and load-dependent wind rules.
- Ranks routes by severe-risk miles, high-risk miles, average risk, then travel duration.
- Displays route geometry, checkpoint conditions and ETAs, route summaries, turn-by-turn directions, and a risk-colored weather corridor on a Leaflet map.
- Provides a 0–48-hour forecast offset slider. Changing the offset shifts the weather sampling time while retaining the estimated route ETAs.

## Architecture

```mermaid
flowchart LR
    Browser["React + TypeScript UI"] -->|"POST /api/trips/analyze/"| Django["Django API"]
    Django --> Analysis["Trip analysis service"]
    Analysis --> Geocoding["Nominatim geocoding"]
    Analysis --> Routing["OSRM routing"]
    Analysis --> Weather["Open-Meteo forecasts"]
    Analysis --> Risk["Risk classification and route ranking"]
    Risk --> Django
    Django -->|"Routes, checkpoints, summaries"| Browser
    Browser --> Map["Leaflet map and heatmap"]
```

### Request lifecycle

1. The browser validates the form and sends a JSON trip request to Django.
2. Django validates and normalizes the inputs, then geocodes the endpoints.
3. The routing provider returns driving routes; the backend attempts waypoint alternatives if needed and filters geometrically similar routes.
4. For each route, the service estimates checkpoint positions and ETAs from routing-step durations. It then requests hourly weather for those coordinates and arrival times.
5. The domain layer classifies checkpoint risk, assigns each checkpoint's risk to the following road segment, calculates route summaries, and sorts the results.
6. The browser renders the returned routes, risk corridors, summaries, checkpoints, and directions.

The map is loaded on demand after route results are available. The project uses TypeScript for the frontend and separates React app composition, trip features, map features, and shared utilities. Django separates HTTP validation, domain rules, orchestration, and external providers.

## Risk and recommendation model

Wind, rain, and snow are classified independently at each checkpoint. The highest of those three classifications is the checkpoint's final risk. Lower bounds are inclusive for Moderate, High, and Severe; the exact top of the Severe band remains Severe where the assessment specifies `1.00 in/hr` rain or `3.0 in/hr` snow.

| Condition | Low | Moderate | High | Severe | No Travel |
|---|---:|---:|---:|---:|---:|
| Wind | `<25 mph` | `≥25 and <35 mph` | `≥35 and <45 mph` | `≥45 and <55 mph`* | `≥55 mph`* |
| Rain | `<0.10 in/hr` | `≥0.10 and <0.25 in/hr` | `≥0.25 and <0.50 in/hr` | `≥0.50 and ≤1.00 in/hr` | `>1.00 in/hr` |
| Snow | `<0.5 in/hr` | `≥0.5 and <1.0 in/hr` | `≥1.0 and <2.0 in/hr` | `≥2.0 and ≤3.0 in/hr` | `>3.0 in/hr` |

The wind bands marked `*` are adjusted by load weight as follows:

- Wind `≥55 mph`: **No Travel**, regardless of load.
- Wind `≥45 and <55 mph`: **No Travel** when load is `>30,000 lb`; otherwise **Severe**.
- Wind `≥35 and <45 mph`: **Severe** when load is `>40,000 lb`; otherwise **High**.
- Wind below `35 mph`: use the base wind bands in the table; load does not change these bands.

The route summary assigns each checkpoint's risk to the road miles from that checkpoint up to the next one. Average risk is distance-weighted on a 0–4 scale: Low `0`, Moderate `1`, High `2`, Severe `3`, No Travel `4`.

Routes are sorted lexicographically by:

1. Fewest severe-risk miles.
2. Fewest high-risk miles.
3. Lowest distance-weighted average risk.
4. Shortest estimated travel duration.

The first route in that ordering is marked as recommended. This is a deterministic implementation of the assessment's priorities, not a substitute for driver or dispatcher judgment.

Open-Meteo returns wind in mph when requested, liquid precipitation in millimeters, and snowfall in centimeters. The backend combines rain and showers, converts liquid precipitation to inches per hour, converts snowfall to inches per hour, and applies the risk thresholds to those normalized values.

Weather requests are serialized within each application instance to avoid self-generated bursts against the public forecast API. HTTP `429` responses are retried up to two times with bounded delays; persistent rate limits are returned as explicit provider errors. This per-instance protection cannot coordinate across multiple serverless instances.

## Data providers and privacy

| Provider | Use |
|---|---|
| [Nominatim](https://nominatim.openstreetmap.org/) | Geocodes origin and destination text. |
| [OSRM](https://project-osrm.org/) | Returns driving routes, route geometry, durations, and directions. |
| [Open-Meteo](https://open-meteo.com/) | Supplies hourly wind, rain, showers, and snowfall forecasts. |
| [OpenStreetMap](https://www.openstreetmap.org/) | Supplies map tiles and map data attribution. |

The demo uses public provider endpoints and does not require API keys. Provider availability, coverage, rate limits, acceptable-use policies, and forecast horizons apply. The routing service may be unable to produce three distinct paths for some endpoint pairs; in that case the API returns a provider error rather than inventing duplicate alternatives. No application can produce three valid routes when the endpoints are disconnected, the route is not drivable, or the provider is unavailable.

Trip analysis is stateless: this application has no accounts, saved trips, or trip-history database. It sends endpoint text and route coordinates to the providers listed above as needed to fulfill a request. Django's SQLite configuration is in-memory and is not used to persist trips.

## Quick start

### Prerequisites

- Python 3.10 or later.
- Node.js 22 or later and npm.
- Internet access to reach the geocoding, routing, and weather providers.

### 1. Start the Django API

From the repository root, open a terminal:

**Windows PowerShell**

```powershell
Set-Location backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py runserver 127.0.0.1:8000
```

**macOS/Linux**

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py runserver 127.0.0.1:8000
```

### 2. Start the frontend

In a second terminal, from the repository root:

```bash
cd frontend
npm ci
npm run dev
```

Open the local URL printed by Vite. Its development server proxies `/api` requests to Django at `http://127.0.0.1:8000`; both processes must remain running.

No environment file is required for local development. The Vite proxy target is configured in `frontend/vite.config.ts`.

## HTTP API

### `GET /api/health/`

Returns `{"status":"ok"}` when the Django process is available.

### `POST /api/trips/analyze/`

Request body:

| Field | Type | Constraints |
|---|---|---|
| `origin` | string | Required location text. |
| `destination` | string | Required location text. |
| `departure_at` | ISO 8601 string | Required; a timezone is recommended. Naive timestamps are interpreted as UTC. |
| `load_weight_lb` | number | Greater than 0 and no more than 200,000 lb. |
| `interval_miles` | integer | `10`, `25`, or `50`. |
| `forecast_offset_hours` | integer | `0` through `48`; defaults to `0`. |

Example:

```json
{
  "origin": "Chicago, IL",
  "destination": "Denver, CO",
  "departure_at": "2026-12-10T14:00:00Z",
  "load_weight_lb": 42000,
  "interval_miles": 25,
  "forecast_offset_hours": 0
}
```

Successful responses include the normalized endpoint labels, checkpoint interval, forecast offset, and ranked routes. Each route includes its distance, duration, ETA, GeoJSON coordinate pairs (`[longitude, latitude]`), checkpoints, directions, risk summary, and recommendation flag. See `frontend/src/features/trips/types.ts` for the shared response model.

The API returns `400` for invalid input, unresolvable locations, or when no drivable route is found. It returns `502` for upstream failures, unavailable forecast data, or when the routing provider cannot supply three distinct routes. Provider errors are surfaced to the client rather than replaced with synthetic results.

## Project layout

```text
backend/
  api/
    domain/       Risk classification and route summaries
    providers/    Geocoding, routing, and weather integrations
    services/     Trip orchestration and per-route analysis
    tests/        Backend unit and API tests
    serializers.py
    views.py
  weatherroute/   Django configuration and URL mounting
frontend/
  src/
    app/          Page composition and map panel
    features/
      map/        Leaflet route and heatmap components
      trips/      Forms, route comparison, API client, and types
    hooks/        Shared React hooks
    lib/          Shared HTTP and browser utilities
.github/
  workflows/      Automated backend and frontend checks
vercel.json       Vercel Services and public route configuration
```

## Continuous integration

The GitHub Actions workflow at `.github/workflows/ci.yml` runs on pushes to `main`, pull requests, and manual dispatch. It keeps backend and frontend validation in separate jobs:

- **Backend:** Django tests and configuration checks on Python 3.10 and 3.12.
- **Frontend:** TypeScript type checking and production builds on Node.js 22 and 24.

A failed job blocks a green CI result; open the failed job in the GitHub Actions tab and inspect the first failing step. This workflow validates code only. It does not deploy the application or perform live availability checks against external providers.

## Validation

Run the backend tests and Django configuration check:

```powershell
Set-Location backend
python manage.py test api
python manage.py check
```

Run the frontend type check and production build:

```powershell
Set-Location frontend
npm run typecheck
npm run build
```

## Deploying to Vercel

The root `vercel.json` configures two Vercel Services: the Vite frontend and the Django WSGI backend. `/api/*` requests are routed to Django; all other requests go to the frontend. Vercel Services are currently a beta feature. See the [Vercel Services documentation](https://vercel.com/docs/services) and [Django deployment guide](https://vercel.com/docs/frameworks/full-stack/django).

1. Import `osamaayub/weatherroute` into Vercel and keep the project root set to the repository root. Do not select `frontend/` or `backend/` as the project's root directory.
2. Before deploying, add `DJANGO_SECRET_KEY` as a Vercel environment variable for Production and Preview. Generate a value locally with `python -c "import secrets; print(secrets.token_urlsafe(50))"` and enter it directly in Vercel; do not commit it or paste it into chat.
3. Enable Vercel system environment variables so Django can allow the deployment host. If you use a custom domain, add its hostname to `DJANGO_ALLOWED_HOSTS` as a comma-separated value (hostnames only, no scheme).
4. Deploy from the Vercel dashboard or run `npx vercel@latest` from the repository root after authenticating and linking the project.
5. Verify the deployment at `/api/health/`, then submit a sample trip and confirm both route results and map assets load.

On Vercel, `DEBUG` defaults to `False`; Django refuses to start without `DJANGO_SECRET_KEY` in that mode. The frontend calls the same-origin `/api` path, so no public backend URL or CORS configuration is needed. The backend uses in-memory SQLite only and does not persist trips. Function duration and public provider rate limits still apply.

## Troubleshooting

Use this sequence to isolate the failing layer before changing code:

1. **Check the API process.** Open `http://127.0.0.1:8000/api/health/`. A `200` response confirms Django is running; it does not verify external provider availability.
2. **Check the frontend process.** Confirm the Vite URL is open and both Vite and Django terminals are still running.
3. **Inspect the failure surface.** Read the message in the UI, the Django terminal output, and the browser's developer-console/network panel. The API returns structured errors rather than substituting fake route or weather data.
4. **Classify and recover** using the table below. Avoid repeated rapid retries against public providers.

| Symptom | Likely cause | Recovery |
|---|---|---|
| Browser reports a fetch/network error | Django is stopped, or the Vite proxy cannot reach port `8000`. | Start Django from `backend` with `python manage.py runserver 127.0.0.1:8000`. Confirm `/api/health/` responds, then retry in the browser. If using another backend port, update the proxy in `frontend/vite.config.ts` to match. |
| API returns `400` | Invalid trip input, an unrecognized location, or no drivable route. | Check both locations, departure time, positive load weight, and an interval of 10, 25, or 50 miles. Try a more specific city/state or another endpoint if geocoding/routing cannot resolve the request. |
| API returns `502` | Routing or weather provider timeout, outage, unavailable forecast, persistent rate limiting (`429`), or insufficient distinct routes. | Check internet access and provider availability/usage policies. Rate limits receive bounded automatic retries; if they persist, wait briefly before retrying. For a forecast-window error, choose a departure or forecast offset supported by the available data. The app intentionally does not generate synthetic results. |
| Map tiles are blank or incomplete | OpenStreetMap tile service or browser network access is unavailable. | Check the browser network panel and internet connection. Route analysis may still succeed independently of map tile loading. |
| CI fails on a pull request or push | A backend test/check, frontend type check, or build failed. | Open the failing GitHub Actions job, reproduce its command from [Validation](#validation), fix the first failure, and push the update. |
| Dependencies fail to install | Package registry/network issue or local dependency state is stale. | Confirm registry access. For frontend installs, retry `npm ci` from `frontend`; it recreates dependencies from the committed lockfile. For Python, activate the backend virtual environment and rerun `python -m pip install -r requirements.txt`. |

If a provider remains unavailable, do not treat an old result as a current forecast. Retry after the provider recovers or use another trip/departure time; this demo has no provider failover or persistent result cache.

## Production considerations

This repository is configured for local development and assessment use, not production deployment. Before deploying:

- Set `DEBUG=False`, load a unique Django `SECRET_KEY` from a secret manager, and configure `ALLOWED_HOSTS` for the deployment.
- Configure HTTPS, CORS/CSRF policy, request limits, provider timeouts, observability, and appropriate error handling.
- Confirm each provider's current usage policy and capacity; public demo endpoints are not a production service-level guarantee.
- Add an explicit deployment configuration, production server, and health monitoring for the chosen hosting platform.
- Add the production canonical URL, social preview image, sitemap, and robots policy to the frontend metadata.
- Reassess whether trip data retention, authentication, or a persistent database is required by the product's privacy and operational requirements.

WeatherRoute intentionally has no persistent database today because its current scope does not include users or saved trip history.
