# AXIS Production Identity, OIDC, Zero-Trust & Access Governance v1.0

**Document ID:** AXIS-IDZAG-001  
**Version:** 1.0  
**Date:** 23 December 2026  
**Status:** Identity policy extensions and tests implemented; live IdP and production session store not connected.

## 1. Existing identity baseline

This work extends, rather than duplicates, the existing identity foundation:
- OIDC bearer-token verifier adapter: `services/identity/src/oidc_context.py`.
- Deny-by-default RBAC/ABAC: `services/identity/src/authorization.py`.
- PostgreSQL RLS and signed tenant context: migrations 002 and 003.
- Append-only tenant audit sink: `services/identity/src/audit.py`.
- Account-wide password reset and global session invalidation policy: migration 001.

The cryptographic JWT verifier, JWKS retrieval/rotation, IdP, authoritative account/membership adapters and production database are host integrations, not bundled implementations.

## 2. Session lifecycle implementation

`services/identity/src/sessions.py` adds:
- Cryptographically random opaque session tokens.
- SHA-256 token digest only is sent to persistence; raw token is returned once.
- Expiry bounded to 90 days maximum; shorter product policy should be preferred.
- Session lookup and account credential-version check on every authentication.
- Single-session revocation scoped by session and account.
- Account-wide revocation callback for password reset across every tenant.

The host must persist records transactionally, enforce unique token hashes, set secure HttpOnly SameSite cookies, protect CSRF where cookie-based, rate-limit session creation and revocation, and update last-seen timestamps without race conditions. Do not put bearer tokens in logs, URLs, analytics or audit payloads.

## 3. Global password recovery

A successful global credential reset increments the account credential version and invalidates all account sessions, regardless of tenant. The session validator independently checks that the stored session credential version equals the current account version. Reset challenge verification, password hashing (Argon2id recommended), and atomic SQL transaction remain the identity host's responsibility.

## 4. OIDC and MFA controls

The existing OIDC adapter requires an injected cryptographic verifier. Production verifier must validate signature using trusted issuer JWKS, permitted algorithms, issuer, audience, token type, expiry, not-before, issued-at, authorized party where applicable, and key rotation. Never accept unverified decoded JWT claims.

MFA state must come from trusted signed IdP claims or a server-side authentication transaction, not request-body fields. Sensitive operations require MFA and recent authentication (step-up). Configure per-action freshness windows; admin, payment, key management and permission changes should use stricter policy than read-only access.

## 5. Zero-trust request path

1. Validate bearer token/session through trusted identity provider or session store.
2. Resolve local account and active tenant membership from authoritative storage.
3. Construct ExecutionContext server-side; ignore tenant/actor claims supplied in request body.
4. Evaluate RBAC/ABAC, data classification, environment, MFA and auth freshness.
5. Set signed transaction-local tenant context for PostgreSQL RLS.
6. Call SecureSkillRuntime and secure gateway; persist durable audit before acknowledging privileged actions.
7. Re-check authorization for long-running jobs at dispatch and execution time.

## 6. Service-to-service identity

Production service identities should use workload identity or short-lived mutual TLS credentials. Bind each service to explicit audience, service principal, scopes and environment. Prohibit static shared secrets and broad wildcard scopes. Rotate credentials and support revocation. Worker identity must be distinct from human actor identity; retain both in audit context.

## 7. Rate limiting and abuse controls

Apply layered limits at edge/API, account, tenant and sensitive-action levels. Use distributed atomic counters with bounded TTL; return consistent 429 responses and Retry-After. Add credential-stuffing detection, login/reset enumeration resistance, session anomaly detection and privileged-action alerts. Do not use tenant IDs as metric labels.

## 8. Release gates

- Connect a real OIDC provider in a non-production environment.
- Run negative JWT tests against real JWKS, key rotation, audience and issuer changes.
- Integrate a durable PostgreSQL session repository and test concurrent revocation.
- Verify global password reset invalidates sessions across all tenants in live PostgreSQL.
- Test MFA step-up for sensitive actions and recovery-factor abuse.
- Configure workload identity/mTLS for dispatcher, relay, workers and APIs.
- Run cross-tenant adversarial tests, rate-limit/load tests and independent security review.
- Approve data retention, privacy notices and operational incident procedures.

## 9. Evidence discipline

Unit tests use in-memory callbacks and do not prove a production IdP, JWKS verifier, secure cookie, durable session store, mTLS, rate limiter, tenant isolation or security certification. No production identity integration is claimed.
