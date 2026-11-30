# React frontend

This directory contains the default CDIS frontend implementation: React 19, TypeScript and Vite. It is one selectable frontend in the canonical template; the alternative is [Vue](../vue/README.md). Both frontends are intended to use the same versioned API contract and can be paired with either the Express or FastAPI backend declared in `cdis-template.json`.

## Stack

- React 19, TypeScript and Vite
- React Router
- TanStack Query and TanStack Table
- React Hook Form and Zod
- Axios with cookie credentials and token-refresh handling
- Tailwind CSS, Recharts and React-Leaflet
- Vitest and React Testing Library

## Local setup

Start the MySQL development service from the repository root if the selected backend needs it:

```bash
docker compose -f deployment/compose/compose.dev.yaml up -d --wait
```

Then, from this directory:

```bash
npm ci
cp .env.example .env
npm run dev
```

The Vite development server defaults to `http://localhost:5173`. Set `VITE_API_BASE_URL` in `.env` to the selected backend's API base URL, normally `http://localhost:4000/api/v1` for local host-based development. The backend must allow the frontend origin through its CORS configuration.

All `VITE_` values are embedded in the browser build. Never put secrets, passwords, private tokens or other confidential values in frontend environment variables.

## Quality checks

```bash
npm run lint
npm test
npm run build
```

`npm run build` runs the TypeScript project build and creates the Vite production bundle in `dist/`. `npm run preview` serves that build locally.

## Structure

```text
src/
├── api/          API client, interceptors, response and error types
├── app/          Providers and application shell
├── auth/         Authentication context, forms, hooks and route guards
├── config/       Environment and navigation configuration
├── features/     Dashboard, users, charts, graphs, tables and settings
├── layouts/      Public and protected layouts
├── routes/       Application route definitions
└── shared/       Reusable components, pages and utilities
```

The dashboard, charts, graphs and tables areas provide example feature implementations. Authentication, API integration, routing and shared infrastructure are foundational parts of the starter. Review the corresponding feature modules before removing or replacing example functionality.

## API and authentication

The frontend uses the shared `/api/v1` API contract. Authentication is cookie-based; the browser client sends credentials and coordinates refresh handling. UI route guards improve navigation but are not a security boundary: the selected backend must enforce authentication and permissions on protected API endpoints.

## Related documentation

- [Template overview](../../README.md)
- [Vue frontend](../vue/README.md)
- [Express backend](../../back-end/express/README.md)
- [FastAPI backend](../../back-end/fastapi/README.md)
- [Deployment and integrated E2E](../../deployment/README.md)