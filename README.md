# WeatherRoute

Weather-aware route comparison for trucks.

You enter an origin, a destination, a departure time and a load weight. WeatherRoute builds three different driving routes, checks the weather forecast at points along each route for the time the truck will actually be there, rates every point from Low to No Travel, and recommends the safest route.

**Live demo:** https://weatherroute-two.vercel.app

> WeatherRoute is an assessment project, not a certified dispatch or safety system. Use it as decision support, not as a go/no-go authority.

---

## Contents

1. [Features](#1-features)
2. [Tech stack](#2-tech-stack)
3. [How it works](#3-how-it-works)
4. [Prerequisites](#4-prerequisites)
5. [Get the code](#5-get-the-code)
6. [Set up and run the backend](#6-set-up-and-run-the-backend)
7. [Set up and run the frontend](#7-set-up-and-run-the-frontend)
8. [Use the app](#8-use-the-app)
9. [Run the tests and checks](#9-run-the-tests-and-checks)
10. [Build for production](#10-build-for-production)
11. [Configuration](#11-configuration)
12. [Project structure](#12-project-structure)
13. [API at a glance](#13-api-at-a-glance)
14. [Deploy to Vercel](#14-deploy-to-vercel)
15. [Troubleshooting](#15-troubleshooting)
16. [Day-to-day workflow](#16-day-to-day-workflow)
17. [Known limitations](#17-known-limitations)
18. [Further documentation](#18-further-documentation)

---

## 1. Features

- Three genuinely different routes for every trip. Near-duplicate routes are rejected.
- Weather checkpoints every 10, 25 or 50 miles, plus one at the destination.
- Each checkpoint uses the **arrival time** at that point, worked out from the router's per-step travel times.
- Wind, rain and snow are rated against fixed thresholds. Heavy loads make wind more dangerous.
- Routes are ranked by No Travel miles, then Severe miles, then High miles, then average risk, then travel time.
- Map with colour-coded routes, checkpoint details, turn-by-turn directions and a risk heatmap.
- A 0 to 48 hour forecast slider that re-scores the same routes without rebuilding them.
- No API keys, no database and no accounts needed.

## 2. Tech stack

| Part | Technology |
|---|---|
| Backend | Python 3.10+, Django 5 (plain JSON API, no database) |
| Frontend | React 18, TypeScript, Vite 6, Tailwind CSS 4 |
| Map | Leaflet, react-leaflet, leaflet.heat, OpenStreetMap tiles |
| Geocoding | [Nominatim](https://nominatim.openstreetmap.org/) (OpenStreetMap) |
| Routing | [OSRM](https://project-osrm.org/) public server |
| Weather | [Open-Meteo](https://open-meteo.com/) hourly forecast |
| CI | GitHub Actions |
| Hosting | Vercel (frontend and Django in one project) |

## 3. How it works

```mermaid
flowchart LR
    UI["React UI<br/>(browser)"] -->|"POST /api/trips/analyze/"| API["Django API"]
    UI -->|"POST /api/trips/forecast/<br/>(slider)"| API
    API --> Geo["Nominatim<br/>place to coordinates"]
    API --> Route["OSRM<br/>routes and step times"]
    API --> Wx["Open-Meteo<br/>hourly forecast"]
    API --> Domain["Risk rules<br/>and ranking"]
```

1. **Geocode.** Turn the origin and destination text into coordinates.
2. **Route.** Ask OSRM for alternatives. If fewer than three are clearly different, route through extra side points until three are found. If that still fails, return an error rather than a duplicate.
3. **Place checkpoints.** One at mile 0, one every 10, 25 or 50 miles, and one at the destination. Each gets an arrival time from OSRM's step durations.
4. **Fetch weather.** Get the forecast at each checkpoint for its arrival time plus the slider offset.
5. **Rate.** Rate wind, rain and snow separately, apply the load rules to wind, and keep the worst of the three.
6. **Rank.** Each checkpoint's rating covers the road up to the next checkpoint. Add up the miles per level and sort the routes. The first one is recommended.

The full rules, with every threshold and edge case, are in [docs/risk-model.md](docs/risk-model.md).

---

## 4. Prerequisites

Install these before you start. Run the check command in a terminal to see whether you already have each one.

| Tool | Version | Check | Get it |
|---|---|---|---|
| Git | any recent | `git --version` | https://git-scm.com/downloads |
| Python | 3.10 or newer (3.12 recommended) | `python3 --version` (Windows: `python --version`) | https://www.python.org/downloads/ |
| Node.js | 22 or newer (includes npm) | `node --version` and `npm --version` | https://nodejs.org/ |
| Internet | | | Needed at runtime for geocoding, routing and weather |

Notes:

- **Windows:** when installing Python, tick **"Add python.exe to PATH"**.
- **macOS:** `brew install python@3.12 node git` works if you use Homebrew.
- **Ubuntu/Debian:** `sudo apt install python3 python3-venv python3-pip git`, then install Node 22 from https://nodejs.org/ or with `nvm`. The `node` in older Ubuntu repositories is too old.
- No API keys, accounts or database server are needed.

## 5. Get the code

```bash
git clone https://github.com/osamaayub/weatherroute.git
cd weatherroute
```

You should now see `backend/`, `frontend/`, `docs/` and this `README.md`.

> You need **two terminals**: one for the backend and one for the frontend. Both must stay open while you use the app.

---

## 6. Set up and run the backend

The backend is a Django API on `http://127.0.0.1:8000`. Its only dependency is Django (listed in `backend/requirements.txt`).

### macOS and Linux

```bash
cd backend

# 1. Create a virtual environment (an isolated folder for this project's packages)
python3 -m venv .venv

# 2. Activate it. Your prompt will start with (.venv)
source .venv/bin/activate

# 3. Install dependencies
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

# 4. Start the API
python manage.py runserver 127.0.0.1:8000
```

### Windows (PowerShell)

```powershell
cd backend

python -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
python -m pip install -r requirements.txt

python manage.py runserver 127.0.0.1:8000
```

If PowerShell says running scripts is disabled, allow it for this window only and activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### Windows (Command Prompt)

```bat
cd backend
python -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
python manage.py runserver 127.0.0.1:8000
```

### Check that it works

Open http://127.0.0.1:8000/api/health/ in a browser, or run:

```bash
curl http://127.0.0.1:8000/api/health/
```

Expected response:

```json
{"status": "ok"}
```

You do **not** need to run `migrate`. There is no database. Django prints "This is a development server" when it starts; that warning is expected locally.

Leave this terminal running.

---

## 7. Set up and run the frontend

Open a **second terminal** in the project root (`weatherroute/`).

```bash
cd frontend

# 1. Install dependencies exactly as pinned in package-lock.json
npm ci

# 2. Start the development server
npm run dev
```

Vite prints a local address, normally:

```
  ➜  Local:   http://localhost:5173/
```

Open it in your browser.

How the two parts talk to each other: the frontend calls `/api/...`. During development, Vite forwards those calls to Django at `http://127.0.0.1:8000` (see `frontend/vite.config.ts`). That is why both servers must be running. No CORS setup or `.env` file is needed.

### What gets installed

| Package | Why |
|---|---|
| `react`, `react-dom` | UI |
| `leaflet`, `react-leaflet`, `leaflet.heat` | Map, route lines and heatmap |
| `react-day-picker` | Departure date picker |
| `vite`, `@vitejs/plugin-react` | Dev server and production build |
| `typescript`, `@types/*` | Type checking |
| `tailwindcss`, `@tailwindcss/postcss`, `postcss` | Styling |

---

## 8. Use the app

1. The form opens with a sample trip: **Chicago, IL to Denver, CO**, 24,000 lb, checkpoints every 25 miles, departing now.
2. Change any field, or keep the defaults, and submit.
3. Wait a few seconds. The app calls three public services, so the first request is the slowest.
4. Compare the three route cards. The recommended one is tagged **BEST**.
5. Click a route to see it on the map, with its checkpoints, risk colours and directions.
6. Drag the **forecast slider** (0 to 48 hours) to see how conditions change along the same routes later.

Input rules:

| Field | Allowed |
|---|---|
| Origin, destination | Any place Nominatim can find. "City, ST" works best |
| Departure | From 1 hour ago up to 10 days ahead |
| Load weight | More than 0 and up to 200,000 lb |
| Checkpoint interval | 10, 25 or 50 miles |

---

## 9. Run the tests and checks

These are the same checks CI runs on every push and pull request.

### Backend

From `backend/`, with the virtual environment active:

```bash
python manage.py test api     # unit and API tests; all external calls are mocked
python manage.py check        # Django configuration check
```

Expected: `Ran 37 tests ... OK` and `System check identified no issues`.

The tests do not need internet access.

### Frontend

From `frontend/`:

```bash
npm run typecheck    # TypeScript, no output means no errors
npm run build        # production build into frontend/dist/
```

---

## 10. Build for production

```bash
cd frontend
npm run build      # writes optimised files to frontend/dist/
npm run preview    # serves the built files at http://localhost:4173
```

`npm run preview` also forwards `/api` to Django, so keep the backend running.

For the backend, `runserver` is for development only. In production the app runs on Vercel (see [section 14](#14-deploy-to-vercel)). To self-host, run the WSGI app `weatherroute.wsgi:application` behind a production server such as Gunicorn, with `DJANGO_DEBUG=False` and a real `DJANGO_SECRET_KEY`.

---

## 11. Configuration

Local development needs **no configuration**. These environment variables matter only when deploying.

| Variable | Default | Purpose |
|---|---|---|
| `DJANGO_SECRET_KEY` | A development-only key, used when debug is on | **Required** when debug is off. Django refuses to start without it |
| `DJANGO_DEBUG` | `True` locally, `False` on Vercel | Accepts `1`, `true` or `yes` |
| `DJANGO_ALLOWED_HOSTS` | empty | Extra hostnames, comma-separated, no `https://` |
| `VERCEL_URL`, `VERCEL_PROJECT_PRODUCTION_URL` | set by Vercel | Added to the allowed hosts automatically |

Generate a secret key:

```bash
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

Never commit secrets. `.env` files are already in `.gitignore`.

---

## 12. Project structure

```text
weatherroute/
├── backend/                      Django API
│   ├── api/
│   │   ├── domain/risk.py        Risk rules and route summary. Pure Python, no I/O
│   │   ├── providers/            One module per external service
│   │   │   ├── common.py         HTTP helper: timeouts, 429 retries, ProviderError
│   │   │   ├── geocoding.py      Nominatim
│   │   │   ├── osrm.py           Routes and the three-distinct-routes fallback
│   │   │   └── open_meteo.py     Hourly weather and unit conversion
│   │   ├── services/
│   │   │   ├── trip_analysis.py  Main use case: geocode, route, score, rank
│   │   │   └── route_analysis.py Checkpoints, arrival times, directions
│   │   ├── serializers.py        Request parsing and validation
│   │   ├── views.py              HTTP endpoints and error codes
│   │   ├── urls.py
│   │   └── tests/                Backend tests
│   ├── weatherroute/             Django settings, URLs, WSGI entry point
│   ├── manage.py
│   └── requirements.txt
├── frontend/                     React app
│   ├── src/
│   │   ├── app/                  Page layout and map panel
│   │   ├── features/trips/       Form, route cards, API client, cache, types
│   │   ├── features/map/         Leaflet routes and heatmap
│   │   ├── hooks/, lib/          Shared hooks and HTTP client
│   │   └── main.tsx              Entry point
│   ├── vite.config.ts            Dev server and /api proxy
│   └── package.json
├── docs/                         Detailed documentation
├── .github/workflows/ci.yml      CI pipeline
└── vercel.json                   Vercel deployment config
```

---

## 13. API at a glance

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/api/health/` | Is the API running? |
| `POST` | `/api/trips/analyze/` | Build three routes and score them |
| `POST` | `/api/trips/forecast/` | Re-score existing routes for a new slider hour |

Try a trip from the terminal (backend running, internet available; set a departure within the next 10 days):

```bash
curl -X POST http://127.0.0.1:8000/api/trips/analyze/ \
  -H "Content-Type: application/json" \
  -d '{
        "origin": "Chicago, IL",
        "destination": "Denver, CO",
        "departure_at": "2026-12-12T14:00:00Z",
        "load_weight_lb": 42000,
        "interval_miles": 25
      }'
```

Error responses always look like `{"error": "message"}`:

| Status | Meaning |
|---|---|
| `400` | Something in the request needs fixing (bad input, unknown place, departure out of range) |
| `405` | Wrong HTTP method |
| `502` | An external service failed or timed out. Try again shortly |

Full request and response details: [docs/api.md](docs/api.md).

---

## 14. Deploy to Vercel

One Vercel project runs both parts. `vercel.json` sends `/api/*` to Django and everything else to the React app.

1. Push the repository to GitHub.
2. In Vercel, click **Add New > Project** and import the repository. Keep the **root directory as the repository root**. Do not pick `frontend/` or `backend/`.
3. Under **Environment Variables**, add `DJANGO_SECRET_KEY` (generated as in [section 11](#11-configuration)) for Production and Preview.
4. Make sure **"Automatically expose System Environment Variables"** is on, so Django trusts the Vercel hostname.
5. Deploy.
6. Check `https://<your-app>.vercel.app/api/health/`, then run a sample trip.

If you add a custom domain, also set `DJANGO_ALLOWED_HOSTS` to that hostname.

More detail: [docs/operations.md](docs/operations.md).

---

## 15. Troubleshooting

### Setup problems

| Problem | Fix |
|---|---|
| `python3: command not found` or `python` opens the Microsoft Store | Install Python from python.org and tick "Add to PATH" (Windows). Restart the terminal |
| `No module named venv` (Linux) | `sudo apt install python3-venv` |
| `Activate.ps1 cannot be loaded` | `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`, then activate again |
| `No module named django` | The virtual environment is not active. Activate it, then `pip install -r requirements.txt` |
| `npm ci` says the engine is unsupported, or fails | Check `node --version` is 22 or newer. Update Node, delete `frontend/node_modules`, run `npm ci` again |
| `Error: That port is already in use` (8000) | Stop the other process, or run Django on another port and change the `target` in `frontend/vite.config.ts` to match |
| Vite starts on 5174 instead of 5173 | Port 5173 is busy. Use the address Vite prints |

### Runtime problems

| Problem | Likely cause | Fix |
|---|---|---|
| Vite terminal shows "Django API proxy failed" | Backend not running | Start Django in the other terminal |
| Network error in the browser | Same as above | Check http://127.0.0.1:8000/api/health/ |
| `400` "Could not find ..." | Nominatim did not recognise the place | Use "City, ST" or a fuller address |
| `400` about departure | Departure is in the past or more than 10 days ahead | Pick a time in the allowed window |
| `502` | Routing or weather service slow, down or rate limited, or no third distinct route exists | Wait a minute and try again, or try other cities. Avoid rapid repeated requests |
| Map is grey or tiles are missing | OpenStreetMap tiles blocked by network or firewall | Check your connection. Route results still work |
| Deployed app returns `400 Bad Request` on every call | Hostname not allowed by Django | Turn on Vercel system variables or set `DJANGO_ALLOWED_HOSTS` |
| Deployed backend crashes on start | `DJANGO_SECRET_KEY` not set | Add it in Vercel and redeploy |

---

## 16. Day-to-day workflow

```bash
# Get the latest code
git pull

# Backend: activate the environment and refresh dependencies
cd backend
source .venv/bin/activate        # Windows: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt

# Frontend: refresh dependencies if package-lock.json changed
cd ../frontend
npm ci
```

Making a change:

1. Create a branch: `git checkout -b my-change`
2. Make the change and run the checks in [section 9](#9-run-the-tests-and-checks).
3. Commit, push, and open a pull request. CI must pass before merging.

To stop the servers, press `Ctrl + C` in each terminal. To leave the virtual environment, run `deactivate`.

To remove everything installed for this project, delete `backend/.venv/` and `frontend/node_modules/`. Nothing is installed globally.

---

## 17. Known limitations

- OSRM's public server uses a **car** profile. Truck restrictions (height, weight, hazmat) and truck speeds are not modelled.
- Weather is read at the **nearest forecast hour**, not interpolated between hours.
- Departures must be within the next **10 days** so the whole trip plus the 48-hour slider fits in the forecast.
- The free public services have rate limits and no uptime guarantee.

Reasons and possible fixes are in [docs/architecture.md](docs/architecture.md#known-limitations).

## 18. Further documentation

| Document | What is in it |
|---|---|
| [docs/risk-model.md](docs/risk-model.md) | Every threshold, edge case, load rule, mileage calculation and the ranking order, with a worked example |
| [docs/architecture.md](docs/architecture.md) | Request flow, code layers, design decisions and trade-offs |
| [docs/api.md](docs/api.md) | Full request and response formats and validation rules |
| [docs/operations.md](docs/operations.md) | Deployment, configuration, CI and troubleshooting in more depth |
