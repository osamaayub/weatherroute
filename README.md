<div align="center">

# 🚚 WeatherRoute

**Weather-aware route comparison for trucks**

Three routes. A forecast at every checkpoint, for the time the truck gets there. One clear recommendation.

[![CI](https://github.com/osamaayub/weatherroute/actions/workflows/ci.yml/badge.svg)](https://github.com/osamaayub/weatherroute/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5-092E20?logo=django&logoColor=white)
![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)
![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript&logoColor=white)
![Tests](https://img.shields.io/badge/backend%20tests-37%20passing-2ea44f)

[**🌐 Live demo**](https://weatherroute-two.vercel.app) · [**⚡ Quick start**](#4-quick-start) · [**📐 Architecture**](#6-architecture) · [**⚠️ Risk model**](#7-risk-model) · [**🔌 API**](#9-api-reference)

</div>

---

## Table of contents

| Getting started | How it works | Reference | Operating it |
|---|---|---|---|
| [1. Overview](#1-overview) | [6. Architecture](#6-architecture) | [9. API reference](#9-api-reference) | [12. Deployment](#12-deployment) |
| [2. Features](#2-features) | [7. Risk model](#7-risk-model) | [10. Testing](#10-testing) | [13. Troubleshooting](#13-troubleshooting) |
| [3. Tech stack](#3-tech-stack) | [8. Using the app](#8-using-the-app) | [11. Configuration](#11-configuration) | [14. Design decisions](#14-design-decisions) |
| [4. Quick start](#4-quick-start) | | | [15. Known limitations](#15-known-limitations) |
| [5. Full installation](#5-full-installation) | | | [16. Reviewer guide](#16-reviewer-guide) |
| | | | [17. Requirements checklist](#17-requirements-checklist) |

---

## 1. Overview

WeatherRoute helps a truck driver or dispatcher pick the safest route by weighing **weather along the way**, **load weight** and **travel time**.

| You provide | Example |
|---|---|
| 📍 Origin | Chicago, IL |
| 🏁 Destination | Denver, CO |
| 🕒 Departure date and time | Tomorrow, 8:00 AM |
| ⚖️ Load weight | 42,000 lb |
| 📏 Checkpoint spacing | Every 25 miles |

| You get back |
|---|
| **Three different routes**, never near-duplicates |
| **Weather checkpoints** along each route, each checked at the **time the truck arrives there** |
| A **risk level** (Low to No Travel) for every checkpoint, with heavy loads treated as more exposed to wind |
| Miles at each risk level, an average risk score and a **recommended route** |
| A map with risk-coloured routes, checkpoint details, directions and a **0 to 48 hour forecast slider** |

> [!NOTE]
> WeatherRoute is an assessment project, not a certified dispatch or safety system. Treat it as decision support, not a go/no-go authority.

---

## 2. Features

| Area | What it does |
|---|---|
| 🛣️ **Routing** | Three geometrically distinct driving routes. If the router returns fewer, the backend searches side waypoints until it finds three, or reports an error instead of returning a duplicate |
| ⏱️ **ETA-aware weather** | Arrival time at each checkpoint is computed from the router's per-step durations, so slow city stretches and fast highways are timed correctly |
| 🌦️ **Risk scoring** | Wind, rain and snow are rated separately against fixed thresholds; the worst wins. Load weight raises wind risk |
| 🏆 **Recommendation** | Routes ranked by No Travel miles, Severe miles, High miles, average risk, then travel time |
| 🗺️ **Map** | Route lines coloured by risk, clickable checkpoints, a risk heatmap and turn-by-turn directions |
| 🎚️ **Forecast slider** | Re-scores the same routes 0 to 48 hours later without rebuilding them |
| ✅ **Validation** | Clear `400` errors for bad input, unknown places and departures outside the forecast window |
| 🔑 **Zero setup** | No API keys, no database, no accounts |

---

## 3. Tech stack

| Layer | Technology | Why |
|---|---|---|
| Backend | **Python 3.10+, Django 5** | Required by the brief. Used as a lean, stateless JSON API |
| Frontend | **React 18, TypeScript, Vite 6** | Fast dev server, type safety, small production bundle |
| Styling | **Tailwind CSS 4** | Utility classes, no runtime cost |
| Map | **Leaflet, react-leaflet, leaflet.heat** | Lightweight, free OpenStreetMap tiles, built-in heatmap plugin |
| Geocoding | **[Nominatim](https://nominatim.openstreetmap.org/)** | Free, no key |
| Routing | **[OSRM](https://project-osrm.org/)** | Free, returns alternatives and per-step durations |
| Weather | **[Open-Meteo](https://open-meteo.com/)** | Free hourly forecasts, multi-location batching, no key |
| CI | **GitHub Actions** | Tests on Python 3.10/3.12 and Node 22/24 |
| Hosting | **Vercel** | One project serves both the React app and Django |

---

## 4. Quick start

> Needs **Python 3.10+** and **Node.js 22+**. On Windows, or if a step fails, use [5. Full installation](#5-full-installation).

```bash
git clone https://github.com/osamaayub/weatherroute.git
cd weatherroute
```

**Terminal 1: backend**

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py runserver 127.0.0.1:8000
```

**Terminal 2: frontend**

```bash
cd frontend
npm ci
npm run dev
```

Open **http://localhost:5173** and click **Compare routes**. 🎉

---

## 5. Full installation

### 5.1 Install the tools

| Tool | Version | Check | Download |
|---|---|---|---|
| Git | any recent | `git --version` | [git-scm.com](https://git-scm.com/downloads) |
| Python | **3.10 or newer** (3.12 recommended) | `python3 --version` (Windows: `python --version`) | [python.org](https://www.python.org/downloads/) |
| Node.js | **22 or newer** (includes npm) | `node --version` | [nodejs.org](https://nodejs.org/) |

You also need internet access while the app runs, because it calls the public geocoding, routing and weather services.

#### Windows notes

- During the Python install, tick **"Add python.exe to PATH"**.
- If typing `python` opens the Microsoft Store, Python is not on your PATH. Reinstall with the box ticked and open a new terminal.

#### macOS notes

```bash
brew install git python@3.12 node
```

#### Ubuntu / Debian notes

```bash
sudo apt update
sudo apt install git python3 python3-venv python3-pip
```

The Node.js in older Ubuntu repositories is too old. Install Node 22 from [nodejs.org](https://nodejs.org/) or with [nvm](https://github.com/nvm-sh/nvm): `nvm install 22`.

### 5.2 Clone the repository

```bash
git clone https://github.com/osamaayub/weatherroute.git
cd weatherroute
```

> [!IMPORTANT]
> You need **two terminals**, one for the backend and one for the frontend. Both must stay open.

### 5.3 Run the backend

The backend is a Django API on `http://127.0.0.1:8000`. Its only Python dependency is Django.

#### macOS / Linux

```bash
cd backend
python3 -m venv .venv                       # create an isolated Python environment
source .venv/bin/activate                   # turn it on; your prompt shows (.venv)
python -m pip install --upgrade pip
python -m pip install -r requirements.txt   # install Django
python manage.py runserver 127.0.0.1:8000   # start the API
```

#### Windows PowerShell

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python manage.py runserver 127.0.0.1:8000
```

If PowerShell says *"running scripts is disabled"*, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned` and activate again. It only affects the current window.

#### Windows Command Prompt

```bat
cd backend
python -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
python manage.py runserver 127.0.0.1:8000
```

You should see `Starting development server at http://127.0.0.1:8000/`.

> [!NOTE]
> There is no database, so `python manage.py migrate` is **not** needed. The "This is a development server" warning is normal.

### 5.4 Run the frontend

In a **second terminal**, from the `weatherroute` folder:

```bash
cd frontend
npm ci        # install the exact versions in package-lock.json
npm run dev   # start the dev server
```

Vite prints `Local: http://localhost:5173/`. Open it in your browser.

#### What npm installs

| Package | Used for |
|---|---|
| `react`, `react-dom` | User interface |
| `leaflet`, `react-leaflet`, `leaflet.heat` | Map, route lines, heatmap |
| `react-day-picker` | Departure date picker |
| `vite`, `@vitejs/plugin-react` | Dev server and production build |
| `typescript`, `@types/*` | Type checking |
| `tailwindcss`, `@tailwindcss/postcss`, `postcss` | Styling |

#### How the frontend reaches the backend

The frontend calls `/api/...`. In development, Vite forwards those calls to Django (see `frontend/vite.config.ts`). That is why both servers must run, and why no CORS setup or `.env` file is needed.

```mermaid
flowchart LR
    Browser["Browser<br/>localhost:5173"] -->|"/api/..."| Vite["Vite dev server"]
    Vite -->|"proxy"| Django["Django<br/>127.0.0.1:8000"]
```

### 5.5 Check everything works

| Check | Open | Expected |
|---|---|---|
| Backend is up | http://127.0.0.1:8000/api/health/ | `{"status": "ok"}` |
| Frontend reaches backend | http://localhost:5173/api/health/ | `{"status": "ok"}` |
| Full app | http://localhost:5173, click **Compare routes** | Three route cards and a map |

### 5.6 Stop, update, uninstall

| Task | Command |
|---|---|
| Stop a server | `Ctrl + C` in its terminal |
| Leave the Python environment | `deactivate` |
| Get the latest code | `git pull`, then `pip install -r requirements.txt` and `npm ci` |
| Uninstall | Delete `backend/.venv/` and `frontend/node_modules/`. Nothing is installed globally |

---

## 6. Architecture

### 6.1 System overview

```mermaid
flowchart LR
    UI["React UI"] -->|"POST /api/trips/analyze/"| API["Django API"]
    UI -->|"POST /api/trips/forecast/<br/>(slider)"| API
    API --> Geo["Nominatim<br/>place to coordinates"]
    API --> Route["OSRM<br/>routes and step times"]
    API --> Wx["Open-Meteo<br/>hourly forecast"]
    API --> Domain["Risk rules<br/>and ranking"]
```

### 6.2 Request lifecycle

```mermaid
sequenceDiagram
    participant UI as React UI
    participant V as Django view
    participant T as trip_analysis
    participant R as route_analysis
    participant P as providers
    UI->>V: POST /api/trips/analyze/
    V->>V: parse and validate
    V->>T: analyze_trip_data()
    T->>P: geocode origin and destination (Nominatim)
    T->>P: fetch_routes (OSRM + waypoint fallback)
    loop each of 3 routes
        T->>R: analyze_route()
        R->>R: place checkpoints, compute ETAs
        R->>P: fetch_weather (Open-Meteo, 40 points per call)
        R->>R: classify and summarise
    end
    T->>T: rank, mark recommended
    V-->>UI: routes, checkpoints, directions, summaries
    Note over UI,V: Slider moves (debounced 500 ms)
    UI->>V: POST /api/trips/forecast/ (existing checkpoints + offset)
    V-->>UI: re-scored routes and new recommendation
```

1. **Geocode** origin and destination.
2. **Route:** ask OSRM for alternatives; keep only geometrically distinct ones; if fewer than three, route through generated side waypoints.
3. **Checkpoints:** mile 0, every 10/25/50 miles, and the destination, each with an ETA from OSRM step durations.
4. **Weather:** fetch the hourly forecast for each checkpoint at `ETA + slider offset`.
5. **Classify:** rate wind, rain and snow, apply load rules, keep the worst.
6. **Rank:** sum miles per level, sort routes, mark the first as recommended.

### 6.3 Backend layers

| Layer | Path | Responsibility | Depends on |
|---|---|---|---|
| HTTP | `views.py`, `serializers.py` | Parse JSON, validate, map errors to status codes | Services |
| Services | `services/` | Orchestrate a use case: geocode, route, checkpoint, weather, rank | Domain, providers |
| Domain | `domain/risk.py` | Pure functions: classify a checkpoint, summarise a route | Nothing |
| Providers | `providers/` | One module per external API; timeouts, retries, `ProviderError` | Standard library |

The domain layer has no I/O and no Django imports, so every risk rule is unit tested without mocks.

### 6.4 Code map

| File | Responsibility |
|---|---|
| `backend/api/domain/risk.py` | `classify_weather()` rates one checkpoint; `summarize_route()` adds up miles per level |
| `backend/api/services/trip_analysis.py` | Main use case: validate, geocode, route, analyse, rank; also the slider refresh |
| `backend/api/services/route_analysis.py` | Checkpoint placement, ETAs, directions, scoring one route |
| `backend/api/providers/common.py` | HTTP client: 30 s timeout, retries on HTTP 429, `ProviderError` |
| `backend/api/providers/geocoding.py` | Nominatim lookups, cached in memory |
| `backend/api/providers/osrm.py` | Alternatives and the three-distinct-routes fallback |
| `backend/api/providers/open_meteo.py` | Batched hourly forecasts and unit conversion |
| `backend/api/serializers.py` | Request parsing and validation |
| `backend/api/views.py` | Endpoints; `ValueError` → 400, `ProviderError` → 502 |
| `backend/weatherroute/settings.py` | Environment-driven Django settings |
| `frontend/src/app/` | Page layout, map panel, forecast slider |
| `frontend/src/features/trips/` | Form, route cards, API client, response cache, `useTripAnalysis` hook |
| `frontend/src/features/map/RouteMap.tsx` | Route lines, risk segments, checkpoint popups, heatmap |
| `frontend/vite.config.ts` | Dev server and `/api` proxy |

### 6.5 Project structure

```text
weatherroute/
├── backend/
│   ├── api/
│   │   ├── domain/          Risk rules (pure Python)
│   │   ├── providers/       Nominatim, OSRM, Open-Meteo clients
│   │   ├── services/        Trip and route analysis
│   │   ├── tests/           37 backend tests
│   │   ├── serializers.py   Request validation
│   │   ├── views.py         HTTP endpoints
│   │   └── urls.py
│   ├── weatherroute/        Django settings, URLs, WSGI
│   ├── manage.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── app/             Layout and map panel
│   │   ├── features/trips/  Form, cards, API client, types
│   │   ├── features/map/    Leaflet map and heatmap
│   │   ├── hooks/, lib/     Shared utilities
│   │   └── main.tsx
│   ├── vite.config.ts
│   └── package.json
├── .github/workflows/ci.yml
└── vercel.json
```

---

## 7. Risk model

Implemented in `backend/api/domain/risk.py` and `backend/api/services/trip_analysis.py`. Every rule below has tests.

### 7.1 Inputs per checkpoint

| Input | Source | Normalised to |
|---|---|---|
| Wind | Open-Meteo `wind_speed_10m`, requested in mph | mph (sustained, 10 m) |
| Rain | Open-Meteo `rain + showers`, in mm | in/hr (`mm ÷ 25.4`) |
| Snow | Open-Meteo `snowfall`, in cm | in/hr (`cm ÷ 2.54`) |
| Load | Request | lb |

Open-Meteo's hourly precipitation is the amount that fell in the previous hour, so it is already a per-hour rate. The value is read at the **nearest whole hour** to `ETA + slider offset`.

### 7.2 Thresholds

| Level | Wind (mph) | Rain (in/hr) | Snow (in/hr) |
|---|---|---|---|
| 🟢 **Low** | < 25 | < 0.10 | < 0.5 |
| 🟡 **Moderate** | 25 to < 35 | 0.10 to < 0.25 | 0.5 to < 1.0 |
| 🟠 **High** | 35 to < 45 | 0.25 to < 0.50 | 1.0 to < 2.0 |
| 🔴 **Severe** | 45 to < 55 | 0.50 to ≤ 1.00 | 2.0 to ≤ 3.0 |
| 🟣 **No Travel** | ≥ 55 | > 1.00 | > 3.0 |

**Boundary decisions.** The brief's ranges share end points ("25-34", "0.10-0.25"), but forecasts are decimals, so each edge needs one owner:

- Lower bounds are **inclusive**: 35.0 mph is High, 0.25 in/hr rain is High.
- The top of Severe is **inclusive for rain and snow**, because the brief defines No Travel as strictly greater (`> 1.00`, `> 3.0`). 1.00 in/hr rain is Severe; 1.01 is No Travel.
- Wind No Travel is `≥ 55`, as written.

### 7.3 Load rules

| Wind | Load | Result |
|---|---|---|
| ≥ 55 mph | any | **No Travel** |
| 45 to < 55 mph | > 30,000 lb | **No Travel** (otherwise Severe) |
| 35 to < 45 mph | > 40,000 lb | **Severe** (otherwise High) |
| < 35 mph | any | Base wind band |

"More than" is literal: exactly 30,000 lb in 50 mph wind is Severe, not No Travel.

### 7.4 Checkpoint level

```text
level = max(wind_level_after_load_rules, rain_level, snow_level)
```

### 7.5 Checkpoints and mileage

Checkpoints sit at mile 0, every `interval_miles`, and at the destination even if the last gap is shorter. Each checkpoint's level covers the road **up to the next checkpoint**, so the miles per level add up to the route length.

```text
checkpoints:   0      25      50    62 (destination)
level:        Low    High    Low    Low
miles:        25     25      12      0      → Low 37, High 25
```

| Summary field | Meaning |
|---|---|
| `<level>_miles` | Miles at each level, rounded to 0.1 |
| `average_risk` | Distance-weighted score, 1 (all Low) to 5 (all No Travel) |
| `dominant_risk` | Worst level at any checkpoint |

### 7.6 Recommendation order

Routes are sorted by this order; the first is recommended:

| Priority | Criterion |
|---|---|
| 1 | Fewest **No Travel** miles |
| 2 | Fewest **Severe** miles |
| 3 | Fewest **High** miles |
| 4 | Lowest **average risk** |
| 5 | Shortest **travel time** |

> [!IMPORTANT]
> The brief lists Severe first. No Travel is ranked ahead of it because, otherwise, a route with 50 miles of No Travel and zero Severe miles would beat a route with only 5 Severe miles. This is **stricter** than the brief, never looser, and is covered by `test_recommendation.py`.

### 7.7 Worked example

Load **42,000 lb**. A checkpoint forecasts 41 mph wind, 0.05 in/hr rain, 1.2 in/hr snow.

| Factor | Value | Level |
|---|---|---|
| Wind base band | 41 mph | High |
| Load rule | 35 to < 45 mph and > 40,000 lb | **Severe** |
| Rain | 0.05 in/hr | Low |
| Snow | 1.2 in/hr | High |
| **Checkpoint result** | worst of the above | **Severe** |

With 25-mile spacing, this checkpoint adds **25 Severe miles** to its route.

---

## 8. Using the app

### 8.1 Plan a trip

The form opens with a sample trip: **Chicago, IL → Denver, CO**, 24,000 lb, every 25 miles, departing now.

| Field | Allowed values |
|---|---|
| Origin, destination | Any place OpenStreetMap knows. "City, ST" works best |
| Departure | From 1 hour ago up to 10 days ahead |
| Load weight | More than 0, up to 200,000 lb |
| Weather check | Every 10, 25 or 50 miles |

### 8.2 Read the results

| Element | What it shows |
|---|---|
| Route cards | Distance, duration, ETA, miles per level, average risk. The safest is tagged **BEST** |
| Route lines | Each stretch coloured by its risk level. Click a card to highlight a route |
| Checkpoint dots | Click for ETA, wind, rain, snow and risk |
| Heatmap | Risk along the route corridor |
| Directions | Turn-by-turn steps with ETAs, in the collapsible panel under the route list |

### 8.3 Use the forecast slider

The slider (**+0 to +48 hours**) answers *"what will conditions be along these same routes N hours later?"* Routes are not rebuilt; only the weather is re-checked at `ETA + offset`, so it is fast. The recommendation can change.

> [!TIP]
> To see risk colours, try a mountain or winter route such as **Denver, CO → Salt Lake City, UT**.

---

## 9. API reference

Base path `/api/`. JSON in, JSON out. Errors always look like `{"error": "message"}`.

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/api/health/` | Liveness check |
| `POST` | `/api/trips/analyze/` | Build three routes and score them |
| `POST` | `/api/trips/forecast/` | Re-score existing routes for a new slider hour |

### 9.1 `POST /api/trips/analyze/`

**Request**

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
| `departure_at` | ISO 8601. Send a timezone; naive values are read as UTC. From 1 hour ago to 10 days ahead |
| `load_weight_lb` | `> 0` and `≤ 200000` |
| `interval_miles` | `10`, `25` or `50` |
| `forecast_offset_hours` | Integer `0` to `48`, default `0` |

**Response (abridged)**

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

Routes are returned in recommendation order. Coordinates are `[longitude, latitude]`. Risk values: `low`, `moderate`, `high`, `severe`, `no_travel`. The full TypeScript model is in `frontend/src/features/trips/types.ts`.

### 9.2 `POST /api/trips/forecast/`

Re-scores existing checkpoints for a new offset. Used by the slider.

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

Rules: exactly 3 routes with unique ids; 2 to 500 checkpoints per route; distances non-decreasing and within the route length. The response returns, per route, `id`, `distance_miles`, `duration_seconds`, `checkpoints`, `summary` and `recommended`, re-ranked.

### 9.3 Errors

| Status | Meaning | Examples |
|---|---|---|
| `400` | Fix the request | Invalid JSON, out-of-range field, unknown place, departure outside the window, no drivable route |
| `405` | Wrong method | `GET` on a `POST` endpoint |
| `502` | Upstream problem, retry later | Provider timeout or outage, persistent rate limit, no third distinct route |

Provider calls time out after 30 s. HTTP 429 is retried up to twice, honouring `Retry-After` (capped at 5 s).

---

## 10. Testing

| Check | Run from | Command | Passes when |
|---|---|---|---|
| Backend tests | `backend/` | `python manage.py test api` | `Ran 37 tests ... OK` |
| Django checks | `backend/` | `python manage.py check` | `no issues` |
| Type check | `frontend/` | `npm run typecheck` | No output |
| Production build | `frontend/` | `npm run build` | `✓ built` |

Backend tests need **no internet**; every external call is mocked. Run one file with `python manage.py test api.tests.test_risk`, and add `-v 2` to list each test.

| Test file | Covers |
|---|---|
| `test_risk.py` | Every threshold edge, load rules, route summaries, directions |
| `test_recommendation.py` | Ranking order (No Travel first), departure window |
| `test_trip_analysis.py` | Checkpoint placement, ETAs from step durations, forecast offset, slider refresh |
| `test_osrm.py` | Three distinct routes, waypoint fallback, duplicate rejection, failure when no third route exists |
| `test_open_meteo.py` | mm and cm to in/hr, requested date range |
| `test_serializers.py` | Request validation |
| `test_views.py` | Status codes and validation before provider calls |
| `test_common.py` | HTTP 429 retries and their limit |

**CI** (`.github/workflows/ci.yml`) runs on every push to `main` and every pull request:

| Job | Versions | Steps |
|---|---|---|
| Backend | Python 3.10, 3.12 | Install → tests → Django check |
| Frontend | Node 22, 24 | `npm ci` → type check → build |

**Manual end-to-end check** (the live services are not called in CI): run the sample trip, confirm 3 cards with one **BEST**, open a checkpoint popup, drag the slider to +48, and submit an empty origin to see a clear error.

---

## 11. Configuration

> [!TIP]
> **Local development needs no configuration.** These settings matter only when deploying.

| Variable | Default | Purpose |
|---|---|---|
| `DJANGO_SECRET_KEY` | Dev-only key while debug is on | **Required in production.** Django refuses to start without it when debug is off |
| `DJANGO_DEBUG` | `True` locally, `False` on Vercel | Accepts `1`, `true`, `yes` |
| `DJANGO_ALLOWED_HOSTS` | empty | Extra hostnames, comma-separated, no `https://` |
| `VERCEL_URL`, `VERCEL_PROJECT_PRODUCTION_URL` | Set by Vercel | Added to allowed hosts automatically |

Generate a secret key:

```bash
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

> [!CAUTION]
> Never commit secrets. `.env` files are already in `.gitignore`.

| Hard-coded setting | Value | File |
|---|---|---|
| Provider URLs | Nominatim, OSRM, Open-Meteo public endpoints | `backend/api/providers/` |
| Request timeout | 30 s | `providers/common.py` |
| HTTP 429 retries | 2, max 5 s wait | `providers/common.py` |
| Departure window | 1 hour ago to 10 days ahead | `services/trip_analysis.py` |
| Dev proxy target | `http://127.0.0.1:8000` | `frontend/vite.config.ts` |

---

## 12. Deployment

### 12.1 Vercel (recommended)

`vercel.json` defines two **Vercel Services** in one project: `/api/*` goes to Django (`weatherroute.wsgi:application`, 60 s limit) and everything else to the Vite build. The browser calls the same domain, so no CORS setup is needed.

1. Import the repository in Vercel with **Root Directory = repository root** (not `frontend/` or `backend/`).
2. Add `DJANGO_SECRET_KEY` under **Settings → Environment Variables** for Production and Preview.
3. Turn on **Automatically expose System Environment Variables**, so Django trusts the Vercel hostname.
4. Deploy from the dashboard or run `npx vercel@latest --prod`. Every push to `main` then redeploys.
5. For a custom domain, set `DJANGO_ALLOWED_HOSTS` to it and redeploy.

**Verify:** `/api/health/` returns `{"status": "ok"}`, the form loads, a sample trip returns three routes, and the slider refreshes.

> [!NOTE]
> Vercel Services is a beta feature. See the [Vercel Services docs](https://vercel.com/docs/services).

### 12.2 Self-hosting

```bash
# Frontend: static files, serve with Nginx, Caddy or a CDN
cd frontend && npm ci && npm run build      # output in frontend/dist/

# Backend: production WSGI server
cd backend
pip install -r requirements.txt gunicorn
export DJANGO_DEBUG=false
export DJANGO_SECRET_KEY="<your key>"
export DJANGO_ALLOWED_HOSTS="your.domain.com"
gunicorn weatherroute.wsgi:application --bind 0.0.0.0:8000 --timeout 60
```

Route `/api/` to the backend and everything else to `frontend/dist/`, on the same domain. `runserver` is for development only.

---

## 13. Troubleshooting

**First, find the failing part:** (1) open `http://127.0.0.1:8000/api/health/`, (2) check the Vite terminal, (3) open `http://localhost:5173/api/health/`, (4) read the browser **Network** tab and the Django terminal.

### Setup

| Problem | Fix |
|---|---|
| `python3: command not found` / Microsoft Store opens | Install Python 3.10+ and tick **Add to PATH**. Open a new terminal |
| `No module named venv` (Linux) | `sudo apt install python3-venv` |
| `Activate.ps1 cannot be loaded` | `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned`, then activate again |
| `No module named django` | Activate the virtual environment, then `pip install -r requirements.txt` |
| `That port is already in use` | Free port 8000, or change both the runserver port and `target` in `vite.config.ts` |
| `EBADENGINE` or build errors in npm | Upgrade to Node 22+, delete `frontend/node_modules`, run `npm ci` |
| Vite starts on 5174 | Port 5173 is busy; use the address Vite prints |

### Runtime

| Symptom | Cause | Fix |
|---|---|---|
| Network error / "Django API proxy failed" | Backend not running | Start Django in the other terminal |
| `400` "Could not find ..." | Place not recognised | Use "City, ST" |
| `400` about departure | In the past, or more than 10 days ahead | Pick a time in the window |
| `502` | Provider slow, down, rate limited, or no third distinct route | Wait a minute and retry, or try other places |
| Grey map | OpenStreetMap tiles blocked | Check network; results still work |

### Deployment

| Symptom | Cause | Fix |
|---|---|---|
| Backend crashes on start | `DJANGO_SECRET_KEY` missing | Add it and redeploy |
| Every call returns `400 Bad Request` | Hostname not allowed | Enable Vercel system variables or set `DJANGO_ALLOWED_HOSTS` |
| `/api/*` returns the React page | Project root set to `frontend/` | Use the repository root |

---

## 14. Design decisions

| Decision | Why | Trade-off |
|---|---|---|
| **Stateless API, no database** | No users or saved trips, so nothing to persist. Scales horizontally and runs serverless | No trip history |
| **Slider re-scores instead of re-routing** | Routing and geocoding are the slow, rate-limited calls | The server trusts client-sent checkpoints (bounds-checked, not signed) |
| **Slider shifts forecast time, not departure** | Answers "what if conditions change later?" with one fast call | ETAs on the cards stay those of the original departure |
| **Never return duplicate routes** | The brief asks for three options; near-copies are not real options | Some trips return `502` when no third distinct route exists |
| **ETAs from OSRM step durations** | Puts checkpoints in congested legs at realistic times | Still OSRM's car speeds |
| **No Travel ranked first** | Prevents a blocked route beating a merely Severe one | Stricter than the brief's literal order |
| **Explicit errors, no synthetic data** | A safety tool must never show made-up weather | Users see more `502`s when providers fail |
| **Pure domain layer** | Risk rules testable in isolation, exhaustively | Slightly more plumbing in services |

---

## 15. Known limitations

| Limitation | Impact | Path forward |
|---|---|---|
| OSRM **car** profile | No truck restrictions (height, weight, hazmat); car-speed ETAs | Self-hosted OSRM truck profile or openrouteservice `driving-hgv` |
| **Nearest-hour** weather | Up to 30 min timing error per checkpoint | Interpolate between hours |
| **Heatmap intensity adds up** | Overlapping Low points can render yellow/orange on the heatmap even when every checkpoint is Low. The route line colours and cards are correct | Render the heatmap from risk level only (max, not sum), or replace it with a gridded risk layer |
| Sequential waypoint fallback | Worst case 24 OSRM calls, which can approach Vercel's 60 s limit | Parallelise candidates; add a time budget |
| Per-process rate limiting | Serverless instances do not coordinate; Nominatim's 1 req/s policy is not enforced | Shared cache and limiter (Redis), or paid providers |
| Lexicographic ranking | 0.1 fewer Severe miles beats a much shorter route | Tolerances or a weighted cost |
| Naive timestamps read as UTC | API clients that omit the timezone get shifted forecasts | Reject naive timestamps (the UI always sends UTC) |

---

## 16. Reviewer guide

A suggested path through the submission, mapped to the assessment's evaluation areas.

| Evaluation area | Where to look | What to check |
|---|---|---|
| **Risk and routing logic** | `backend/api/domain/risk.py`, `backend/api/services/`, [7. Risk model](#7-risk-model) | Threshold edges, load rules, ETA-based sampling, ranking order |
| **UI, map and heatmap** | [Live demo](https://weatherroute-two.vercel.app), `frontend/src/features/map/`, `frontend/src/app/` | Three routes, risk colours, checkpoint popups, slider responsiveness |
| **Code quality** | [6.3 Backend layers](#63-backend-layers), `backend/api/tests/`, `.github/workflows/ci.yml` | Layer separation, typed frontend, 37 tests, green CI |
| **Documentation** | This README | Setup, design decisions, limitations stated honestly |

**Five-minute tour**

1. Open the [live demo](https://weatherroute-two.vercel.app) and click **Compare routes** with the sample trip.
2. Try **Denver, CO → Salt Lake City, UT** with 45,000 lb and 10-mile checks to see non-Low risk.
3. Drag the forecast slider to **+48** and watch the routes re-score.
4. Read `backend/api/domain/risk.py` (about 80 lines) against [7.2](#72-thresholds) and [7.3](#73-load-rules).
5. Run `python manage.py test api` from `backend/` to see all 37 tests pass.

---

## 17. Requirements checklist

How each requirement of the assessment brief is met.

| Requirement | Status | Where |
|---|---|---|
| Inputs: origin, destination, departure date/time, load weight | ✅ | `TripForm.tsx`, `serializers.py` |
| 3 route options from a routing API | ✅ | `providers/osrm.py` (alternatives + distinct waypoint fallback) |
| Weather sampled every 10 / 25 / 50 miles | ✅ | `route_analysis.py::_make_checkpoints` |
| Weather at the truck's ETA at each checkpoint | ✅ | ETAs from OSRM step durations; forecast read at that hour |
| Wind, rain and snow risk thresholds | ✅ | `domain/risk.py`, [7.2](#72-thresholds) |
| Load-weight rules | ✅ | `domain/risk.py`, [7.3](#73-load-rules) |
| Recommendation: Severe miles → High miles → average risk → time | ✅ (No Travel added first) | `trip_analysis.py::_recommendation_key`, [7.6](#76-recommendation-order) |
| Routes, checkpoints, risk levels, ETAs and summaries on a map | ✅ | `RouteMap.tsx`, `RouteComparison.tsx`, `MapPanel.tsx` |
| Weather heatmap along the corridor | ✅ (see [limitation](#15-known-limitations)) | `RouteMap.tsx::WeatherHeatmap` |
| 0 to 48 hour forecast slider | ✅ | `MapPanel.tsx`, `POST /api/trips/forecast/` |
| React frontend, Django backend | ✅ | `frontend/`, `backend/` |
| Hosted app | ✅ | https://weatherroute-two.vercel.app |
| Tests and CI | ✅ | 37 backend tests; GitHub Actions on 2 Python and 2 Node versions |

---

<div align="center">

Map data © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors · Routing by [OSRM](https://project-osrm.org/) · Weather by [Open-Meteo](https://open-meteo.com/)

</div>
