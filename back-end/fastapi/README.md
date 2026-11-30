# FastAPI backend

This directory contains the Python alternative to the default Express backend. It is selected with the `fastapi` backend ID in `cdis-template.json`. It implements the shared versioned API contract used by the React and Vue frontends, including authentication, role/permission behavior and demonstration endpoints.

## Stack

- Python 3.12+ and FastAPI
- Pydantic Settings
- SQLAlchemy 2 async ORM with MySQL through `asyncmy`
- Alembic migrations
- JWT access cookies and hashed, rotating opaque refresh tokens
- CSRF double-submit cookies, account lockout, rate limiting and security headers
- Pytest and Ruff

## Local setup

Start the MySQL development service from the repository root:

```bash
docker compose -f deployment/compose/compose.dev.yaml up -d --wait
```

Then, from this directory:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
alembic upgrade head
python -m app.seed
uvicorn app.main:app --reload --port 4000
```

On Windows PowerShell, activate the environment with `.venv\Scripts\Activate.ps1`. The API listens on port `4000`; interactive OpenAPI documentation is available at `/docs`.

Set `CORS_ORIGIN` to the selected frontend origin and replace `JWT_ACCESS_SECRET` with a unique random value of at least 32 characters. The example file documents the available environment variables.

## Migrations, seed and tests

- `alembic upgrade head` applies the committed database migrations.
- `python -m app.seed` idempotently seeds roles, permissions, optional initial-admin data and synthetic demonstration data.
- `pytest` runs the backend tests.
- `ruff check .` runs lint checks.
- `ruff format .` is available when Ruff formatting is enabled for the project; the base template does not add a `[tool.ruff.format]` section by default.

## API compatibility

The implementation provides the health, authentication, user, role and demo API routes documented in the routers under `app/routers/`. Success and error response envelopes, cookie behavior, CSRF header and permission keys are intended to match Express. The shared browser integration workflows exercise React + FastAPI and Vue + FastAPI; inspect their latest results for the commit being evaluated.

## Deployment status and operational cautions

FastAPI has a Dockerfile, a local Compose overlay (`deployment/compose/compose.fastapi.yaml`), a production Compose overlay (`deployment/compose/compose.production.fastapi.yaml`), and a dedicated GHCR image publishing step in the root CI workflow. The deployment script selects the FastAPI production overlay when `fastapi` is selected. This means the repository contains a production deployment path; it does not by itself prove that a live production server has been configured or deployed.

SlowAPI's default in-memory rate-limit storage is suitable only for a single-process deployment. Use shared storage or an upstream gateway policy for multi-worker or multi-instance production. Set `TRUST_PROXY_HOPS` only to the number of trusted proxies in front of the app. Review secrets, TLS, database backups and migration compatibility before production use.

## Related documentation

- [Template overview](../../README.md)
- [Express backend](../express/README.md)
- [React frontend](../../front-end/react/README.md)
- [Vue frontend](../../front-end/vue/README.md)
- [Deployment](../../deployment/README.md)
- [Security standards](../../docs/standards/security.md)