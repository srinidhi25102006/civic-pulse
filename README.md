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

### Endpoints

- Backend: http://localhost:8000 (Swagger docs at /docs)
- Frontend: http://localhost:5173
- MySQL: localhost:3307 (user `civicpulse`, db `civicpulse`)
