# WeatherRoute

[![CI](https://github.com/osamaayub/weatherroute/actions/workflows/ci.yml/badge.svg)](https://github.com/osamaayub/weatherroute/actions/workflows/ci.yml)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)
![Django 5](https://img.shields.io/badge/django-5-blue)
![React 18](https://img.shields.io/badge/react-18-blue)
![TypeScript](https://img.shields.io/badge/typescript-5-blue)

WeatherRoute helps a truck driver choose the safest route between two places. It builds three distinct driving routes, checks the forecast at each checkpoint for the hour the truck will actually be there, scores the risk with load-adjusted wind rules, and recommends one route.

**Live app:** https://weatherroute-two.vercel.app

Built with Django and React for the Spotter full-stack assessment "Weather-Aware Truck Routing".

> [!NOTE]
> This is decision support, not a certified dispatch or safety system.

---

## Contents

- [Features](#features)
- [Quick start](#quick-start)
- [Installation](#installation)
- [Using the app](#using-the-app)
- [How it works](#how-it-works)
- [Risk model](#risk-model)
- [Heatmap and forecast slider](#heatmap-and-forecast-slider)
- [API reference](#api-reference)
- [Testing](#testing)
- [Configuration](#configuration)
- [Deployment](#deployment)
- [Design decisions](#design-decisions)
- [Known limitations](#known-limitations)
- [Troubleshooting](#troubleshooting)
- [Requirements checklist](#requirements-checklist)

---

## Features

- **Three distinct routes.** OSRM alternatives are filtered so no two routes are near-copies. If fewer than three remain, the backend routes through generated side waypoints until it has three.
- **ETA-aware weather.** Each checkpoint's arrival time comes from OSRM's per-step durations, so slow city legs and fast highway legs are timed correctly.
- **Risk scoring from the brief.** Wind, rain and snow are rated separately, load weight raises wind risk, and the worst factor wins.
- **Clear recommendation.** Routes are ranked by No Travel miles, Severe miles, High miles, average risk, then travel time.
- **Map and heatmap.** Risk-coloured route lines, clickable checkpoints, a risk heatmap along each corridor and turn-by-turn directions.
- **0 to 48 hour slider.** Re-scores the same routes against later forecasts in one fast call, without rebuilding them.
- **No setup.** No API keys, no database, no accounts.

**Stack:** Django 5 (stateless JSON API) · React 18 + TypeScript + Vite 6 · Tailwind CSS 4 · Leaflet · Nominatim (geocoding) · OSRM (routing) · Open-Meteo (weather) · GitHub Actions · Vercel

---

## Quick start

You need **Python 3.10+** and **Node.js 22+**. Run the backend and the frontend in two terminals.

```bash
git clone https://github.com/osamaayub/weatherroute.git
cd weatherroute
```

```bash
# Terminal 1: backend on http://127.0.0.1:8000
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py runserver 127.0.0.1:8000
```

```bash
# Terminal 2: frontend on http://localhost:5173
cd frontend
npm ci
npm run dev
```

Open http://localhost:5173 and click **Compare routes**.

On Windows, or if any step fails, follow [Installation](#installation).

---

## Installation

### Prerequisites

| Tool | Version | Check |
|---|---|---|
| [Git](https://git-scm.com/downloads) | any recent | `git --version` |
| [Python](https://www.python.org/downloads/) | 3.10 or newer | `python3 --version` (Windows: `python --version`) |
| [Node.js](https://nodejs.org/) | 22 or newer, includes npm | `node --version` |

The app calls public geocoding, routing and weather services, so it needs internet access while running.

**Platform notes**

- **Windows:** tick *Add python.exe to PATH* in the Python installer. If typing `python` opens the Microsoft Store, Python is not on your PATH.
- **macOS:** `brew install git python@3.12 node`
- **Ubuntu / Debian:** `sudo apt install git python3 python3-venv python3-pip`. Install Node 22 from nodejs.org or with `nvm install 22`, because the Ubuntu package is too old.

### Backend

The backend is a Django API with one dependency, Django itself. There is no database, so `migrate` is not needed.

**macOS / Linux**

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python manage.py runserver 127.0.0.1:8000
```

**Windows (PowerShell)**

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py runserver 127.0.0.1:8000
```

If PowerShell reports that running scripts is disabled, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned` and activate again. In Command Prompt, activate with `.venv\Scripts\activate.bat` instead.

You should see `Starting development server at http://127.0.0.1:8000/`. The development server warning is expected.

### Frontend

In a second terminal, from the repository root:

```bash
cd frontend
npm ci        # installs the exact versions in package-lock.json
npm run dev
```

During development, Vite forwards every `/api/...` call to Django on port 8000 (see `frontend/vite.config.ts`). That is why both servers must be running, and why no CORS setup or `.env` file is needed.

### Verify

| Open | Expected |
|---|---|
| http://127.0.0.1:8000/api/health/ | `{"status": "ok"}` from Django |
| http://localhost:5173/api/health/ | The same response, through the Vite proxy |
| http://localhost:5173 | The app. **Compare routes** shows three route cards and a map |

To stop a server press `Ctrl + C`. To uninstall, delete `backend/.venv/` and `frontend/node_modules/`. Nothing is installed globally.

---

## Using the app

1. **Enter the trip.** The form opens with a sample: Chicago, IL to Denver, CO, 24,000 lb, a check every 25 miles, departing now.
   - Places: anything OpenStreetMap knows. "City, ST" works best.
   - Departure: from one hour ago up to 10 days ahead.
   - Load: above 0 and up to 200,000 lb.
   - Weather check: every 10, 25 or 50 miles.
2. **Compare the routes.** Each card shows distance, duration, ETA, miles at each risk level and the average risk. The recommended route is tagged **BEST**. Click a card to highlight that route on the map.
3. **Inspect the map.** Route lines are coloured by risk. Click a checkpoint for its ETA, wind, rain, snow and risk level. Turn-by-turn directions are in the side panel.
4. **Move the forecast slider.** It shows conditions on the same routes 0 to 48 hours later. The recommendation can change.

> [!TIP]
> To see risk other than Low, try a mountain or winter route such as Denver, CO to Salt Lake City, UT with a heavy load and 10-mile checks.

---

## How it works

### Architecture

```mermaid
flowchart LR
    UI["React app"] -->|"POST /api/trips/analyze/"| API["Django API"]
    UI -->|"POST /api/trips/forecast/ (slider)"| API
    API --> Geo["Nominatim: place to coordinates"]
    API --> Route["OSRM: routes and step timings"]
    API --> Wx["Open-Meteo: hourly forecast"]
    API --> Domain["Risk rules and ranking"]
```

The backend is split into four layers. Each layer only depends on the ones below it.

| Layer | Location | Responsibility |
|---|---|---|
| HTTP | `api/views.py`, `api/serializers.py` | Parse and validate JSON, map errors to status codes |
| Services | `api/services/` | Run a use case: geocode, route, place checkpoints, fetch weather, rank |
| Domain | `api/domain/risk.py` | Pure functions that classify a checkpoint and summarise a route |
| Providers | `api/providers/` | One client per external API, with timeouts, retries and `ProviderError` |

The domain layer has no I/O and no Django imports, so every risk rule is unit tested without mocks.

### Request flow

```mermaid
sequenceDiagram
    participant UI as React app
    participant API as Django
    participant P as Providers
    UI->>API: POST /api/trips/analyze/
    API->>API: validate request
    API->>P: geocode origin and destination
    API->>P: fetch three distinct routes
    API->>API: place checkpoints and compute ETAs
    API->>P: fetch weather for all checkpoints in one batch
    API->>API: classify, summarise, rank
    API-->>UI: routes, checkpoints, directions, summaries
    Note over UI,API: Slider moves (debounced 500 ms)
    UI->>API: POST /api/trips/forecast/ with existing checkpoints
    API-->>UI: re-scored routes and new recommendation
```

1. **Geocode** the origin and destination with Nominatim. Results are cached in memory.
2. **Route.** Ask OSRM for alternatives and keep only geometrically distinct ones. Two routes count as distinct when their average separation is at least 1.5% of the route length (between 0.5 and 15 miles). If fewer than three remain, try up to 24 side waypoints.
3. **Place checkpoints** at mile 0, every 10, 25 or 50 miles, and at the destination. Each gets an ETA from OSRM's step durations.
4. **Fetch weather** for all three routes in one batched Open-Meteo lookup, 40 points per request, read at the nearest hour to `ETA + slider offset`.
5. **Classify** each checkpoint, add up miles per risk level, rank the routes and flag the first as recommended.

### Project layout

```text
weatherroute/
├── backend/
│   ├── api/
│   │   ├── domain/        risk rules (pure Python)
│   │   ├── providers/     Nominatim, OSRM and Open-Meteo clients
│   │   ├── services/      trip and route analysis
│   │   ├── tests/         backend test suite
│   │   ├── serializers.py request validation
│   │   └── views.py       HTTP endpoints
│   ├── weatherroute/      Django settings, URLs, WSGI
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── app/           page layout, map panel, forecast slider
│       ├── features/trips form, route cards, API client, response cache
│       ├── features/map   Leaflet map and risk heatmap layer
│       └── hooks/, lib/   shared utilities
├── .github/workflows/ci.yml
└── vercel.json
```

---

## Risk model

The rules live in `backend/api/domain/risk.py`. Every rule and every boundary below is covered by tests.

### Thresholds

| Level | Wind (mph) | Rain (in/hr) | Snow (in/hr) |
|---|---|---|---|
| Low | under 25 | under 0.10 | under 0.5 |
| Moderate | 25 to under 35 | 0.10 to under 0.25 | 0.5 to under 1.0 |
| High | 35 to under 45 | 0.25 to under 0.50 | 1.0 to under 2.0 |
| Severe | 45 to under 55 | 0.50 to 1.00 | 2.0 to 3.0 |
| No Travel | 55 or more | over 1.00 | over 3.0 |

Wind is Open-Meteo's sustained `wind_speed_10m` in mph. Rain is `rain + showers` and snow is `snowfall`, converted from mm and cm per hour to inches per hour.

**Boundary decisions.** The brief's ranges share end points ("25-34", "0.10-0.25"), but forecasts are decimals, so each edge needs exactly one owner:

- Lower bounds are inclusive. 35.0 mph is High, and 0.25 in/hr of rain is High.
- The top of Severe is inclusive for rain and snow, because the brief defines No Travel as strictly greater (`> 1.00`, `> 3.0`).
- Wind No Travel starts at 55 mph, as written.

### Load rules

Load weight only affects wind:

| Wind | Load | Result |
|---|---|---|
| 55 mph or more | any | No Travel |
| 45 to under 55 mph | over 30,000 lb | No Travel (otherwise Severe) |
| 35 to under 45 mph | over 40,000 lb | Severe (otherwise High) |

"Over" is literal: exactly 30,000 lb in 50 mph wind is Severe, not No Travel.

The checkpoint level is the worst of the three factors:

```text
level = max(wind level after load rules, rain level, snow level)
```

### From checkpoints to route miles

A checkpoint's level covers the road up to the next checkpoint, so the miles per level always add up to the route length.

```text
checkpoint mile:   0      25      50     62 (destination)
risk level:        Low    High    Low    Low
miles counted:     25     25      12     0     ->  Low 37 mi, High 25 mi
```

Each route summary reports miles at each level, the worst level seen, and a distance-weighted average risk from 1 (all Low) to 5 (all No Travel).

### Recommendation

Routes are sorted by the following keys, and the first one is recommended:

1. Fewest **No Travel** miles
2. Fewest **Severe** miles
3. Fewest **High** miles
4. Lowest **average risk**
5. Shortest **travel time**

> [!IMPORTANT]
> The brief starts the list at Severe miles. No Travel is added in front of it because otherwise a route with 50 miles of No Travel and no Severe miles would beat a route with only 5 Severe miles. This is stricter than the brief, never looser.

### Worked example

A 42,000 lb load reaches a checkpoint forecast at 41 mph wind, 0.05 in/hr rain and 1.2 in/hr snow.

- Wind 41 mph is High on its own, but the load is over 40,000 lb, so wind becomes **Severe**.
- Rain 0.05 in/hr is Low.
- Snow 1.2 in/hr is High.
- The checkpoint is **Severe**. With 25-mile spacing it adds 25 Severe miles to its route.

---

## Heatmap and forecast slider

**Heatmap.** The brief asks for a weather heatmap along the trip corridor. WeatherRoute draws it with a small custom Leaflet layer (`frontend/src/features/map/riskHeatLayer.ts`). Each route is sampled every 5 miles, and each sample is painted as a soft disc in the exact colour of the risk at that point, about 12 miles wide on either side of the road.

Common heatmap plugins such as `leaflet.heat` add up intensity where points overlap. A long all-Low route then shows as yellow or orange, which tells the driver the wrong thing. The custom layer avoids this. Overlapping discs of the same level keep their colour, and higher levels are painted last so danger is never hidden. The layer redraws once per pan or zoom, skips points outside the view and sits in its own pane under the route lines. Unselected routes are drawn fainter.

**Slider.** The slider asks one question: what will conditions be along these same routes N hours later? Routes are not rebuilt. The frontend sends the existing checkpoints to `POST /api/trips/forecast/`, and the backend re-reads the forecast at `ETA + N hours` and re-ranks. Slider input is debounced by 500 ms, in-flight requests are cancelled, and recent results are cached in the browser for five minutes. If a refresh fails, the current routes stay on screen with an error message and a **Try again** button.

---

## API reference

All endpoints are under `/api/`. Requests and responses are JSON. Errors always look like `{"error": "message"}`.

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/api/health/` | Liveness check |
| `POST` | `/api/trips/analyze/` | Build three routes and score them |
| `POST` | `/api/trips/forecast/` | Re-score existing routes for a new forecast hour |

### `POST /api/trips/analyze/`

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
| `origin`, `destination` | Non-empty text |
| `departure_at` | ISO 8601 with a timezone (values without one are read as UTC). From 1 hour ago to 10 days ahead |
| `load_weight_lb` | Above 0 and up to 200,000 |
| `interval_miles` | 10, 25 or 50 |
| `forecast_offset_hours` | Whole number from 0 to 48. Optional, default 0 |

The response lists three routes, safest first. Exactly one has `"recommended": true`. Abridged:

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
      "distance_miles": 1004.4,
      "duration_seconds": 64080,
      "eta": "2026-12-13T07:48:00+00:00",
      "geometry": [[-87.63, 41.88], "..."],
      "checkpoints": [
        {
          "distance_miles": 25.0,
          "latitude": 41.79,
          "longitude": -88.15,
          "eta": "2026-12-12T14:31:10+00:00",
          "forecast_at": "2026-12-12T14:31:10+00:00",
          "weather": { "wind_mph": 18.2, "rain_in_hr": 0.0, "snow_in_hr": 0.12 },
          "risk": "low"
        }
      ],
      "directions": [
        { "instruction": "Turn left onto I-88", "distance_miles": 3.1, "duration_seconds": 190, "eta": "...", "latitude": 41.8, "longitude": -88.0 }
      ],
      "summary": {
        "low_miles": 1004.4, "moderate_miles": 0, "high_miles": 0,
        "severe_miles": 0, "no_travel_miles": 0,
        "average_risk": 1.0, "dominant_risk": "low"
      }
    }
  ]
}
```

Coordinates in `geometry` are `[longitude, latitude]`. Risk values are `low`, `moderate`, `high`, `severe` and `no_travel`. The full TypeScript model is in `frontend/src/features/trips/types.ts`.

### `POST /api/trips/forecast/`

Used by the slider. It takes the checkpoints from an earlier analysis and a new offset:

```json
{
  "load_weight_lb": 42000,
  "forecast_offset_hours": 12,
  "routes": [
    {
      "id": "route-1",
      "distance_miles": 1004.4,
      "duration_seconds": 64080,
      "checkpoints": [
        { "distance_miles": 0, "latitude": 41.88, "longitude": -87.63, "eta": "2026-12-12T14:00:00+00:00" }
      ]
    }
  ]
}
```

The request must contain exactly three routes with unique ids, each with 2 to 500 checkpoints in increasing distance order. The response returns each route's `id`, `distance_miles`, `duration_seconds`, `checkpoints`, `summary` and `recommended`, re-ranked.

### Errors

| Status | Meaning | Examples |
|---|---|---|
| `400` | The request needs fixing | Invalid JSON, a value out of range, an unknown place, a departure outside the window |
| `405` | Wrong method | `GET` on a `POST` endpoint |
| `502` | An upstream provider failed | Timeout, outage, repeated rate limiting, no third distinct route |

Provider calls time out after 30 seconds. HTTP 429 responses are retried up to twice, honouring `Retry-After` up to 5 seconds.

---

## Testing

```bash
# Backend: from backend/, with the virtual environment active
python manage.py test api      # unit tests, no network needed
python manage.py check

# Frontend: from frontend/
npm run typecheck
npm run build
```

Backend tests mock every external call, so they run offline. Run a single file with `python manage.py test api.tests.test_risk`, and add `-v 2` to list each test.

| Test file | What it covers |
|---|---|
| `test_risk.py` | Every threshold boundary, load rules, route summaries, directions |
| `test_recommendation.py` | Ranking order, including No Travel first, and the departure window |
| `test_analyze_trip.py` | One batched weather lookup per trip, exactly one recommended route |
| `test_trip_analysis.py` | Checkpoint placement, ETAs from step durations, forecast offset, slider refresh |
| `test_osrm.py` | Three distinct routes, waypoint fallback, duplicate rejection |
| `test_open_meteo.py` | Unit conversion and the requested date range |
| `test_serializers.py`, `test_views.py` | Request validation and HTTP status codes |
| `test_common.py` | HTTP 429 retries and their limit |

**CI.** GitHub Actions runs on every push to `main` and every pull request. The backend job runs the tests and `manage.py check` on Python 3.10 and 3.12. The frontend job runs `npm ci`, the type check and the production build on Node 22 and 24.

**Manual check.** The live providers are not called in CI. Before a release, run the sample trip, confirm three cards with one **BEST**, open a checkpoint popup, move the slider to +48 and submit an empty origin to see a clear error.

---

## Configuration

Local development needs no configuration. These settings only matter when deploying.

| Variable | Default | Purpose |
|---|---|---|
| `DJANGO_SECRET_KEY` | A development key while debug is on | Required in production. Django refuses to start without it when debug is off |
| `DJANGO_DEBUG` | `True` locally, `False` on Vercel | Accepts `1`, `true` or `yes` |
| `DJANGO_ALLOWED_HOSTS` | empty | Extra hostnames, comma-separated, without `https://` |
| `VERCEL_URL`, `VERCEL_PROJECT_PRODUCTION_URL` | Set by Vercel | Added to the allowed hosts automatically |

Generate a secret key with:

```bash
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

Never commit secrets. `.env` files are already in `.gitignore`.

---

## Deployment

### Vercel

`vercel.json` defines two Vercel Services in one project. Requests to `/api/*` go to Django (`weatherroute.wsgi:application`, 60 second limit), and everything else goes to the Vite build. Both share one domain, so no CORS setup is needed.

1. Import the repository in Vercel and keep the **root directory** as the repository root.
2. Add `DJANGO_SECRET_KEY` under **Settings > Environment Variables** for Production and Preview.
3. Enable **Automatically expose System Environment Variables** so Django trusts the Vercel hostname.
4. Deploy. Every push to `main` redeploys.
5. For a custom domain, add it to `DJANGO_ALLOWED_HOSTS` and redeploy.

After deploying, `/api/health/` should return `{"status": "ok"}` and the sample trip should return three routes. Vercel Services is a beta feature; see the [Vercel docs](https://vercel.com/docs/services).

### Self-hosting

```bash
# Frontend: static files in frontend/dist/, serve with Nginx, Caddy or a CDN
cd frontend && npm ci && npm run build

# Backend: a production WSGI server
cd backend
pip install -r requirements.txt gunicorn
export DJANGO_DEBUG=false
export DJANGO_SECRET_KEY="<your key>"
export DJANGO_ALLOWED_HOSTS="your.domain.com"
gunicorn weatherroute.wsgi:application --bind 0.0.0.0:8000 --timeout 60
```

Serve `/api/` from the backend and everything else from `frontend/dist/`, on the same domain.

---

## Design decisions

- **Stateless API, no database.** There are no users or saved trips, so there is nothing to store. The API scales horizontally and runs serverless. The cost is that there is no trip history.
- **The slider re-scores instead of re-routing.** Routing and geocoding are the slow, rate-limited calls, so the slider only re-reads the weather. The server bounds-checks the checkpoints the client sends back but does not sign them.
- **The slider shifts the forecast hour, not the departure.** It answers "what if conditions change later?" in one fast call. The ETAs on the cards stay those of the original departure.
- **One weather batch per trip.** Checkpoints from all three routes go to Open-Meteo together, which cuts the number of upstream requests.
- **Never return duplicate routes.** Three near-identical routes are not three options. Some trips return `502` when no third distinct route exists, and the error says so.
- **ETAs from OSRM step durations,** so checkpoints in slow sections are forecast at realistic times.
- **Errors instead of made-up data.** A safety tool should never show synthetic weather. Provider failures surface as clear errors.
- **A custom heatmap layer** so the heatmap colour always matches the risk level. See [Heatmap and forecast slider](#heatmap-and-forecast-slider).

---

## Known limitations

- **Car routing profile.** Public OSRM routes cars, so there are no truck height, weight or hazmat restrictions, and ETAs use car speeds. A self-hosted OSRM truck profile or openrouteservice `driving-hgv` would fix this.
- **Nearest-hour weather.** Forecasts are read at the nearest whole hour, which can be up to 30 minutes off. Interpolating between hours would remove this.
- **Slow fallback in rare cases.** The waypoint fallback runs up to 24 OSRM calls one after another, which can approach Vercel's 60 second limit. Running candidates in parallel with a time budget would fix this.
- **Rate limiting per process.** Serverless instances do not share a cache or limiter, so Nominatim's one-request-per-second policy is not enforced globally. A shared cache such as Redis, or a paid provider, would fix this.
- **Strict ranking.** Ranking is lexicographic, so 0.1 fewer Severe miles beats a much shorter route. Tolerances or a weighted cost would balance this.
- **Timestamps without a timezone are read as UTC.** The UI always sends UTC, but other API clients should include a timezone.

---

## Troubleshooting

Check each part in order: open http://127.0.0.1:8000/api/health/, then http://localhost:5173/api/health/, then the browser's **Network** tab and the Django terminal.

| Problem | Fix |
|---|---|
| `python3: command not found`, or the Microsoft Store opens | Install Python 3.10+ with *Add to PATH* ticked, then open a new terminal |
| `No module named venv` on Linux | `sudo apt install python3-venv` |
| `Activate.ps1 cannot be loaded` | `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned`, then activate again |
| `No module named django` | Activate the virtual environment, then `pip install -r requirements.txt` |
| `That port is already in use` | Free port 8000, or change both the runserver port and `target` in `vite.config.ts` |
| npm `EBADENGINE` or build errors | Use Node 22+, delete `frontend/node_modules` and run `npm ci` |
| "Cannot reach the WeatherRoute API" in the app | Django is not running. Start it in the other terminal |
| `400` "Could not find ..." | The place was not recognised. Use "City, ST" |
| `400` about the departure | Pick a time between one hour ago and 10 days ahead |
| `502` | A provider is slow, down or rate limiting, or no third distinct route exists. Retry in a minute or try other places |
| Deployed backend crashes on start | `DJANGO_SECRET_KEY` is missing |
| Every deployed call returns `400 Bad Request` | The hostname is not allowed. Enable Vercel system variables or set `DJANGO_ALLOWED_HOSTS` |

---

## Requirements checklist

How each point in the assessment brief is met, and where to look.

| Requirement | Where |
|---|---|
| Inputs: origin, destination, departure date and time, load weight | `TripForm.tsx`, `serializers.py` |
| Three route options from a routing API | `providers/osrm.py` |
| Weather every 10, 25 or 50 miles at the truck's ETA | `services/route_analysis.py` |
| Wind, rain and snow thresholds and load rules | `domain/risk.py`, [Risk model](#risk-model) |
| Recommendation by Severe miles, High miles, average risk, time | `services/trip_analysis.py`, [Recommendation](#recommendation) |
| Routes, checkpoints, risk levels, ETAs and summaries on a map | `RouteMap.tsx`, `RouteComparison.tsx`, `MapPanel.tsx` |
| Weather heatmap along the corridor with a 0 to 48 hour slider | `riskHeatLayer.ts`, `MapPanel.tsx`, `POST /api/trips/forecast/` |
| React frontend and Django backend | `frontend/`, `backend/` |
| Hosted application | https://weatherroute-two.vercel.app |
| Tests and CI | `backend/api/tests/`, `.github/workflows/ci.yml` |

**A five-minute review path:** open the live app and run the sample trip; try Denver, CO to Salt Lake City, UT at 45,000 lb with 10-mile checks; move the slider to +48; read `backend/api/domain/risk.py` next to the [Risk model](#risk-model); then run `python manage.py test api`.

---

Map data © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors. Routing by [OSRM](https://project-osrm.org/). Weather by [Open-Meteo](https://open-meteo.com/).
