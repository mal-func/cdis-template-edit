# Express backend

This directory contains the default CDIS backend implementation: Node.js 22+, Express 5, TypeScript and Prisma ORM. It is selected with the `express` backend ID in the canonical template manifest. The alternative is [FastAPI](../fastapi/README.md). Both backends are intended to implement the same versioned API contract for the React and Vue frontends.

## Stack

- Node.js 22+ and Express 5
- TypeScript
- MySQL 8 with Prisma ORM and `@prisma/adapter-mariadb`
- JWT access/refresh cookies, CSRF protection and role-based permissions
- Zod request validation
- Pino logging
- Vitest and Supertest

## Local setup

From the repository root, start the MySQL development service:

```bash
docker compose -f deployment/compose/compose.dev.yaml up -d --wait
```

Then, from this directory:

```bash
npm ci
cp .env.example .env
npx prisma generate
npx prisma migrate deploy
npm run prisma:seed
npm run dev
```

The API listens on port `4000` by default. The `.env.example` file documents the required settings, including `DATABASE_URL`, `CORS_ORIGIN`, `JWT_ACCESS_SECRET`, cookie/token lifetimes, account lockout settings and proxy trust. Replace the example JWT secret with a unique random secret for any environment beyond disposable local development.

`npm run prisma:seed` seeds roles, permissions and demonstration data. Optional initial-admin seed variables are documented in `.env.example` and the seed implementation; never commit their real values.

## Database changes

- `npx prisma migrate deploy` applies committed migrations.
- `npm run prisma:migrate` runs `prisma migrate dev` for creating a migration during development.
- `npm run prisma:seed` runs the configured seed.
- `npm run db:test:prepare` prepares the separate `cdis_test` database used by integration tests.

## Development and checks

```bash
npm run dev
npm run lint
npm run build
npm test
npm run test:integration
npm run test:all
npm run test:coverage
```

`npm run build` is a TypeScript type-check (`tsc --noEmit`); the service runs TypeScript source through `tsx`. Unit tests use mocks. Integration tests require the MySQL test database to be prepared first.

## Structure

```text
src/
├── config/                 Environment loading and validation
├── controllers/            HTTP request/response handling
├── data-transfer-object/   Zod request schemas
├── errors/                 Typed application errors
├── lib/                    Cookies, logging and Prisma client
├── middlewares/             Authentication, authorization, CSRF and validation
├── repositories/           Database access
├── routes/                 Express routers
├── services/               Business logic
└── app.ts / server.ts      App assembly and process entry point
prisma/
├── migrations/
├── schema.prisma
└── seed.ts
```

The `demo` routes and `Demo*` Prisma models back the example dashboard, chart, map and table features. Authentication, users, permissions and the application layering are foundational.

## API and security

The API is mounted under `/api/v1`. The backend is the security boundary: it validates requests and enforces authentication and permissions. Access/refresh cookies, refresh-token rotation, CSRF checks, account lockout and proxy trust are security-sensitive; consult [security standards](../../docs/standards/security.md) before changing them.

## Related documentation

- [Template overview](../../README.md)
- [FastAPI backend](../fastapi/README.md)
- [React frontend](../../front-end/react/README.md)
- [Vue frontend](../../front-end/vue/README.md)
- [Deployment](../../deployment/README.md)