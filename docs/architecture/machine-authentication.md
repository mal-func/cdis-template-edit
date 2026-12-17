# Machine authentication

CDIS keeps workload credentials separate from browser/user authentication. A machine principal is authenticated with an API key in the HTTP Authorization header; browser session cookies and human JWTs are never accepted by machine-scope dependencies.

## API keys

Both backend implementations provide the same API-key lifecycle:

- Create a key through `POST /api/v1/machine-keys` as a signed-in administrator with `roles:manage` permission and a valid CSRF token.
- The generated key has a `cdis_live_` prefix and 256 bits of random secret material.
- The raw key is returned only in the create response. Persist it in a secrets manager immediately; it cannot be retrieved later.
- The database stores a SHA-256 digest and a short lookup prefix, never the raw secret.
- List metadata through `GET /api/v1/machine-keys`; the response omits the digest and secret.
- Revoke through `DELETE /api/v1/machine-keys/{id}`. Rotation is performed by creating a replacement key, deploying it to the client, then revoking the old key.
- Keys support explicit scopes, optional expiry, revocation and last-used timestamps.

Machine clients send `Authorization: Bearer cdis_live_...`. Do not send API keys in query parameters, URLs, cookies, browser storage or logs.

## Scope enforcement

Use the backend-specific guard on each machine-facing route and apply the per-key burst limiter:

- Express: `requireMachineScope("reports:read")`
- Express: add `machineApiKeyRateLimiter` immediately after `requireMachineScope(...)` so the authenticated machine principal is available as the rate-limit key.
- FastAPI: decorate the route with `@limiter.limit("60/minute", key_func=machine_rate_key)` and require `Depends(require_machine_scope("reports:read"))`.

The guard requires every declared scope. A valid key without the required scope receives `403`; absent, malformed, unknown, expired or revoked keys receive `401`. The guard populates a machine principal, not a user principal. It does not attach human roles or permissions to a machine identity.

The current management endpoints use the existing human administrator permission `roles:manage`; API keys do not manage themselves.

## Operational requirements and current limitations

- Store newly created secrets in a deployment secret manager and distribute them only to the intended workload.
- Use TLS for every request carrying a key.
- Use narrow scopes and short expirations; revoke keys immediately after suspected disclosure.
- Do not log Authorization headers or raw key material.
- The current implementation has per-key expiry/revocation, last-used tracking and a per-key burst-rate-limit helper. Automated secret-manager integration and the full generated-project acceptance matrix remain outstanding.

## Availability

The manifest entry remains `planned`. These backend primitives and management routes are an implementation increment, not evidence that API keys are ready for selection across every generated project. The option must remain unavailable until the complete generated-project verification contract passes for both Express and FastAPI.


## Default generated-project behavior

Machine authentication is opt-in and separate from the human authentication choice. A normal `cdis create` run does not mount the API-key management routes or include the API-key middleware, services, tests, or migration. It also removes the unused `MachineApiKey` ORM model from the generated Prisma schema and FastAPI SQLAlchemy metadata, preventing a later migration-generation command from recreating a machine-key table that the project did not select. The template applies a default machine-identity generation profile that removes those optional pieces and rewrites the Express/FastAPI route registries accordingly. The API-key implementation remains in the template source for continued development, but it is not silently enabled in a newly generated application.
