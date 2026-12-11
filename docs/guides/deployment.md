# 🚀 Deployment

Put WeatherRoute online. The recommended option is Vercel, which runs both the frontend and the Django API in one project.

**On this page**

1. [How the deployment works](#1-how-the-deployment-works)
2. [Deploy to Vercel](#2-deploy-to-vercel)
3. [Verify the deployment](#3-verify-the-deployment)
4. [Self-hosting](#4-self-hosting)
5. [Before real traffic](#5-before-real-traffic)

---

## 1. How the deployment works

```mermaid
flowchart LR
    User["Browser"] --> Vercel["Vercel"]
    Vercel -->|"/api/*"| Django["Django service<br/>(backend/)"]
    Vercel -->|"everything else"| React["React static files<br/>(frontend/)"]
```

`vercel.json` in the repository root defines two Vercel Services:

| Service | Folder | Entry point |
|---|---|---|
| `frontend` | `frontend/` | Vite build |
| `backend` | `backend/` | `weatherroute.wsgi:application`, up to 60 seconds per request |

The browser calls the same domain for `/api`, so **no CORS setup or backend URL** is needed.

> [!NOTE]
> Vercel Services is a beta feature. See the [Vercel Services docs](https://vercel.com/docs/services).

---

## 2. Deploy to Vercel

### Step 1: Import the project

1. Push the repository to GitHub.
2. In Vercel, click **Add New → Project** and import the repository.
3. Leave **Root Directory** as the repository root.

> [!IMPORTANT]
> Do **not** choose `frontend/` or `backend/` as the root directory. `vercel.json` needs to see both.

### Step 2: Add the secret key

1. Generate one (see [Configuration](configuration.md#2-generate-a-secret-key)).
2. Go to **Settings → Environment Variables**.
3. Add `DJANGO_SECRET_KEY` for **Production** and **Preview**.

### Step 3: Expose system variables

Make sure **Automatically expose System Environment Variables** is turned on. Django uses `VERCEL_URL` to trust the deployment's hostname.

### Step 4: Deploy

Click **Deploy**, or from your computer:

```bash
npx vercel@latest          # preview deployment
npx vercel@latest --prod   # production deployment
```

After the first setup, every push to `main` deploys automatically.

### Step 5: Custom domain (optional)

Add the domain in Vercel, then set `DJANGO_ALLOWED_HOSTS` to that hostname and redeploy.

---

## 3. Verify the deployment

| Check | URL or action | Expected |
|---|---|---|
| API health | `https://<your-app>.vercel.app/api/health/` | `{"status": "ok"}` |
| Frontend | `https://<your-app>.vercel.app/` | The trip form loads |
| Full trip | Click **Compare routes** | Three route cards and a map |
| Slider | Drag to +48 | Results refresh without errors |

If something fails, see [Troubleshooting: deployment problems](troubleshooting.md#3-deployment-problems).

---

## 4. Self-hosting

Run the two parts separately.

**Frontend:** build static files and serve them with any web server (Nginx, Caddy, a CDN).

```bash
cd frontend
npm ci
npm run build      # output in frontend/dist/
```

**Backend:** run the WSGI app with a production server such as Gunicorn.

```bash
cd backend
pip install -r requirements.txt gunicorn
export DJANGO_DEBUG=false
export DJANGO_SECRET_KEY="<your key>"
export DJANGO_ALLOWED_HOSTS="your.domain.com"
gunicorn weatherroute.wsgi:application --bind 0.0.0.0:8000 --timeout 60
```

Then configure your web server to send `/api/` to the backend and everything else to `frontend/dist/`, on the **same domain**.

> [!WARNING]
> `python manage.py runserver` is for development only. Do not use it in production.

---

## 5. Before real traffic

These are not needed for the demo, but matter for real use:

- [ ] A shared cache and rate limiter across instances (for example Redis)
- [ ] Paid or self-hosted routing, geocoding and weather providers
- [ ] Error tracking and request logging
- [ ] Monitoring on `/api/health/`
- [ ] A decision on whether trips must be stored or audited

---

[← Configuration](configuration.md) · [Documentation home](../README.md) · [Troubleshooting →](troubleshooting.md)
