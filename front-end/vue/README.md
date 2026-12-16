# Vue frontend

The alternative CDIS frontend implementation: Vue 3, TypeScript and Vite. It follows the same CDIS HTTP API contract as the React frontend and is declared as the **vue** frontend in the root manifest. It can be paired with Express or FastAPI when that combination is selected in the manifest.

## Stack

- Vue 3, TypeScript, Vite and Vue Router
- Pinia for session state
- TanStack Vue Query for server state and cache invalidation
- Axios with cookie credentials, CSRF headers and coordinated refresh-token rotation
- Zod for client-side form validation
- ECharts for charts and graphs
- Leaflet for maps

## Optional UI library integrations

The CDIS CLI can generate this frontend with its existing styling (the default) or with PrimeVue, Element Plus, Vuetify, Quasar or Naive UI. For example:

~~~bash
cdis create my-app --frontend vue --backend fastapi --frontend-ui primevue
~~~

The CLI installs the selected dependencies and configures the applicable Vue plugin or Vite integration. Naive UI components can be imported directly. Existing CDIS pages and design tokens are not automatically replaced. The CLI avoids importing global library stylesheets and CSS resets; some libraries require an explicit stylesheet/theme import before their components have their intended appearance. Add that styling deliberately and check for unintended effects on existing CDIS screens.

## Requirements and local development

- Node.js 22 or newer
- npm
- A reachable Express or FastAPI backend implementing the CDIS API contract

From the repository root, start the local MySQL service:

~~~bash
docker compose -f deployment/compose/compose.dev.yaml up -d --wait
~~~

Then run the Vue app:

~~~bash
cd front-end/vue
cp .env.example .env
npm ci
npm run dev
~~~

The Vite development server normally listens on http://localhost:5173.

## Environment

The checked-in example contains:

| Variable | Example/default | Purpose |
|---|---|---|
| VITE_APP_NAME | CDIS | UI and browser title |
| VITE_APP_ENV | development | Frontend environment label |
| VITE_API_BASE_URL | http://localhost:4000/api/v1 | Backend API base URL |

Set VITE_API_BASE_URL to the selected backend's API base URL. For local development, set the backend's CORS_ORIGIN to the exact Vite origin. Never put secrets in Vite environment variables; they are exposed to the browser.

## Commands

Run these from **front-end/vue**:

~~~bash
npm ci
npm run dev
npm run lint
npm test
npm run build
npm run preview
~~~

The build script runs vue-tsc and then creates the production Vite bundle.

## Docker Compose

The base local Compose stack defaults to React. To build the Vue frontend instead, set this in **deployment/compose/.env**:

~~~dotenv
FRONTEND_BUILD_CONTEXT=../../front-end/vue
~~~

Then run the integrated stack from **deployment/**:

~~~bash
./scripts/e2e-up.sh
~~~

To use FastAPI as well, keep the Vue build-context setting and run:

~~~bash
CDIS_BACKEND=fastapi ./scripts/e2e-up.sh
~~~

The script uses the base Compose file and adds the FastAPI overlay when CDIS_BACKEND=fastapi.

## Feature and validation notes

The Vue application includes authentication, session restoration, permission-gated routes, dashboard maps, charts, graphs, tables, user/role management and account settings. Its component and browser-test coverage is not identical to React's; use the Vue workflow and shared browser-suite results rather than assuming feature or test parity.

The repository's Vue + Express and Vue + FastAPI browser combinations are exercised by **.github/workflows/four-stack-e2e.yml**. For deployment configuration and the production image overlay, see [deployment/README.md](../../deployment/README.md).
