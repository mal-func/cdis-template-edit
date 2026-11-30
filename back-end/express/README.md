# Express backend

The default CDIS backend implementation: Node.js, Express 5, TypeScript and Prisma ORM. It is located at **back-end/express/** and is one of two selectable backends in the canonical template. It implements the CDIS API consumed by either the React or Vue frontend.

## Stack

- Node.js 22 or newer and Express 5
- TypeScript
- MySQL 8 and Prisma ORM
- JWT access and rotating refresh tokens in HttpOnly cookie-based sessions (the Secure cookie flag is enabled in staging and production)
- CSRF double-submit protection, RBAC and request validation with Zod
- Vitest for unit and MySQL integration tests
- Pino structured logging

## Local setup

Start MySQL from the repository root:

~~~bash
docker compose -f deployment/compose/compose.dev.yaml up -d --wait
~~~

Then install and configure the backend:

~~~bash
cd back-end/express
npm ci
cp .env.example .env
npx prisma generate
~~~

Review **.env** before starting the server. The example is configured for the local Compose database on localhost:3308. Replace the example JWT secret with a unique random secret outside local development.

Apply the committed migrations and seed roles, permissions and demo data:

~~~bash
npx prisma migrate deploy
npm run prisma:seed
npm run dev
~~~

The API listens on port 4000 by default. Health check: http://localhost:4000/health.

## Environment variables

The checked-in example documents the backend settings, including:

- NODE_ENV and PORT
- CORS_ORIGIN
- DATABASE_URL
- JWT_ACCESS_SECRET, JWT_ACCESS_EXPIRES_IN and REFRESH_TOKEN_EXPIRES_IN_DAYS
- BCRYPT_SALT_ROUNDS
- ACCOUNT_LOCKOUT_MAX_ATTEMPTS and ACCOUNT_LOCKOUT_DURATION_MINUTES
- TRUST_PROXY_HOPS
- ALLOW_SELF_REGISTRATION

The server validates required configuration at startup. Keep real secrets out of Git. The optional SEED_ADMIN_EMAIL, SEED_ADMIN_PASSWORD and SEED_ADMIN_NAME values are consumed by the seed process to create or promote an initial admin; they are not required by the running server.

## Database and tests

The local Compose database creates **cdis** and **cdis_test**. Prepare the integration-test database after the dev database is running:

~~~bash
npm run db:test:prepare
~~~

Available commands from **back-end/express**:

~~~bash
npm run dev
npm run build
npm run lint
npm test
npm run test:integration
npm run test:all
npm run test:coverage
~~~

The build command is a TypeScript no-emit check; it does not create a compiled server bundle. Production runs the TypeScript source through tsx. The test:integration suite requires the real MySQL test database; test:all runs unit and integration suites.

## Architecture

The request path is organized around routes, middleware, controllers, services, repositories and Prisma. Controllers translate HTTP requests and responses; business logic belongs in services and database access belongs in repositories.

Authentication, users and role management are foundational. Demo routes and Demo* Prisma models support the dashboard, charts, graphs and tables example features.

## Other implementations

- [FastAPI backend](../fastapi/README.md)
- [React frontend](../../front-end/react/README.md)
- [Vue frontend](../../front-end/vue/README.md)
- [Deployment and integrated testing](../../deployment/README.md)
