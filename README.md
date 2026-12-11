<div align="center">

# 🚚 WeatherRoute

**Weather-aware route comparison for trucks.**

Compare three routes, see the forecast at every checkpoint for the time you will be there, and get the safest pick.

[![CI](https://github.com/osamaayub/weatherroute/actions/workflows/ci.yml/badge.svg)](https://github.com/osamaayub/weatherroute/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5-092E20?logo=django&logoColor=white)
![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)
![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript&logoColor=white)

[**Live demo**](https://weatherroute-two.vercel.app) · [**Documentation**](docs/README.md) · [**Report an issue**](https://github.com/osamaayub/weatherroute/issues)

</div>

---

## What it does

You give WeatherRoute four things:

| Input | Example |
|---|---|
| 📍 Origin | Chicago, IL |
| 🏁 Destination | Denver, CO |
| 🕒 Departure | Tomorrow, 8:00 AM |
| ⚖️ Load weight | 42,000 lb |

It gives you back:

- **Three different driving routes**, never near-duplicates.
- **Weather checkpoints** every 10, 25 or 50 miles, each checked at the **time the truck arrives there**.
- A **risk level** for every checkpoint, from Low to No Travel, with heavier loads treated as more exposed to wind.
- A **recommended route**, plus a map, turn-by-turn directions and a 0 to 48 hour forecast slider.

> [!NOTE]
> WeatherRoute is an assessment project, not a certified dispatch or safety system. Use it as decision support.

## Quick start

Needs **Python 3.10+** and **Node.js 22+**. No API keys, no database.

```bash
git clone https://github.com/osamaayub/weatherroute.git
cd weatherroute
```

**Terminal 1: backend**

```bash
cd backend
python3 -m venv .venv && source .venv/bin/activate   # Windows: see the installation guide
pip install -r requirements.txt
python manage.py runserver 127.0.0.1:8000
```

**Terminal 2: frontend**

```bash
cd frontend
npm ci
npm run dev
```

Open **http://localhost:5173** and click **Compare routes**.

> [!TIP]
> On Windows, or if anything fails, follow the step-by-step [Installation guide](docs/guides/installation.md).

## Documentation

| | Guide | Read it when you want to |
|---|---|---|
| 🛠️ | [Installation](docs/guides/installation.md) | Set up the project from scratch on macOS, Linux or Windows |
| 🗺️ | [Using the app](docs/guides/using-the-app.md) | Plan a trip and read the results |
| ✅ | [Testing](docs/guides/testing.md) | Run the tests and checks CI runs |
| ⚙️ | [Configuration](docs/guides/configuration.md) | See every environment variable |
| 🚀 | [Deployment](docs/guides/deployment.md) | Put it on Vercel or your own server |
| 🩺 | [Troubleshooting](docs/guides/troubleshooting.md) | Fix setup or runtime errors |
| 🤝 | [Contributing](docs/guides/contributing.md) | Make a change and open a pull request |
| 📐 | [Architecture](docs/reference/architecture.md) | Understand the design and its trade-offs |
| ⚠️ | [Risk model](docs/reference/risk-model.md) | See every threshold and the ranking rules |
| 🔌 | [API reference](docs/reference/api.md) | Call the backend directly |

## How it works

```mermaid
flowchart LR
    A["📍 Origin and destination"] --> B["Nominatim<br/>find coordinates"]
    B --> C["OSRM<br/>3 distinct routes"]
    C --> D["Checkpoints<br/>+ arrival times"]
    D --> E["Open-Meteo<br/>forecast at each arrival"]
    E --> F["Risk rules<br/>wind · rain · snow · load"]
    F --> G["🏆 Ranked routes"]
```

Routes are ranked by **No Travel miles → Severe miles → High miles → average risk → travel time**. Details in the [risk model](docs/reference/risk-model.md).

## Tech stack

| Layer | Tools |
|---|---|
| Backend | Python, Django 5 (stateless JSON API) |
| Frontend | React 18, TypeScript, Vite 6, Tailwind CSS 4 |
| Map | Leaflet, react-leaflet, leaflet.heat, OpenStreetMap |
| Data | Nominatim (geocoding), OSRM (routing), Open-Meteo (weather) |
| Delivery | GitHub Actions (CI), Vercel (hosting) |

## Project layout

```text
weatherroute/
├── backend/     Django API: risk rules, providers, services, tests
├── frontend/    React app: form, route cards, map, slider
├── docs/        Guides and reference documentation
└── vercel.json  Deploys both parts as one Vercel project
```

A file-by-file map is in the [Architecture](docs/reference/architecture.md#code-map) document.

## Known limitations

- Routing uses OSRM's **car** profile, so truck restrictions are not applied.
- Forecasts are read at the **nearest hour**.
- Departures must be within the **next 10 days**.
- Free public data services have rate limits.

See [Architecture: known limitations](docs/reference/architecture.md#known-limitations) for the reasons and the path forward.
