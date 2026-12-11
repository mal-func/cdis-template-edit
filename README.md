# CDIS Engineering Template

The canonical, manifest-driven full-stack template used by the [CDIS CLI](https://github.com/mal-func/package-manager). It provides selectable frontend and backend implementations; it is not limited to the original React + Express stack.

## Supported implementations

| Area | Default | Alternative |
|---|---|---|
| Frontend | React 19 + TypeScript + Vite | Vue 3 + TypeScript + Vite |
| Backend | Express 5 + TypeScript + Prisma | FastAPI + Python 3.12 + SQLAlchemy + Alembic |

The root manifest, **cdis-template.json**, declares all four frontend/backend combinations:

| Frontend | Backend | Declared compatibility |
|---|---|---|
| React | Express | Supported |
| React | FastAPI | Supported |
| Vue | Express | Supported |
| Vue | FastAPI | Supported |

The manifest is the source of truth for technology IDs, defaults, component paths, compatibility and developer-tooling choices. React and Express are the defaults.


## Optional frontend and backend libraries

The manifest also declares optional libraries for each selected implementation. The CLI prompts only for choices supported by the selected frontend/backend; defaults preserve the existing template.

- React UI: keep the existing Tailwind/Radix setup (default), add Material UI, or add Ant Design.
- Vue UI: keep the existing styles (default), add PrimeVue, or add Element Plus. The CLI installs the packages and registers the Vue plugin/theme where required.
- Express validation: keep the existing Zod implementation (default), or switch to Joi. The Joi selection replaces the request DTO schemas and validation middleware, moves Zod to development dependencies for the existing validation tests, and preserves the same validation contract.
- FastAPI validation: Pydantic remains the native/default validation system used by FastAPI; no alternative validator is offered in this first integration.

Examples:

```bash
cdis create my-app --frontend react --backend express --frontend-ui mui --backend-validation joi
cdis create my-app --frontend vue --backend fastapi --frontend-ui primevue
```

Library IDs and dependency versions are declared in `cdis-template.json`; the CLI applies the selected dependencies and regenerates affected npm lockfiles. A library choice is not silently enabled in projects generated from older template tags.

## Repository layout

~~~text
.
├── front-end/
│   ├── react/
│   └── vue/
├── back-end/
│   ├── express/
│   └── fastapi/
├── deployment/
│   ├── compose/
│   ├── reverse-proxy/
│   ├── scripts/
│   └── e2e/
├── docs/
├── scripts/
├── .github/workflows/
└── cdis-template.json
~~~

The frontend and backend implementations are kept in separate directories. The deployment directory contains Compose definitions, the Apache reverse proxy, operational scripts and shared Playwright tests.

## Start here

- [React frontend](front-end/react/README.md)
- [Vue frontend](front-end/vue/README.md)
- [Express backend](back-end/express/README.md)
- [FastAPI backend](back-end/fastapi/README.md)
- [Deployment and integrated testing](deployment/README.md)
- [Contributor start guide](docs/START-HERE.md)

For local development, **deployment/compose/compose.dev.yaml** starts MySQL on 127.0.0.1:3308 and creates the development and integration-test databases.

## Developer tooling

Tool choices are declared in **cdis-template.json**:

- React, Vue and Express declare ESLint and Biome alternatives. ESLint is the default.
- FastAPI declares Ruff as its linter.
- Prettier formatting and Ruff formatting are optional additions selected by the CLI; they are not linting alternatives.
- Biome's Vue single-file-component support is experimental.

The CLI writes a generated-project README describing the selected stack and its commands.

## CI, integration coverage and image publishing

The repository workflows validate the implementations at different levels:

- **.github/workflows/ci.yml** runs the primary React + Express checks and browser E2E suite, validates Vue and FastAPI, and publishes implementation images after the required CI jobs pass.
- **.github/workflows/fastapi-backend.yml** exercises the React + FastAPI integration and shared browser suite.
- **.github/workflows/four-stack-e2e.yml** runs the shared browser suite for Vue + Express and Vue + FastAPI.
- **.github/workflows/fastapi-validation.yml** separately runs FastAPI lint, migration, test and seed checks.
- **.github/workflows/vue-frontend.yml** separately runs Vue lint, tests, build and dependency audit.
- **.github/workflows/cdis-generated.yml** is copied into generated projects through the manifest's files.include entry. It checks the selected frontend and backend directories.

The main CI publish job builds and pushes GHCR images for React, Vue, Express and FastAPI, tagged with the commit SHA and the moving main tag. Production Compose overlays select the Vue and FastAPI images when those implementations are chosen. A workflow being present does not mean a production server or self-hosted deployment runner is configured; see the deployment guide for those prerequisites.

## Production and standalone exports

This is the canonical modular template. **scripts/export-to-repos.sh** is a separate one-way compatibility export for the older standalone React frontend, Express backend and deployment repositories. It does not export Vue or FastAPI and is not used by the CDIS CLI to generate projects.

## Using the template with the CLI

The CLI defaults to **mal-func/cdis-template-edit** on the **main** branch. It reads this repository's manifest and downloads only the selected frontend, selected backend, shared components and explicitly included files. See the [CLI README](https://github.com/mal-func/package-manager#readme) for generation commands, branch/tag selection and configuration.

## Documentation scope

The implementation READMEs describe their respective stacks. Some deeper documents under **docs/development/** and **docs/standards/** were originally written around the React + Express implementation; check their paths and stack assumptions before applying them to Vue or FastAPI.
