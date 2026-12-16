# ADR-016: Selectable Authentication Components

- **Status:** Proposed
- **Date:** 2026-12-16
- **Decision owners:** CDIS template and CLI maintainers

## Context

CDIS currently generates React or Vue frontends and Express or FastAPI backends. Authentication is present in the existing implementations rather than being an independently selectable template component.

The current reference implementation is more specific than "JWT authentication": it uses email/password credentials, JWT access tokens, rotating opaque refresh tokens, HttpOnly cookies, CSRF protection, and server-side session revocation. The React and Vue frontends contain authentication UI/state integrations; Express and FastAPI contain backend authentication endpoints and guards.

A user should be able to generate a project with no end-user authentication, or choose an authentication integration appropriate to the project. The choice must work across the selected frontend/backend pair.

## Decision

Treat authentication as a **cross-cutting, selectable component**, not as a frontend or backend framework choice.

The generated project should select one authentication strategy:

1. `none` — no end-user login, registration, session, or authentication guards.
2. `password-session` — local email/password authentication using secure server-managed sessions. CDIS's current cookie-based implementation is the reference starting point; preserve its JWT access-token and rotating opaque refresh-token design unless a later security review changes it.
3. `oidc` — federated sign-in through an external OpenID Connect identity provider. Use Authorization Code flow with PKCE where applicable; validate issuer, audience, signature, expiry, state and nonce.
4. `saml` — enterprise SAML 2.0 single sign-on, primarily for organizations whose identity provider requires it.
5. `passkey` — passwordless or additional-factor sign-in using WebAuthn/FIDO2 credentials.
6. `email-otp` — passwordless one-time-code or magic-link sign-in, with expiry, single-use enforcement, rate limiting and anti-enumeration behavior.

These are catalogue choices, not a claim that every option is implemented today. An option must not be exposed as selectable by the CLI until its frontend and backend adapters, configuration, tests and documentation exist for the supported combinations.

## Component boundaries

Authentication has four integration surfaces:

- **Frontend adapter:** login/sign-in UI, callback handling, session bootstrap, logout and route guards for React or Vue.
- **Backend adapter:** identity verification, callback/credential endpoints, session lifecycle, secure cookies and authentication middleware for Express or FastAPI.
- **Shared identity contract:** a stable current-user representation and consistent unauthenticated/forbidden error semantics so frontends do not depend on the backend framework or provider.
- **Authorization integration:** role/permission checks consume the authenticated principal but remain conceptually separate from the method used to authenticate that principal.

The no-auth option must omit authentication-specific routes, pages, guards, middleware, secrets, migrations/tables and environment variables. It must not leave a fake login screen or permissive authentication middleware behind. Authorization features that have no meaning without authenticated identities should also be excluded or explicitly configured.

## Protocol and terminology guardrails

- OAuth 2.0 is delegated **authorization**, not a user-login protocol by itself. Use OpenID Connect (OIDC) when the requirement is user authentication over OAuth.
- SAML and OIDC are alternative federation protocols; they are not password-storage methods.
- Passkeys/WebAuthn are an authenticator mechanism and can be used directly by an application or at an identity provider. They can coexist with OIDC.
- MFA is an additional assurance requirement that can be layered onto password, OIDC or other flows; it is not a mutually exclusive protocol.
- API keys and client credentials are for service-to-service/API access, not normal human sign-in. Treat them as a separate machine-identity/security component if CDIS adds that capability.

## Compatibility and manifest direction

The template manifest should eventually describe authentication options with stable IDs, status, frontend adapters, backend adapters, required configuration, generated paths and compatibility constraints. The CLI should read this metadata rather than hardcode framework-specific authentication paths.

Only options marked `available` and backed by tested adapters should be presented in the interactive selection. Planned options may be documented in the catalogue but must not be offered as working templates.

The initial compatibility target should be the existing four combinations:

- React + Express
- Vue + Express
- React + FastAPI
- Vue + FastAPI

The existing password/session implementation should remain the compatibility-preserving default for existing users until a deliberate breaking-change decision is made. The no-auth variant should be an explicit selectable option.

## Security requirements

Every implementation must document and test:

- secure password hashing and credential verification where passwords are used;
- CSRF defenses for cookie-authenticated state-changing requests;
- Secure, HttpOnly and appropriate SameSite cookie settings;
- session expiry, revocation and logout behavior;
- rate limiting and generic authentication errors;
- safe secret handling and environment validation;
- OIDC token and protocol validation, or SAML signature/audience/destination validation, as applicable;
- account recovery and authenticator lifecycle where supported;
- authorization checks independently of authentication;
- no secrets or bearer tokens in browser local storage by default.

CDIS should integrate with established identity providers/libraries rather than implement cryptographic protocol handling itself.

## Rollout plan

1. Define the framework-neutral identity contract and the manifest schema with the CLI maintainers.
2. Isolate the existing password/session flow behind React/Vue and Express/FastAPI adapters without changing its observable API behavior.
3. Implement and test the no-auth variant across all four frontend/backend combinations.
4. Mark only those two options (`password-session` and `none`) as available in the CLI after generation and integration tests pass.
5. Add OIDC as the next federated option; add SAML, passkeys and email OTP only when maintainers can support their operational requirements and tests.
6. Test generated projects from clean output directories, including build, login/session lifecycle where applicable, authorization behavior and Docker Compose startup.

## Consequences

- Authentication can be selected independently from frontend and backend technology, while adapters preserve compatibility.
- The CLI and template repository need an agreed manifest contract.
- Existing authentication code cannot simply be deleted or copied as one folder: frontend and backend integrations, database schema, environment, deployment and tests all participate.
- Supporting an option means maintaining all supported adapters and their security updates, not merely listing a protocol in JSON.
- The no-auth variant becomes a first-class, intentionally reduced project profile rather than a project with login routes disabled at runtime.

## References

- [OWASP Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)
- [OWASP Session Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)
- [OpenID Connect Core](https://openid.net/specs/openid-connect-core-1_0.html)
- [W3C Web Authentication (WebAuthn)](https://www.w3.org/TR/webauthn-3/)
