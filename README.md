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

The manifest declares optional libraries for each selected implementation. Defaults preserve the existing template.

- React UI: keep Tailwind/Radix (default), or add Material UI, Chakra UI, Ant Design or Mantine. The CLI installs dependencies and configures the root provider for MUI, Chakra UI and Mantine without adding a global CSS reset or Mantine stylesheet.
- Vue UI: keep the existing styles (default), or add PrimeVue, Element Plus, Vuetify, Quasar or Naive UI. The CLI registers PrimeVue, Element Plus and Vuetify; Quasar also receives its Vite plugin setup. It does not import the libraries' global stylesheets by default. Naive UI is available through component imports.
- Express validation: Zod (default) or Joi.
- FastAPI validation: Pydantic, the native/default FastAPI validation system.

### Visual consistency

Selecting an optional UI library does not automatically replace or restyle the template's existing screens. The React and Vue applications continue to use the template's own components, CSS/Tailwind utilities and design tokens, so the generated project's appearance remains consistent with the default template.

The selected library is made available through its dependencies and applicable runtime provider/plugin setup. Developers can choose to use its components in new or existing screens, but should adapt those components to the template's design tokens (colours, typography, spacing, borders and responsive behaviour). Avoid adding a library-wide CSS reset or global stylesheet unless an intentional visual change is desired. The CLI deliberately avoids importing global reset styles for the optional libraries during generation.

The none option keeps the existing implementation without adding another UI library. Library selection alone must not change application routes, API integrations, state handling or other core behaviour.

shadcn/ui and shadcn-vue are deliberately treated as a separate source-generation integration, not ordinary dependencies. They require generated component source, aliases and styling configuration.

Examples:

```bash
cdis create my-app --frontend react --backend express --frontend-ui chakra
cdis create my-app --frontend react --backend express --frontend-ui mantine
cdis create my-app --frontend vue --backend fastapi --frontend-ui vuetify
cdis create my-app --frontend vue --backend fastapi --frontend-ui quasar
cdis create my-app --frontend vue --backend fastapi --frontend-ui naive-ui
```

Library IDs and dependency versions are declared in `cdis-template.json`; the CLI applies selected dependencies and provider/plugin configuration, then regenerates affected npm lockfiles. The existing defaults do not alter generated projects.

### Generated-project validation

The CLI feature branch's generated-library workflow generates all nine non-default frontend library configurations, installs their dependencies and builds the generated frontend. It also compiles and runs the generated Express unit suite with both Zod and Joi. This verifies dependency resolution, framework configuration, component import compatibility and backend type/test compatibility; it is not a substitute for manually checking visual styling in a browser.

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
