# CDIS deployment

This directory contains the Docker Compose stacks, Apache reverse proxy, deployment/rollback scripts and Playwright end-to-end suite for the canonical modular CDIS template. It supports the selectable React/Vue frontends and Express/FastAPI backends.

## Stack selection

| Frontend | Backend | Local Compose selection | Production selection |
|---|---|---|---|
| React | Express | Base `compose.yaml` | Base `compose.production.yaml` |
| React | FastAPI | Add `compose.fastapi.yaml` | Add `compose.production.fastapi.yaml` |
| Vue | Express | Set `FRONTEND_BUILD_CONTEXT=../../front-end/vue` | Add `compose.production.vue.yaml` |
| Vue | FastAPI | Vue build-context override plus `compose.fastapi.yaml` | Add both production overlays |

The canonical manifest declares all four pairings. The CI workflows cover React + Express in the main workflow, React + FastAPI in `fastapi-backend.yml`, and Vue + Express / Vue + FastAPI in `four-stack-e2e.yml`. Check the latest run results; a workflow definition alone is not evidence that a run passed.

## Compose files

- `compose/compose.dev.yaml`: MySQL development database only, exposed on `127.0.0.1:3308` for host-run applications.
- `compose/compose.yaml`: local integrated stack, defaulting to React + Express; the reverse proxy is exposed on `127.0.0.1:8080`.
- `compose/compose.fastapi.yaml`: local FastAPI backend and Alembic/seed job overlay.
- `compose/compose.production.yaml`: production base stack using pinned image versions.
- `compose/compose.production.vue.yaml`: production Vue frontend image overlay.
- `compose/compose.production.fastapi.yaml`: production FastAPI backend and migration overlay.
- `compose/compose.https-init.yaml` and `compose/compose.https.yaml`: certificate bootstrap and steady-state HTTPS overlays.

Compose's `migrate` service is a one-off job; `docker compose up` does not run it automatically. The `e2e-up.sh` and `deploy.sh` scripts invoke it explicitly.

## Local integrated stack

From this directory, create the local environment file and fill in the required values from `env/production.env.example`:

```bash
cp env/production.env.example compose/.env
```

Set `PUBLIC_ORIGIN=http://localhost:8080`, `DB_PASSWORD`, `DB_ROOT_PASSWORD` and a unique local `JWT_ACCESS_SECRET`. The example file includes development-safe placeholders; do not use those placeholders for a real deployment.

Start the default React + Express stack:

```bash
./scripts/e2e-up.sh
```

Start React + FastAPI instead:

```bash
CDIS_BACKEND=fastapi ./scripts/e2e-up.sh
```

To use Vue, add `FRONTEND_BUILD_CONTEXT=../../front-end/vue` to `compose/.env` before running the script. Combine that with `CDIS_BACKEND=fastapi` for Vue + FastAPI. The script builds the selected images, starts MySQL/backend/frontend/reverse proxy, waits for `/health`, then runs the migration and seed job. The application is available at `http://localhost:8080`.

The local stack seeds a known E2E admin by default. It binds to loopback only; do not expose it to an untrusted network. To stop the stack, run the matching `docker compose ... down` command from this directory; add `-v` only when you intentionally want to remove the local database volume.

## Production configuration

Copy `env/production.env.example` to `compose/.env.production` on the deployment host and configure real values. Important settings include:

- `PUBLIC_ORIGIN`, database credentials and a unique `JWT_ACCESS_SECRET`.
- `FRONTEND_IMAGE` and `BACKEND_IMAGE` for the default React and Express images.
- `FRONTEND_IMAGE_VUE` when deploying Vue.
- `BACKEND_IMAGE_FASTAPI` when deploying FastAPI.
- Optional `SEED_ADMIN_EMAIL` and `SEED_ADMIN_PASSWORD` for initial admin creation.
- Optional `ALLOW_SELF_REGISTRATION` (production defaults to false) and `HTTP_PORT`.

The CI `publish` job publishes images to GHCR after the validation jobs pass on a push to `main`. It publishes separate images for React, Vue, Express and FastAPI, tagged with the commit SHA and `main`. Configure the image repository names in `.env.production` to match the published packages. If packages are private, authenticate the server to GHCR with read access.

## Deploy and rollback

Run from this directory after configuring `compose/.env.production`:

```bash
./scripts/deploy.sh <frontend-version> <backend-version> [react|vue] [express|fastapi]
./scripts/rollback.sh
```

Use immutable image tags, preferably the same commit SHA for frontend and backend when deploying a single template revision. The script selects the required production overlays, pulls images, runs the backend migration/seed job before switching traffic, records the previous version pair, starts the new stack and performs health checks. A failed migration aborts before the running application is switched.

Rollback restores the previous image versions and stack selection; it does not downgrade the database schema. Migrations must therefore remain backward-compatible with the previously deployed application version. Review the migration and rollback procedure before using it with production data.

## HTTPS

`scripts/setup-https.sh` bootstraps Let's Encrypt certificates and switches the Compose stack to the HTTPS overlay. It requires a real domain pointing to the host and inbound HTTP access for the ACME challenge. After setup, retain `compose/.env.https`; deployment and rollback scripts include the HTTPS overlay when that file exists. Certificate renewal is an operator responsibility; follow the renewal commands and prerequisites in the script and review them for your host.

## CI and continuous deployment

- `.github/workflows/ci.yml` runs the primary React + Express checks and E2E, validates Vue and FastAPI, then publishes all four implementation images on `main` after validation succeeds.
- `.github/workflows/fastapi-backend.yml` runs the React + FastAPI browser integration.
- `.github/workflows/four-stack-e2e.yml` runs the Vue + Express and Vue + FastAPI browser integrations.
- `.github/workflows/deploy.yml` is optional continuous deployment. It is disabled unless the repository variable `DEPLOY_ENABLED` is set to `true`, and it requires a configured self-hosted runner on the deployment host. Repository variables `DEPLOY_FRONTEND_STACK` and `DEPLOY_BACKEND_STACK` select the default automatic deployment stack.

CI and deployment configuration being present does not mean a production server or self-hosted runner is already configured. Real deployment also requires host setup, secrets, registry access, DNS/TLS and operational monitoring.

## E2E tests

The Playwright suite in `e2e/` tests the integrated browser-to-API flow against a running stack. Install its dependencies and browser from this directory:

```bash
npm ci
npx playwright install chromium
npm run test:e2e
```

Bring up the appropriate stack first with `./scripts/e2e-up.sh`. The suite uses `E2E_BASE_URL` (default `http://localhost:8080`) and the seeded admin credentials configured in the environment. See `e2e/` and `playwright.config.ts` for the exact test coverage and configuration.

## Related documentation

- [Template overview](../README.md)
- [React frontend](../front-end/react/README.md)
- [Vue frontend](../front-end/vue/README.md)
- [Express backend](../back-end/express/README.md)
- [FastAPI backend](../back-end/fastapi/README.md)
- [Deployment standards](../docs/standards/deployment.md)
- [Docker standards](../docs/standards/docker.md)