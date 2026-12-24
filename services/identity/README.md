# AXIS Identity & Authorization Foundation v1.2

Reference components for OIDC verified-principal adaptation, active tenant membership, deny-by-default RBAC/ABAC, signed PostgreSQL transaction context, RLS and append-only tenant audit.

## Request gateway
`src/request_gateway.py` adapts a WSGI request into an authenticated AXIS principal for infrastructure routes. It requires a Bearer token, an explicitly selected tenant header checked against authoritative active membership, server-resolved permissions and an `internal` data-class grant. It delegates cryptographic JWT validation to an injected verifier; it does not decode JWTs or fetch JWKS itself. Graph snapshot publication requires MFA and recent authentication. Tenant claims inside the token never select or override the requested tenant.

## Signed PostgreSQL context
`src/signed_context.py` creates the HMAC-SHA256 signature expected by migration 003 and applies all five settings using parameterised, transaction-local `set_config(..., true)` calls. Key bytes must come from a KMS/secret-manager-backed provider; this repository contains no production key. Tenant and actor identifiers must be UUIDs, matching the migration casts.

`src/transaction_context.py` wraps an injected PostgreSQL transaction factory. For every transaction it resolves the actor from trusted server-side request context, signs tenant + actor + context ID, installs the five transaction-local PostgreSQL settings, and only then yields the connection to the persistence adapter. The wrapped factory must begin the transaction before yielding; it must not accept tenant/actor values from request payloads.

## Existing identity controls
- `src/oidc_context.py`: injected cryptographic verifier, issuer/audience/time checks, active account and membership mapping.
- `src/authorization.py`: deny-by-default RBAC/ABAC, classification, environment, MFA and freshness.
- `src/sessions.py`: opaque session tokens and global credential-version invalidation policy.
- Migrations 001–003: account/tenant registry, RLS/audit, signed tenant context.

## Production gates
No real OIDC provider, JWKS verifier, KMS, PostgreSQL signing key, durable membership adapter, TLS, cookie session store or production deployment is bundled. CI tests use deterministic fake verifiers and keys only. Production requires provider/JWKS integration, KMS key rotation/revocation, restricted DB role grants, live signed-context/RLS tests for each product table, rate limits, secure transport, operational audit export and independent security review.

## KMS key-provider contract

`src/kms_key_provider.py` defines a fail-closed adapter for deployment-provided
KMS/secret-manager lookups. It resolves the active key ID on every signing
operation (no local secret cache), requires ACTIVE status and at least 256 bits
of key material, and rejects revoked/decrypt-only keys for new signatures.
The adapter is injected into `SignedTenantContext` as its active key provider.

This is an integration contract, not a bundled AWS/Azure/GCP KMS client. The
deployment must implement authenticated workload-identity access, key creation,
rotation, revocation, audit logging, secret delivery and database verification
key synchronisation. CI uses deterministic fake key lookups only.
