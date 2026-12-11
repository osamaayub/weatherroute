# 🛠️ Installation

Set up WeatherRoute on your computer from scratch. This takes about 10 minutes.

**On this page**

1. [Install the tools](#1-install-the-tools)
2. [Clone the repository](#2-clone-the-repository)
3. [Run the backend](#3-run-the-backend)
4. [Run the frontend](#4-run-the-frontend)
5. [Check everything works](#5-check-everything-works)
6. [Stop, update or uninstall](#6-stop-update-or-uninstall)

---

## 1. Install the tools

| Tool | Version | Check if installed | Download |
|---|---|---|---|
| Git | any recent | `git --version` | [git-scm.com](https://git-scm.com/downloads) |
| Python | **3.10 or newer** (3.12 recommended) | `python3 --version` (Windows: `python --version`) | [python.org](https://www.python.org/downloads/) |
| Node.js | **22 or newer** (npm is included) | `node --version` | [nodejs.org](https://nodejs.org/) |

You also need an internet connection while the app runs. It calls free public services for places, routes and weather. **No API keys, accounts or database are needed.**

<details>
<summary><b>Windows tips</b></summary>

- During the Python install, tick **"Add python.exe to PATH"**.
- If typing `python` opens the Microsoft Store, Python is not on your PATH. Reinstall with the box ticked, then open a new terminal.

</details>

<details>
<summary><b>macOS tips</b></summary>

With [Homebrew](https://brew.sh/):

```bash
brew install git python@3.12 node
```

</details>

<details>
<summary><b>Ubuntu / Debian tips</b></summary>

```bash
sudo apt update
sudo apt install git python3 python3-venv python3-pip
```

The Node.js in older Ubuntu repositories is too old. Install Node 22 from [nodejs.org](https://nodejs.org/) or with [nvm](https://github.com/nvm-sh/nvm):

```bash
nvm install 22
```

</details>

---

## 2. Clone the repository

```bash
git clone https://github.com/osamaayub/weatherroute.git
cd weatherroute
```

You should see these folders:

```text
weatherroute/
├── backend/
├── frontend/
├── docs/
└── README.md
```

> [!IMPORTANT]
> You will use **two terminals**: one for the backend, one for the frontend. Both must stay open while you use the app.

---

## 3. Run the backend

The backend is a Django API. It runs at `http://127.0.0.1:8000`. Its only Python dependency is Django.

Pick your system:

<details open>
<summary><b>macOS / Linux</b></summary>

```bash
cd backend

# Create an isolated Python environment for this project
python3 -m venv .venv

# Turn it on. Your prompt will now start with (.venv)
source .venv/bin/activate

# Install dependencies
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

# Start the API
python manage.py runserver 127.0.0.1:8000
```

</details>

<details>
<summary><b>Windows PowerShell</b></summary>

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python manage.py runserver 127.0.0.1:8000
```

If PowerShell says *"running scripts is disabled"*, run this, then activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
```

This only affects the current window.

</details>

<details>
<summary><b>Windows Command Prompt</b></summary>

```bat
cd backend
python -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
python manage.py runserver 127.0.0.1:8000
```

</details>

When it is running you will see:

```text
Starting development server at http://127.0.0.1:8000/
```

> [!NOTE]
> There is no database, so you do **not** need `python manage.py migrate`. The "This is a development server" warning is normal.

**Leave this terminal open.**

---

## 4. Run the frontend

Open a **second terminal** in the `weatherroute` folder.

```bash
cd frontend

# Install the exact versions in package-lock.json
npm ci

# Start the dev server
npm run dev
```

You will see:

```text
  ➜  Local:   http://localhost:5173/
```

Open that address in your browser.

<details>
<summary><b>What does npm install?</b></summary>

| Package | Used for |
|---|---|
| `react`, `react-dom` | The user interface |
| `leaflet`, `react-leaflet`, `leaflet.heat` | The map, route lines and heatmap |
| `react-day-picker` | The departure date picker |
| `vite`, `@vitejs/plugin-react` | Dev server and production build |
| `typescript`, `@types/*` | Type checking |
| `tailwindcss`, `@tailwindcss/postcss`, `postcss` | Styling |

</details>

<details>
<summary><b>How do the frontend and backend connect?</b></summary>

The frontend sends requests to `/api/...`. In development, Vite forwards them to Django at `http://127.0.0.1:8000` (configured in `frontend/vite.config.ts`). That is why both servers must run, and why no CORS setup or `.env` file is needed.

```mermaid
flowchart LR
    Browser["Browser<br/>localhost:5173"] -->|"/api/..."| Vite["Vite dev server"]
    Vite -->|"proxy"| Django["Django<br/>127.0.0.1:8000"]
```

</details>

---

## 5. Check everything works

| Check | How | Expected |
|---|---|---|
| Backend is up | Open http://127.0.0.1:8000/api/health/ | `{"status": "ok"}` |
| Frontend reaches backend | Open http://localhost:5173/api/health/ | `{"status": "ok"}` |
| Full app | Open http://localhost:5173 and click **Compare routes** | Three route cards and a map after a few seconds |

All good? Continue to **[Using the app →](using-the-app.md)**

Something wrong? See **[Troubleshooting](troubleshooting.md)**.

---

## 6. Stop, update or uninstall

| Task | Command |
|---|---|
| Stop a server | Press `Ctrl + C` in its terminal |
| Leave the Python environment | `deactivate` |
| Get the latest code | `git pull` |
| Refresh backend packages | `python -m pip install -r requirements.txt` (environment active) |
| Refresh frontend packages | `npm ci` (in `frontend/`) |
| Uninstall | Delete `backend/.venv/` and `frontend/node_modules/`. Nothing is installed globally |

---

[← Documentation home](../README.md) · [Using the app →](using-the-app.md)
