# AXIS Battery & Energy MVP composition

## Request path

Browser dashboard -> same-origin HTTPS reverse proxy -> BatteryWSGI -> BatteryAPI
-> BatteryOIDCAuthenticator -> active account/tenant membership and permission
lookups -> BatteryEnergyService -> BatteryEnergyOrchestrator -> fixed 16-Skill
adapter allowlist -> JSON Schema validation -> Skill implementation -> PostgreSQL
repository -> tenant-signed transaction context -> PostgreSQL RLS.

## Composition

- BatteryOIDCAuthenticator delegates signature/JWKS verification to an injected
  verifier and validates issuer, audience, token times, external account mapping,
  active tenant membership, permissions and internal data-classification grant.
- Host composition loads only the fixed in-repository 16 Skill adapters.
- Every Skill input is validated against its package Draft 2020-12 schema before
  execution.
- PostgresBatteryRepository requires a tenant-aware transaction factory and a
  same-transaction audit writer.
- SignedContextTransactionFactory installs transaction-local signed tenant and
  actor context. Battery RLS must use axis_current_tenant_id().
- Evidence bytes remain in a separately controlled object store. The API only
  records opaque object keys, provenance and caller-supplied digest metadata.

## Host-provided dependencies

A deployment must inject and test:
1. an OIDC issuer and API audience;
2. an HTTPS/JWKS transport with bounded timeouts, redirect restrictions and
   issuer allow-listing;
3. authoritative external identity, account, membership and permission stores;
4. a KMS-backed active HMAC signing-key provider;
5. a PostgreSQL transaction factory using a non-owner NOSUPERUSER NOBYPASSRLS role;
6. same-transaction append-only audit persistence;
7. evidence-reference authorisation and controlled object storage;
8. HTTPS ingress, rate limits, request-size limits, logging redaction, monitoring,
   backup/restore and incident-response controls.

No default test token, shared production secret, default tenant, password or
fake identity provider is included. The application must fail closed if any
trusted adapter is missing.

## Database migration order

Follow services/battery_energy_repository/migrations/README.md exactly. In
particular, apply 003_signed_tenant_rls.sql after the identity signed-context
migration and battery base/production migrations. Do not deploy with the legacy
app.current_tenant_id battery policies.

## API operations

- GET /v1/battery/assets/{asset}/passport
- PUT /v1/battery/assets/{asset}/passport
- GET /v1/battery/assets/{asset}/evidence
- POST /v1/battery/assets/{asset}/evidence
- POST /v1/battery/assets/{asset}/skills/{AX-BAT-01..16}/execute
- GET /v1/battery/regulatory-obligations?jurisdiction={code}

Required permissions are operation-specific and enforced by BatteryAPI. The
tenant header is only a selector; the OIDC authenticator must independently
confirm active membership in that tenant.

## Release boundary

This is an MVP composition baseline, not a deployed SaaS product. Production
deployment still requires real provider configuration, migration and RLS tests,
KMS integration, controlled object storage, independent security review,
operational rehearsal, and battery-domain validation.

## Concrete PostgreSQL host adapters

The composition root can build the repository and its host adapters when given:
- a PostgreSQL pool implementing connection() and transaction() (for example a
  configured Psycopg 3 pool);
- a SignedTenantContext configured with a KMS-backed key provider;
- a trusted actor resolver for any internal operation that does not explicitly
  pass an authenticated actor.

The normal HTTP repository path passes the authenticated actor ID explicitly
into each signed transaction; it does not rely on a process-global current-user
variable. The included adapters provide:
- pooled PostgreSQL transaction scopes;
- same-transaction append-only audit writes for repository mutations;
- durable audit transactions for Skill execution lifecycle events;
- evidence-reference authorisation constrained by tenant and evidence state.

A host should add the following directories to PYTHONPATH when starting the WSGI
host: services/battery_api/src, services/battery_energy_repository/src,
services/battery_energy_integration/src, services/identity/src and
services/secure-runtime/src. Install requirements-battery-runtime.txt and the
approved PostgreSQL driver/pool dependency selected by the deployment.

The external JWKS fetcher and KMS client remain explicit dependencies. The
repository does not include a real issuer, cloud account, KMS key, password,
database DSN or production credentials.
