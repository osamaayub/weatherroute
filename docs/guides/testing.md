# ✅ Testing

Run the same checks that CI runs on every push and pull request.

**On this page**

1. [Quick reference](#1-quick-reference)
2. [Backend tests](#2-backend-tests)
3. [Frontend checks](#3-frontend-checks)
4. [What CI runs](#4-what-ci-runs)
5. [Manual end-to-end check](#5-manual-end-to-end-check)

---

## 1. Quick reference

| What | Where | Command | Passes when |
|---|---|---|---|
| Backend tests | `backend/` | `python manage.py test api` | `Ran 37 tests ... OK` |
| Django config check | `backend/` | `python manage.py check` | `System check identified no issues` |
| TypeScript check | `frontend/` | `npm run typecheck` | No output |
| Production build | `frontend/` | `npm run build` | `✓ built in ...` |

> [!NOTE]
> Run backend commands with the virtual environment **active**. See [Installation](installation.md#3-run-the-backend).

---

## 2. Backend tests

```bash
cd backend
source .venv/bin/activate        # Windows: .\.venv\Scripts\Activate.ps1
python manage.py test api
python manage.py check
```

**No internet is needed.** All calls to the geocoding, routing and weather services are mocked.

### What the tests cover

| Test file | Covers |
|---|---|
| `test_risk.py` | Every wind, rain and snow threshold, load rules, route summaries, directions |
| `test_recommendation.py` | Ranking order (No Travel first), departure window limits |
| `test_trip_analysis.py` | Checkpoint placement, arrival times from step durations, forecast offset |
| `test_osrm.py` | Three distinct routes, waypoint fallback, duplicate rejection |
| `test_open_meteo.py` | Unit conversion (mm and cm to in/hr), requested date range |
| `test_serializers.py` | Request validation |
| `test_views.py` | HTTP status codes and error messages |
| `test_common.py` | Retries on HTTP 429, provider errors |

### Run one file or one test

```bash
python manage.py test api.tests.test_risk
python manage.py test api.tests.test_risk.ClassifyWeatherTests.test_wind_thresholds_and_load_rules
```

Add `-v 2` to see each test name as it runs.

---

## 3. Frontend checks

```bash
cd frontend
npm run typecheck    # TypeScript errors, if any
npm run build        # Production build into frontend/dist/
```

---

## 4. What CI runs

The workflow file is `.github/workflows/ci.yml`. It runs on every push to `main`, every pull request, and on demand.

| Job | Versions tested | Steps |
|---|---|---|
| Backend | Python 3.10 and 3.12 | Install → tests → Django check |
| Frontend | Node.js 22 and 24 | `npm ci` → type check → build |

Results are in the repository's **Actions** tab. A pull request should not be merged until all jobs are green.

> [!NOTE]
> CI checks the code only. It does not deploy, and it does not call the live data services.

---

## 5. Manual end-to-end check

Automated tests mock the data services, so check the real thing before a release:

1. Start both servers (see [Installation](installation.md)).
2. Open http://localhost:5173 and run the sample trip.
3. Confirm you see **3 route cards**, one tagged **BEST**.
4. Click a checkpoint dot and confirm it shows wind, rain, snow and an arrival time.
5. Drag the forecast slider to **+48** and confirm the results refresh without an error.
6. Try a bad input, such as an empty origin, and confirm a clear error message appears.

---

[← Using the app](using-the-app.md) · [Documentation home](../README.md) · [Configuration →](configuration.md)
