# Start here

This guide is the entry point for working with the current modular CDIS template. The repository contains two selectable frontends (React and Vue) and two selectable backends (Express and FastAPI). The supported pairings are declared in the root `cdis-template.json` manifest.

## 1. Choose a stack

| Frontend | Backend |
|---|---|
| React | Express (default) |
| React | FastAPI |
| Vue | Express |
| Vue | FastAPI |

Use the implementation READMEs for their specific setup and commands:
- [React](../front-end/react/README.md)
- [Vue](../front-end/vue/README.md)
- [Express](../back-end/express/README.md)
- [FastAPI](../back-end/fastapi/README.md)

## 2. Prerequisites

- Git
- Node.js 22+ and npm for either frontend and the Express backend
- Python 3.12+ for the FastAPI backend
- Docker Engine/Desktop with Compose v2 for MySQL and the integrated stack

## 3. Start the development database

From the repository root:

```bash
docker compose -f deployment/compose/compose.dev.yaml up -d --wait
```

This starts the MySQL development service on `localhost:3308`. The selected application `.env.example` files contain the local connection settings; replace secrets for non-disposable environments.

## 4. Start the selected backend

### Express

From `back-end/express/`:

```bash
npm ci
cp .env.example .env
npx prisma generate
npx prisma migrate deploy
npm run prisma:seed
npm run dev
```

### FastAPI

From `back-end/fastapi/`:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
alembic upgrade head
python -m app.seed
uvicorn app.main:app --reload --port 4000
```

On Windows PowerShell, activate the FastAPI virtual environment with `.venv\Scripts\Activate.ps1`.

## 5. Start the selected frontend

From `front-end/react/` or `front-end/vue/`, as appropriate:

```bash
npm ci
cp .env.example .env
npm run dev
```

The frontend dev server defaults to `http://localhost:5173`; both frontends use the API base URL configured by `VITE_API_BASE_URL`. Ensure the backend `CORS_ORIGIN` matches the frontend origin.

## 6. Run checks

React or Vue:

```bash
npm run lint
npm test
npm run build
```

Express:

```bash
npm run lint
npm run build
npm run test:all
```

FastAPI:

```bash
ruff check .
pytest
```

Run the integrated Docker and Playwright suite using [the deployment guide](../deployment/README.md).

## 7. Generate a new project

Use the [CDIS project manager](https://github.com/mal-func/package-manager):

```bash
npm create cdis@latest
npm create cdis@latest my-project
npm create cdis@latest -- my-project --frontend vue --backend fastapi
```

## 8. Before opening a pull request

Run the checks for every implementation you changed. The GitHub Actions workflows also validate the additional frontend/backend implementations and integrated combinations. Check the latest workflow results rather than assuming a workflow definition means a check has passed.

## Further reading

- [Architecture](architecture/)
- [Development guides](development/)
- [Engineering standards](standards/README_Standards.md)
- [Deployment](../deployment/README.md)