# CDIS Engineering Template

CDIS is the canonical, manifest-driven full-stack project template used by the [CDIS project manager](https://github.com/mal-func/package-manager). It contains selectable frontend and backend implementations; the CLI downloads only the selected implementations plus shared project components.

## Supported implementations

| Area | Option | Location | Default |
|---|---|---|---|
| Frontend | React + TypeScript + Vite | `front-end/react/` | Yes |
| Frontend | Vue 3 + TypeScript + Vite | `front-end/vue/` | No |
| Backend | Node.js + Express + TypeScript | `back-end/express/` | Yes |
| Backend | Python + FastAPI | `back-end/fastapi/` | No |

The current `cdis-template.json` compatibility map declares all four pairings: React + Express, React + FastAPI, Vue + Express, and Vue + FastAPI. The manifest is the source of truth for IDs, paths, defaults, compatibility and developer-tooling choices.

## Repository layout

```text
.
├── front-end/
│   ├── react/
│   └── vue/
├── back-end/
│   ├── express/
│   └── fastapi/
├── deployment/       Docker Compose, reverse proxy, deploy scripts and Playwright E2E
├── docs/             Architecture, development and engineering standards
├── scripts/          Repository maintenance utilities
└── cdis-template.json
```

There is no single root-level Node application. Install and run each selected frontend/backend from its own directory. The default local stack uses React + Express; the alternative implementations have their own READMEs.

## Local development

1. Install Docker Desktop or Docker Engine with Compose v2.
2. Start the development MySQL service from the repository root:

```bash
docker compose -f deployment/compose/compose.dev.yaml up -d --wait
```

3. Follow the setup instructions for the implementations you want to run:
   - [React frontend](front-end/react/README.md)
   - [Vue frontend](front-end/vue/README.md)
   - [Express backend](back-end/express/README.md)
   - [FastAPI backend](back-end/fastapi/README.md)
4. For the integrated Docker stack and production operations, see [Deployment](deployment/README.md).

The frontend dev server normally uses port `5173`; the backend uses port `4000`. Configure the frontend's `VITE_API_BASE_URL` and backend's `CORS_ORIGIN` to match the selected local setup.

## Generate a project with the CLI

```bash
npm create cdis@latest
npm create cdis@latest my-project
npm create cdis@latest -- my-project --frontend vue --backend fastapi
```

The CLI defaults to the `main` branch of this repository. It also supports pinned template tags with `--version` and development branches with `--branch`. See the [package manager README](https://github.com/mal-func/package-manager) for all commands and options.

## Developer tooling

The manifest declares linter options by implementation:
- React, Vue and Express: ESLint (default) or Biome.
- FastAPI: Ruff.
- Optional Prettier formatting for JavaScript/TypeScript projects.
- Optional Ruff formatting for FastAPI.

Biome's Vue single-file-component support is experimental. Selecting Biome or Prettier modifies the generated project's package configuration and removes the affected npm lockfile; run `npm install` in each affected JavaScript/TypeScript project after generation. Ruff formatting is enabled only when selected.

## CI, integration validation and deployment

The workflows are split by responsibility:
- `.github/workflows/ci.yml`: the primary React + Express quality gates and browser E2E run; it also lints, tests and builds Vue and FastAPI. Its `publish` job runs on pushes to `main` after the validation jobs succeed and publishes container images for React, Vue, Express and FastAPI.
- `.github/workflows/fastapi-backend.yml`: exercises the React + FastAPI integrated stack with the shared Playwright suite.
- `.github/workflows/four-stack-e2e.yml`: exercises Vue + Express and Vue + FastAPI with the shared Playwright suite.
- `.github/workflows/fastapi-validation.yml` and `.github/workflows/vue-frontend.yml`: focused implementation checks.
- `.github/workflows/deploy.yml`: optional production deployment, gated by the `DEPLOY_ENABLED=true` repository variable and a configured self-hosted runner.

These workflow definitions provide CI coverage for all four declared frontend/backend pairings. A passing CI run does not mean this repository has already been deployed to a production server; production deployment still requires server configuration, secrets, image access and the self-hosted runner.

## Important maintenance note

`scripts/export-to-repos.sh` is a legacy one-way export utility. It exports only the React frontend, Express backend and deployment directory to the historical sibling repositories; it does not export Vue or FastAPI and is not the source of truth for the modular template. Maintain the modular implementations in this repository.

## Documentation

- [React frontend guide](front-end/react/README.md)
- [Vue frontend guide](front-end/vue/README.md)
- [Express backend guide](back-end/express/README.md)
- [FastAPI backend guide](back-end/fastapi/README.md)
- [Deployment guide](deployment/README.md)
- [Architecture documentation](docs/architecture/)
- [Development documentation](docs/development/)
- [Engineering standards](docs/standards/README_Standards.md)

## Security

Do not commit `.env` files, credentials or production secrets. Use the supplied `.env.example` files for local configuration and a secret-management mechanism for deployed environments. Review [security standards](docs/standards/security.md) before changing authentication, authorization, cookies, proxy trust or deployment configuration.