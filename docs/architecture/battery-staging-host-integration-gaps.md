# AXIS Battery staging — verified host integration gaps

**Purpose:** Record the implementation facts that must be resolved before a staging host factory can be safely wired.  
**Decision:** Do not deploy a public staging service or alter the existing LIVE service until these gaps are closed.

## Components verified in the repository

The current source tree contains:
- Battery API and WSGI facade: services/battery_api/src/battery_api.py and wsgi.py.
- OIDC-to-Battery principal adapter: services/battery_api/src/oidc_auth.py.
- API composition root requiring an injected authenticator and persistence adapters: services/battery_api/src/host_composition.py.
- Strict Gunicorn WSGI bootstrap requiring AXIS_BATTERY_HOST_FACTORY: services/battery_api/src/runtime.py and runtime_entrypoint.py.
- PostgreSQL pool, repository, audit and evidence-authorisation adapters.
- OIDC claim/account/membership validation in services/identity/src/oidc_context.py.
- Signed tenant transaction wrapper in services/identity/src/transaction_context.py and SignedTenantContext in signed_context.py.
- An AWS KMS asymmetric ECDSA signer in services/distributed-runtime/src/kms_signer.py.
- A separate HMAC key-provider contract in services/identity/src/kms_key_provider.py.

These are source-level findings. Their presence does not prove they have been composed into a working staging runtime or tested against external providers.

## Critical compatibility gap: tenant-context signer

SignedTenantContext currently obtains raw key bytes from an active_key_provider and computes HMAC-SHA256 locally. KMSHMACKeyProvider also returns key bytes to the application. By contrast, KmsEnvelopeSigner uses AWS KMS asymmetric ECDSA signing and exposes sign/verify operations without exporting private key material.

These designs are not interchangeable:
- An asymmetric KMS signer cannot satisfy the current raw-HMAC-key callback by returning private key bytes.
- Do not export an AWS KMS private key, invent a local substitute, or silently change the database signature format.
- Before using AWS KMS asymmetric signing for tenant context, design and review a versioned signer/verifier protocol and matching PostgreSQL verification function/migration. Preserve key-version lookup, canonical payload encoding, rotation, revocation and backward-compatibility rules.
- Alternatively, select an approved managed HMAC/secret-key service only if its security model explicitly permits the required operation and has documented key custody. Do not assume a KMS product returns raw HMAC secrets.

## OIDC host adapter still required

The repository validates claims and authoritative membership after receiving a verifier callback. A real staging host must supply:
- Exact issuer discovery/JWKS retrieval with bounded cache and refresh.
- A maintained JWT/JWS cryptographic verifier enforcing algorithm allowlist, issuer, audience, expiry, not-before, token profile and key ID.
- Authoritative AXIS account mapping, active membership, role/permission and data-classification stores.
- Revocation and provider outage behaviour, tested fail-closed.

Do not parse JWT payloads and treat them as verified claims. Do not trust tenant ID, roles, permissions or data grants solely from client headers or untrusted claims.

## Runtime configuration and network prerequisites

The strict runtime requires:
- AXIS_BATTERY_DATABASE_URL with sslmode=verify-full.
- AXIS_BATTERY_HOST_FACTORY in module:callable form.
- AXIS_BATTERY_ENVIRONMENT set to staging or production.
- A real host factory that creates trusted OIDC adapters, a compatible signed-context signer, actor resolver and calls build_battery_wsgi_app.
- Correct PYTHONPATH/package layout and pinned runtime dependencies.
- Database migrations applied in the documented order by a separate DBA/migration identity.
- Private object storage, TLS-terminating ingress, redacted logs, monitoring and backup/restore.

The staging env example is a template only. REPLACE values are intentionally non-deployable placeholders.

## Required implementation sequence

1. Select the OIDC provider and document issuer, audience, JWKS policy, token profile and account/membership source.
2. Select the KMS/secret provider and settle the signed-context cryptographic protocol. Resolve the HMAC-versus-asymmetric mismatch before coding a production adapter.
3. Implement the host factory in a separately reviewed module; never add a permissive fallback.
4. Add provider-specific integration tests using synthetic identities and non-production keys.
5. Run migrations on a disposable PostgreSQL 16 database, then run signed two-tenant RLS tests using the exact application role.
6. Verify all 16 Skills load and pass contract tests with authorised synthetic fixtures.
7. Provision a separate restricted Render staging service only after the above tests pass. Do not modify the existing LIVE service.

## Explicitly prohibited shortcuts

- No mock identity or static signing key in staging.
- No disabling TLS verification or RLS.
- No trusting X-Tenant-ID as proof of membership.
- No raw secret, database URL, bearer token or private key in source control, CI logs or chat.
- No public exposure before authentication, tenant isolation, readiness and ingress controls pass.
- No claim of production readiness based only on CI conformance or an HTTP 200 liveness response.
