# Authentication provider implementation contract

This document defines the acceptance contract for authentication profiles in the CDIS template. A manifest entry is not an implementation: a strategy may be marked `available` only when its adapter files, runtime behavior, configuration, database changes, deployment guidance, and generated-project tests satisfy this contract.

## 1. Identity domains

CDIS separates two kinds of credentials:

- **Human authentication** establishes an interactive user principal and a browser session.
- **Machine authentication** establishes a workload/client principal for API-to-API requests.

Machine credentials must not be presented as a way to sign a person into the web application. Human roles and permissions must not be silently reused as machine scopes.

## 2. Common backend contract

Every human authentication adapter must provide the same application-facing operations, even if its wire protocol differs:

| Operation | Required behavior |
| --- | --- |
| Sign-in | Establish or continue a human principal and issue the configured browser session. |
| Current identity | Return a normalized user representation or an unauthenticated response. |
| Sign-out | Revoke the server-side session where applicable and clear browser cookies. |
| Session renewal | Renew credentials without exposing long-lived secrets to browser JavaScript. |
| Identity mapping | Resolve an external identity using a stable issuer/provider + subject pair, not email address alone. |
| Authorization | Feed the existing role/permission checks with a normalized principal; never trust role claims without an explicit, verified mapping policy. |

The frontend adapters for React and Vue must expose equivalent user-visible states: loading, authenticated, unauthenticated, sign-in initiation, sign-out, and recoverable errors. They must not store access tokens, refresh tokens, passwords, OTPs, or private keys in local storage or session storage.

Backend adapters for Express and FastAPI must implement equivalent behavior and error semantics. A provider must not be available for one framework combination merely because the other framework works.

## 3. Human authentication profiles

### 3.1 Password/session

The existing CDIS password-session implementation is the baseline. Preserve password hashing, generic authentication errors, throttling/lockout, HttpOnly cookies, refresh-token rotation and reuse detection, CSRF checks for cookie-authenticated mutations, account-state checks, and server-side authorization.

### 3.2 No authentication

This is a public application profile, not an anonymous authenticated user.

A generated no-auth project must:
- omit sign-in, registration, account, session restoration, auth state, auth route guards, and auth-only frontend components;
- omit authentication routes, middleware/dependencies, secrets, refresh/session tables, auth migrations, and auth-only seed data;
- remove or replace every endpoint that assumes an authenticated principal;
- remove user-management and role-management capabilities unless a separate, explicit public authorization model is implemented;
- document that application endpoints are public and that network/deployment controls are not a substitute for user authorization.

A project that merely hides the login page or bypasses an auth middleware is not a valid no-auth implementation.

### 3.3 OpenID Connect

Use Authorization Code flow with PKCE. The backend must bind and validate state and nonce, enforce an exact redirect URI allowlist, validate issuer and audience (including authorized party where applicable), verify signatures using trusted issuer metadata/JWKS and an algorithm allowlist, and enforce token time claims. Discovery metadata and signing keys must be fetched from configured trusted issuers, not arbitrary user-supplied URLs. The identity key is issuer + subject. Email is profile data, not a stable identity key.

The browser must not receive the client secret or provider refresh token. Callback failures must not disclose tokens or provider response contents.

### 3.4 SAML 2.0

Use a configured service-provider / identity-provider trust relationship. Validate XML signatures, trusted issuer, audience, recipient, destination, subject confirmation, validity conditions, and request correlation where applicable. Enforce assertion replay protection. Use a hardened XML parser with external entity resolution disabled. Reject weak or unsupported signature algorithms. Map identity using the configured IdP issuer and persistent NameID or an explicitly configured immutable attribute; do not use an unverified email as the account key.

### 3.5 Passkeys (WebAuthn)

Registration and authentication must use server-generated, short-lived, single-use challenges bound to the ceremony and user/session. Verify origin, RP ID hash, ceremony type, challenge, signature, credential ownership, and user-verification policy. Store credential public keys and metadata, never authenticator private keys. Handle signature counters according to WebAuthn authenticator behavior without treating unsupported counters as proof of compromise. Provide an explicit, secure recovery/enrollment policy.

### 3.6 Email OTP / magic link

Generate cryptographically random, high-entropy challenges. Store only a keyed hash or secure hash of the challenge, enforce short expiry and atomic single use, bind it to the intended account and purpose, and rate-limit issuance and verification. Responses must not reveal whether an email address is registered. Do not log raw codes or links. Email delivery configuration and failure behavior must be documented.

## 4. Machine authentication profiles

### 4.1 API keys

Generate high-entropy keys once and display the secret only at creation. Store only a cryptographic hash, use a non-secret lookup prefix, and support scopes, expiry, revocation, rotation, last-used metadata, and per-key rate limiting. Compare secrets safely and redact them from logs. API keys must be sent in an authorization header, never in query strings.

### 4.2 OAuth 2.0 client credentials

Register confidential clients with securely stored client secrets or an explicitly supported stronger client-authentication method. Authenticate clients, issue short-lived access tokens for an explicit audience, and enforce scopes at resource endpoints. Validate issuer, audience, signature, expiry, and permitted algorithms. Do not issue refresh tokens for the client-credentials grant. Do not allow public browser clients to use this grant with an embedded secret.

### 4.3 Mutual TLS

Require TLS termination that preserves verified client-certificate identity. Validate the certificate chain against configured trust anchors and enforce validity, key usage, extended key usage, and revocation policy. Map a verified certificate identity (for example, a configured SAN) to a machine principal. Never trust a client-certificate header supplied by an untrusted proxy; forwarded certificate identity is acceptable only from explicitly trusted, authenticated proxy hops.

## 5. Adapter and manifest requirements

A human provider marked `available` must declare frontend adapters for every frontend it claims to support, backend adapters for every backend it claims to support, and an explicit compatibility map. A machine provider marked `available` must declare backend adapters for every backend it claims to support. Adapter paths must be safe, relative paths inside the corresponding technology root.

Each provider must declare:
- required environment variables with safe example values (never real secrets);
- database models and migration/seed behavior, if any;
- routes and callback URLs;
- required deployment/proxy/TLS settings;
- identity-to-role mapping behavior;
- logout, expiry, revocation, and recovery behavior;
- security assumptions and known limitations.

The generator must include only the selected provider adapters. Provider-specific exclusions and replacements must be deterministic, path-safe, and tested against the downloaded file list.

## 6. Required verification before status = available

For each supported frontend/backend combination, CI must generate a fresh project from the feature branch and then:

1. install dependencies and validate lockfiles;
2. run frontend type checks, lint, and unit tests;
3. run backend type checks/lint and unit tests;
4. run database migration and seed tests against a clean database;
5. run integration tests for successful, failed, expired, replayed, revoked, and malformed credential flows;
6. verify secrets are absent from generated source, browser storage, logs, and committed example files;
7. run the generated application and exercise sign-in/session behavior end to end;
8. verify that an incompatible or planned provider is rejected by the CLI.

A machine provider additionally needs tests proving that human sessions cannot be used as machine credentials and that machine credentials cannot create browser sessions.

## 7. Status policy

- `available`: implementation and the complete verification matrix above pass.
- `planned`: design or partial implementation exists, but one or more acceptance requirements are missing.
- `deprecated`: retained only for migration/compatibility and must not be offered for new projects.

Never promote a provider based only on a manifest entry, dependency installation, mocked unit test, or successful compilation.
