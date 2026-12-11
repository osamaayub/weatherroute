# Operations

## Deploying to Vercel

`vercel.json` defines two Vercel Services in one project: the Vite frontend and the Django WSGI backend. `/api/*` routes to Django, everything else to the frontend. The browser calls same-origin `/api`, so no CORS setup or public backend URL is needed. Vercel Services is a beta feature; see the [Services docs](https://vercel.com/docs/services).

1. Import the repository into Vercel with the project root at the **repository root** (not `frontend/` or `backend/`).
2. Set `DJANGO_SECRET_KEY` for Production and Preview. Generate one locally and paste it straight into Vercel:
   ```bash
   python -c "import secrets; print(secrets.token_urlsafe(50))"
   ```
3. Enable Vercel system environment variables so `VERCEL_URL` reaches Django's `ALLOWED_HOSTS`.
4. For a custom domain, add it to `DJANGO_ALLOWED_HOSTS` (comma-separated hostnames, no scheme).
5. Deploy, open `/api/health/`, then run one sample trip end to end.

Function `maxDuration` is 60 s. See the waypoint-fallback limitation in [architecture.md](architecture.md#known-limitations).

## Configuration

| Variable | Default | Notes |
|---|---|---|
| `DJANGO_SECRET_KEY` | Dev-only key when `DEBUG` is on | Required when `DEBUG` is off; startup fails without it |
| `DJANGO_DEBUG` | `True` locally, `False` on Vercel | Accepts `1`, `true`, `yes` |
| `DJANGO_ALLOWED_HOSTS` | empty | Added to `localhost`, `127.0.0.1`, `[::1]` and the Vercel URLs |
| `VERCEL_URL`, `VERCEL_PROJECT_PRODUCTION_URL` | set by Vercel | Added to `ALLOWED_HOSTS` automatically |

Provider endpoints are hard-coded public URLs. Pointing at self-hosted OSRM or a paid geocoder means editing `backend/api/providers/`.

## Continuous integration

`.github/workflows/ci.yml` runs on pushes to `main`, pull requests and manual dispatch.

| Job | Matrix | Steps |
|---|---|---|
| Backend | Python 3.10, 3.12 | `pip install`, `manage.py test api`, `manage.py check` |
| Frontend | Node 22, 24 | `npm ci`, `npm run typecheck`, `npm run build` |

CI validates code only. It does not deploy and does not call live providers; every provider is mocked in tests.

## Troubleshooting

Isolate the layer first: is Django up (`/api/health/`), is Vite up, and what does the network panel show?

| Symptom | Likely cause | Fix |
|---|---|---|
| Fetch or network error in the browser | Django not running, or Vite cannot reach port 8000 | Start Django on `127.0.0.1:8000`; if you use another port, update the proxy in `frontend/vite.config.ts` |
| `400` | Bad input, unknown place, no drivable route, departure out of window | Use a more specific "City, ST"; keep departure within 10 days |
| `502` | Provider timeout, outage, persistent rate limit, or no third distinct route | Wait and retry; try different endpoints. Do not hammer public providers |
| Blank map tiles | OpenStreetMap tiles blocked or offline | Check network; analysis still works without tiles |
| Production `400 Bad Request` on every call | Host not in `ALLOWED_HOSTS` | Enable Vercel system env vars or set `DJANGO_ALLOWED_HOSTS` |
| Production startup crash | `DJANGO_SECRET_KEY` missing | Set it in Vercel and redeploy |

## Production readiness gaps

Before real traffic: a shared cache and rate limiter across instances, provider failover or paid tiers, request logging and error tracking, and a decision on whether trips need to be stored or audited.
