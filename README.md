# WeatherRoute

WeatherRoute compares truck routes using the forecast along the road, the estimated arrival time at each checkpoint, and the vehicle's load weight. The project is a React + Django demo; trip details are processed for the request and are not saved.

## Run locally

Requirements: Python 3.10+ and Node.js 18+.

In one terminal:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py runserver
```

In another terminal:

```powershell
cd frontend
npm install
npm run dev
```

Keep both processes running. Open the Vite URL printed in the second terminal. Vite proxies `/api` requests to Django at `http://127.0.0.1:8000`; if Django is stopped, trip analysis cannot reach the API.

## Project structure

```text
frontend/
  src/
    app/                  # App composition and page-level panels
      index.ts            # App barrel exports
    hooks/                # Shared React hooks
      index.ts
    lib/                  # Shared HTTP and browser utilities
      index.ts
    features/
      map/                # Leaflet map components
        index.ts
      trips/              # Trip form, comparison, state, API, and types
        api/
        components/
        hooks/
        utils/
        index.ts
    main.tsx
backend/
  weatherroute/            # Django project configuration and URL mounting
  api/
    domain/                # Weather risk rules and route scoring
    providers/             # Geocoding, routing, and forecast integrations
    services/              # Trip analysis orchestration
    tests/
    serializers.py         # HTTP input validation
    views.py               # Thin HTTP endpoints
```

Frontend folders expose their public imports from `index.ts` barrel files. Backend Python packages use `__init__.py` exports where a package has a public interface. The backend separates request validation, domain rules, trip orchestration, and external providers.

Styling uses Tailwind CSS utilities, with `styles.css` reserved for map-specific styling and reusable visual details.

The route map and its styles are loaded on demand after route results arrive. The UI uses system fonts to avoid blocking on a font CDN. Static HTML includes page title/description, social sharing metadata, WebApplication structured data, a favicon, and a robots file. After hosting, add the real canonical URL, social preview image, and sitemap URL to the metadata/robots file.

## Data providers

- **Nominatim / OpenStreetMap** geocodes origin and destination.
- **OSRM** requests up to three driving alternatives. A provider can return fewer alternatives for a particular origin/destination pair.
- **Open-Meteo** provides hourly wind, precipitation, and snowfall forecasts. Weather is requested in batches for route checkpoints.
- **OpenStreetMap** supplies the map tiles.

These public services need no API keys for a demo, but they require an internet connection and have their own usage policies and availability limits. Replace or self-host the providers before production use.

The trip analysis is stateless: there are no user accounts, saved trips, or trip-history database. Django exposes the API and performs route/weather integration and risk scoring; it does not persist trip data. Its SQLite configuration is in-memory only, to satisfy Django's database setting without creating a database file.

## Risk and recommendation behavior

Wind boundaries are interpreted as `<25`, `25–<35`, `35–<45`, `45–<55`, and `≥55 mph`. Rain and snow ranges use inclusive lower bounds, with the listed severe upper bound included; No Travel begins above 1.00 in/hr rain or 3.00 in/hr snow. The load-based wind rules are applied after the base wind bands.

Open-Meteo rain and showers (mm) are combined as liquid precipitation, and snowfall (cm) is kept separate; both are converted to inches per hour before classification. Each checkpoint's risk is the highest of wind, rain, and snow risk. A checkpoint's risk is assigned to the road miles until the next checkpoint, so route totals account for the final partial interval. Routes are ranked by severe miles, high miles, average risk, and travel time, in that order. The forecast slider shifts the weather sampling time while preserving each checkpoint's route ETA. The map heatmap colors each road corridor by checkpoint risk for all available routes, and clicking any checkpoint shows that route's weather and ETA. Map overlays show the summary for every route; selecting one emphasizes it and updates the comparison panel. The selected route's OSRM turn-by-turn directions appear in the route comparison panel.

## Tests

```powershell
cd backend
python manage.py test api
python manage.py check
```

Frontend type-check and production build:

```powershell
cd frontend
npm run typecheck
npm run build
```
