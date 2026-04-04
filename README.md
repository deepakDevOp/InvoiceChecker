# GST Reconciliation

Automated GSTR-2B vs Purchase Register reconciliation web application for Chartered Accountants.

---

## Prerequisites

| Tool | Version | Notes |
|------|---------|-------|
| Python | 3.11+ | `python --version` |
| PostgreSQL | 15+ | Running locally on port 5432 |
| Redis | 7+ | Running locally on port 6379 |
| pip / venv | latest | included with Python |

### Install PostgreSQL (Windows)
```powershell
# Option A — Chocolatey
choco install postgresql15

# Option B — download installer from https://www.postgresql.org/download/windows/
```

### Install Redis (Windows)
```powershell
# Option A — Chocolatey
choco install redis-64

# Option B — use the Windows port by Memurai (drop-in Redis replacement)
# https://www.memurai.com/
```

---

## Local Setup

### 1. Clone the repo and create a virtual environment
```powershell
cd C:\InvoiceChecker
python -m venv .venv
.venv\Scripts\activate
```

### 2. Install dependencies
```powershell
pip install -r requirements.txt
```

### 3. Configure environment
```powershell
copy .env.example .env
# Edit .env if your Postgres or Redis settings differ from the defaults
```

Default `.env` values assume:
- Postgres: `localhost:5432`, user `gst_user`, password `gst_password`, db `gst_reconciliation`
- Redis: `localhost:6379`

### 4. Create the Postgres database and user
```sql
-- In psql as superuser:
CREATE USER gst_user WITH PASSWORD 'gst_password';
CREATE DATABASE gst_reconciliation OWNER gst_user;
\c gst_reconciliation
CREATE EXTENSION IF NOT EXISTS pgcrypto;
```

### 5. Run database migrations
```powershell
alembic upgrade head
```

### 6. Start the API server
```powershell
uvicorn app.main:app --reload
# API available at http://localhost:8000
# Docs available at http://localhost:8000/docs
```

### 7. Start the Celery worker (Phase 2+)
```powershell
# In a separate terminal with .venv activated
celery -A app.core.celery_app worker -Q parsing,reconciliation --loglevel=info
```

### 8. (Optional) Start both with Honcho
```powershell
pip install honcho
honcho start
# Reads Procfile and starts both web and worker
```

---

## Running Tests

```powershell
# All tests
pytest tests/ -v

# Single phase
pytest tests/phase1/ -v

# With coverage
pytest tests/ --cov=app --cov-report=term-missing
```

---

## Security & Static Code Analysis (SAST)

We leverage **Bandit** dynamically nested inside the **pre-commit** boundary to natively block insecure code. The hook triggers implicitly upon executing a `git push`. 

To manually scan your workflow without committing:
```powershell
# Scan all local domains explicitly
pre-commit run --all-files
```

---

## Project Structure

```
app/
├── main.py                    # FastAPI app factory, mounts all routers
├── core/
│   ├── config.py              # pydantic-settings: reads .env
│   ├── database.py            # SQLAlchemy async engine + Base
│   ├── security.py            # JWT, bcrypt helpers  (Day 1.3)
│   ├── dependencies.py        # get_db, get_redis, get_current_firm  (Day 1.4)
│   ├── redis_client.py        # async Redis connection factory  (Day 1.4)
│   ├── celery_app.py          # Celery factory  (Day 2.1)
│   └── storage.py             # file save/load abstraction  (Day 2.1)
├── auth/                  # Phase 1 — login, tokens, custom exception traces
├── clients/               # Phase 1 — Client compliance boundary mappings
└── modules/
    ├── firms/                 # Phase 1 — CA Firm profile overrides
    ├── uploads/               # Phase 2 — file upload, job tracking, WebSocket
    ├── parser/                # Phase 2 — FileParserTask, normalizer, validator
    ├── reconciliation/        # Phase 3 — MatchingEngineTask, engine, models
    ├── reports/               # Phase 4 — summary, records listing, Excel export
    └── admin/                 # Phase 5 — admin routes, health, firm settings

alembic/                       # database migrations
tests/
├── conftest.py
├── phase1/
├── phase2/
├── phase3/
├── phase4/
└── phase5/
```

---

## API Documentation

Once the server is running, interactive docs are available at:
- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

---

## Build Phases

See [GST_Reconciliation_Sprint_Plan.md](GST_Reconciliation_Sprint_Plan.md) for the full day-by-day implementation plan.

| Phase | Focus |
|-------|-------|
| 1 | User Onboarding — auth, clients |
| 2 | File Upload & Async Parsing |
| 3 | Reconciliation Engine |
| 4 | Reports & Excel Export |
| 5 | Admin & Configuration |
