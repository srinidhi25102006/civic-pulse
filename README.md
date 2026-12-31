# civic-pulse
AI-Powered Civic Complaint Intelligence Platform

## How to run

Prerequisites: Git, Python 3.10+, Node 18+, Docker Desktop (running).

### 1. Start MySQL (Docker)

```cmd
docker compose up -d
```

Confirm it is healthy with `docker compose ps` (STATUS should show `healthy`).

### 2. Start the backend (FastAPI)

Open a terminal in the `backend` folder, activate the virtual environment, then run:

```cmd
.\venv\Scripts\Activate.ps1
py -m uvicorn app.main:app --reload
```

Then open http://localhost:8000/docs for the API docs.
Test: http://localhost:8000/health and http://localhost:8000/health/db

### 3. Start the frontend (React)

Open a terminal in the `frontend` folder and run:

```cmd
npm install
npm run dev
```

Open http://localhost:5173 — it shows `Backend: ok` when connected.

### 4. Seed the database (sample data)

From the `backend` folder (with venv activated):

```cmd
$env:PYTHONPATH="."
.\venv\Scripts\python.exe seed.py
```

Run it twice to confirm it is idempotent (no duplicates). It refuses to run if
`SEED_ADMIN_PASSWORD` or `SEED_USER_PASSWORD` is missing, empty, or still set to the
example value in `.env.example`.

### Sample login emails (passwords in `.env`)

- Admin: `admin@civicpulse.example`
- Citizens: `citizen1@example.com`, `citizen2@example.com`, `citizen3@example.com`
- Leads: `lead.roads@example.com`, `lead.sanitation@example.com`, `lead.drainage@example.com`,
  `lead.electricity@example.com`, `lead.waterandsewage@example.com`

Sample leads have `must_change_password = true` on first login.

### Endpoints

- Backend: http://localhost:8000 (Swagger docs at /docs)
- Frontend: http://localhost:5173
- MySQL: localhost:3307 (user `civicpulse`, db `civicpulse`)
