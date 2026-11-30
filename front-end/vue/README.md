# Vue frontend

This directory contains the alternative CDIS frontend implementation: Vue 3, TypeScript and Vite. It is selected with the `vue` frontend ID in `cdis-template.json`. It is designed to consume the same versioned API contract as the React frontend and can be paired with either declared backend: Express or FastAPI.

## Stack

- Vue 3, TypeScript, Vite and Vue Router
- Pinia for client/session state
- TanStack Vue Query for server state
- Axios with cookie credentials, CSRF headers and refresh handling
- Zod for client-side validation
- ECharts and Leaflet
- ESLint and Vitest

## Local setup

Start the MySQL development service from the repository root when required by the selected backend:

```bash
docker compose -f deployment/compose/compose.dev.yaml up -d --wait
```

Then, from this directory:

```bash
npm ci
cp .env.example .env
npm run dev
```

The Vite development server defaults to `http://localhost:5173`. Set `VITE_API_BASE_URL` to the selected backend API base URL, normally `http://localhost:4000/api/v1` for local host-based development. Configure the backend to allow credentialed CORS requests from the frontend origin.

All `VITE_` variables are public build-time values. Do not place secrets in them.

## Quality checks

```bash
npm run lint
npm test
npm run build
```

`npm run build` runs `vue-tsc` and Vite. The production output is written to `dist/`.

## Docker and integrated deployment

The Vue Dockerfile builds the SPA and serves it with Nginx. The local Compose stack defaults to React; select Vue by setting this in `deployment/compose/.env`:

```dotenv
FRONTEND_BUILD_CONTEXT=../../front-end/vue
```

Then run the deployment stack from `deployment/` using the commands in the [deployment guide](../../deployment/README.md). The production Vue overlay uses `FRONTEND_IMAGE_VUE` and the selected frontend version.

## Feature coverage and parity

The Vue implementation includes authentication and registration, session restoration, permission-aware navigation, dashboard map visualizations, charts, graphs, tables, user/role management and account settings. The Vue + Express and Vue + FastAPI browser integration combinations are defined in `.github/workflows/four-stack-e2e.yml`. Review the latest workflow results before treating a particular commit as validated.

Frontend route guards are a usability layer only. The backend remains responsible for enforcing authorization.

## Related documentation

- [Template overview](../../README.md)
- [React frontend](../react/README.md)
- [Express backend](../../back-end/express/README.md)
- [FastAPI backend](../../back-end/fastapi/README.md)
- [Deployment and integration tests](../../deployment/README.md)