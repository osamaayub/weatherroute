# ⚙️ Configuration

> [!TIP]
> **Local development needs no configuration.** No `.env` file, no API keys. You only need this page when deploying.

**On this page**

1. [Environment variables](#1-environment-variables)
2. [Generate a secret key](#2-generate-a-secret-key)
3. [Debug mode](#3-debug-mode)
4. [Allowed hosts](#4-allowed-hosts)
5. [Hard-coded settings](#5-hard-coded-settings)

---

## 1. Environment variables

| Variable | Required? | Default | What it does |
|---|---|---|---|
| `DJANGO_SECRET_KEY` | **Yes, in production** | Development-only key when debug is on | Signs Django internals. The app refuses to start without it when debug is off |
| `DJANGO_DEBUG` | No | `True` locally, `False` on Vercel | Shows detailed errors. Accepts `1`, `true` or `yes` |
| `DJANGO_ALLOWED_HOSTS` | Only for custom domains | empty | Extra hostnames Django will answer, comma-separated |
| `VERCEL_URL` | Set by Vercel | | Added to allowed hosts automatically |
| `VERCEL_PROJECT_PRODUCTION_URL` | Set by Vercel | | Added to allowed hosts automatically |

All of these are read in `backend/weatherroute/settings.py`.

---

## 2. Generate a secret key

```bash
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

Copy the output straight into your hosting provider's environment settings.

> [!CAUTION]
> Never commit a secret key or paste it into chat or issues. `.env` files are already listed in `.gitignore`.

---

## 3. Debug mode

| Where | Default | Why |
|---|---|---|
| Your computer | On | Helpful error pages while developing |
| Vercel | Off | Detected through the `VERCEL=1` variable Vercel sets |

To force it off locally, for example to test production behaviour:

```bash
DJANGO_DEBUG=false DJANGO_SECRET_KEY=test-key python manage.py runserver
```

---

## 4. Allowed hosts

Django only answers requests for hostnames it trusts. These are always allowed:

- `localhost`, `127.0.0.1`, `[::1]`
- `VERCEL_URL` and `VERCEL_PROJECT_PRODUCTION_URL`, when Vercel provides them

For a custom domain, add it without `https://`:

```text
DJANGO_ALLOWED_HOSTS=weatherroute.example.com,www.weatherroute.example.com
```

> [!WARNING]
> If every API call returns `400 Bad Request` after deploying, the hostname is missing from allowed hosts.

---

## 5. Hard-coded settings

These are not environment variables. Change them in code if you need to.

| Setting | Value | File |
|---|---|---|
| Geocoding service | `nominatim.openstreetmap.org` | `backend/api/providers/geocoding.py` |
| Routing service | `router.project-osrm.org` | `backend/api/providers/osrm.py` |
| Weather service | `api.open-meteo.com` | `backend/api/providers/open_meteo.py` |
| Request timeout | 30 seconds | `backend/api/providers/common.py` |
| Retries on HTTP 429 | 2, waiting at most 5 seconds each | `backend/api/providers/common.py` |
| Departure window | 1 hour ago to 10 days ahead | `backend/api/services/trip_analysis.py` |
| Dev proxy target | `http://127.0.0.1:8000` | `frontend/vite.config.ts` |

---

[← Testing](testing.md) · [Documentation home](../README.md) · [Deployment →](deployment.md)
