# Selectable authentication components

## Purpose

CDIS authentication is a cross-cutting project component. It spans the frontend, backend, database, environment configuration, deployment and tests. It must be selected independently of React/Vue and Express/FastAPI, while each advertised combination must have a tested adapter.

The machine-readable catalogue lives in `cdis-template.json` under `authentication`.

## Current implementation status

The manifest intentionally distinguishes `available` from `planned`. The CLI must only let users select options whose status is `available`; planned entries are a roadmap/catalogue, not working generated features.

| Manifest ID | Type | Status | Notes |
|---|---|---|---|
| `none` | No end-user authentication | Planned | Generator pruning is not implemented yet. |
| `password-session` | Local email/password | Available | Existing React/Vue and Express/FastAPI implementations. |
| `oidc` | Federated login | Planned | OIDC, not OAuth 2.0 alone, is the login identity layer. |
| `saml` | Enterprise federation | Planned | For enterprise identity providers requiring SAML. |
| `passkey` | Passwordless / WebAuthn | Planned | Requires credential registration, challenge verification and recovery. |
| `email-otp` | Passwordless email | Planned | OTP or magic-link challenge flow. |

Machine identity is listed separately: API keys, OAuth 2.0 client credentials and mutual TLS are useful for service-to-service access, but are not human login methods.

## Existing implementation to preserve

The currently available `password-session` strategy is more specific than generic JWT authentication:

- Email/password account registration and login.
- Password hashing and login throttling/lockout controls.
- JWT access token held in an HttpOnly cookie.
- Opaque refresh token stored as a hash in the database and rotated on refresh.
- Refresh-token reuse detection and server-side revocation.
- CSRF protection for cookie-authenticated state-changing requests.
- A current-user endpoint and frontend session restoration.
- Authorization data loaded independently of the access token.

Keep this behavior as the default while extracting it. Do not change cookie names, endpoint semantics, user payloads or refresh behavior as an incidental part of componentization.

## Adapter contract

Every strategy should implement the same conceptual identity contract, regardless of framework:

- `getCurrentPrincipal(request)`: return a normalized authenticated principal or an unauthenticated result.
- `beginAuthentication(request)`: begin the strategy's sign-in flow where applicable.
- `completeAuthentication(request)`: validate the callback/credential and establish the application session.
- `logout(request, response)`: terminate the application session and revoke server-side credentials where supported.
- `getPublicOptions()`: expose only non-secret UI configuration, such as whether self-registration is enabled or which provider button to show.

The normalized principal should carry a stable user ID and the roles/permissions needed by authorization. Strategy-specific tokens, raw provider claims and secrets must not leak into the frontend contract.

Frontend adapters should expose the same application-facing operations (restore session, sign in, sign out, current user, loading state) and plug into the existing route-guard and authorization components. Provider-specific callback screens belong inside the adapter.

## Generation rules

When the CLI consumes the manifest:

1. Resolve the chosen frontend and backend.
2. Resolve the chosen authentication option and verify that its status is `available`.
3. Verify that the selected frontend/backend pair is listed in that option's compatibility matrix.
4. Include the selected adapters and their required supporting files.
5. Include only that strategy's database migrations, environment variables, dependencies, deployment configuration and tests.
6. Remove unselected strategy files and references so that the generated project does not retain dead routes, imports, secrets or UI.
7. Generate an environment example containing placeholders only; never generate real secrets.
8. Run generated-project validation for the exact stack + auth combination.

Do not infer adapter availability from an empty or non-empty directory. The manifest is the source of truth, and CI should validate that each `available` entry points to real adapters.

### No-auth generation requirements

The `none` strategy is not simply `ALLOW_SELF_REGISTRATION=false`. A true no-auth project must omit:

- Login, registration, password-reset and provider callback pages.
- Authentication API routes and frontend auth services/state.
- Authentication middleware and auth-only route guards.
- Auth-only database tables/migrations and seed users.
- JWT, refresh-token, OAuth, SAML or email challenge secrets.
- Authentication-only environment variables and deployment settings.

The generator must also inspect authorization-dependent functionality. Role/permission checks that require a user principal must either be excluded or explicitly replaced with a separately designed public-access policy. Do not silently make protected routes public.

## Strategy guidance

### password-session

Use for applications that need local accounts and control their own credentials. Continue using established password hashing and session controls. Prefer Argon2id for new password-hashing implementations where the stack supports it; do not store plaintext passwords or browser-accessible bearer tokens.

### oidc

Use for social sign-in and most new federated login integrations. Implement OpenID Connect Authorization Code flow with PKCE, validate issuer, audience, signature, expiry, state and nonce, and establish a CDIS application session after successful callback. OAuth 2.0 alone is an authorization framework and should not be labelled a user-authentication protocol.

### saml

Use when an enterprise customer or identity provider requires SAML 2.0. Validate signatures, issuer, audience, recipient/destination, time conditions and replay protections using a maintained library. Avoid custom XML signature handling.

### passkey

Use WebAuthn/FIDO2 for phishing-resistant passwordless sign-in or step-up authentication. Validate challenge, origin and relying-party ID, and design credential recovery and revocation before making it available.

### email-otp

Use short-lived, single-use challenges for passwordless email sign-in. Store challenge hashes, rate-limit issue and verify endpoints, use generic responses to prevent account enumeration, and ensure replay is impossible.

### machine identity

API keys, OAuth client credentials and mutual TLS should be separate machine-identity components with scopes, rotation, expiry, revocation and audit requirements. Do not present these as human login choices in the initial `cdis init` prompt.

## Implementation sequence

1. Keep the existing password/session option as the only available strategy and verify all four frontend/backend combinations.
2. Extract common identity types and adapter boundaries without changing runtime behavior.
3. Implement the `none` generator profile and prove that generated projects contain no authentication artifacts.
4. Implement OIDC as the first federated strategy.
5. Add passkeys and email OTP according to demand and maintainer capacity.
6. Add SAML for enterprise requirements.
7. Add machine identity as a separate selection dimension when CDIS supports API/service components.

Each strategy can become `available` only after adapter code, configuration, database/deployment integration, documentation, security tests and clean generated-project tests are merged.

## References

- [OWASP Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)
- [OWASP Session Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)
- [OpenID Connect Core 1.0](https://openid.net/specs/openid-connect-core-1_0.html)
- [OAuth 2.0 Security Best Current Practice (RFC 9700)](https://www.rfc-editor.org/rfc/rfc9700)
- [Web Authentication: An API for accessing Public Key Credentials](https://www.w3.org/TR/webauthn-3/)
- [OASIS SAML 2.0 specifications](https://www.oasis-open.org/standard/saml/)


## Provider implementation contract

The detailed cross-framework acceptance criteria for human and machine authentication profiles are maintained in [authentication-provider-contract.md](./authentication-provider-contract.md). A provider must satisfy its security requirements and the generated-project verification matrix there before its manifest status can change to `available`.
