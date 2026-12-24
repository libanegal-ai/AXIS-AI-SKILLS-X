# AXIS Battery Staging — Identity, Tenant Security and Key Management Baseline

**Status:** Proposed implementation baseline; AWS Cognito + AWS KMS direction selected; not a production approval.  
**Scope:** Separate AXIS Battery staging environment only. Existing LIVE service must remain unchanged.

## 1. Decisions and non-goals

This baseline defines adapter contracts and secure configuration for an OIDC identity provider and a managed KMS/secrets service without selecting a vendor. It does not create credentials, provision an identity tenant, enable a KMS key, or assert that the current runtime implements these contracts.

The runtime must fail closed when required configuration or adapters are absent. Do not add a development bypass, accept unsigned tokens, trust caller-supplied tenant identifiers, or fall back to local/static signing keys.

## 2. Identity boundary (OIDC)

The HTTP authentication adapter must:
1. Accept bearer access tokens only over HTTPS.
2. Discover metadata from a configured, exact OIDC issuer; require issuer equality and validate signatures against that issuer's JWKS.
3. Allow only explicitly configured asymmetric signing algorithms. Reject none, algorithm confusion, unknown kid, malformed tokens, and invalid signatures.
4. Validate iss, aud (AXIS API audience), exp, nbf when present, and the token profile expected by the provider. Apply a small bounded clock-skew allowance.
5. Cache JWKS with bounded lifetime and refresh on an unknown kid; fail closed if keys cannot be refreshed and no valid cached key exists.
6. Treat sub as the external subject identifier, not as a tenant identifier.
7. Resolve active tenant membership and roles from AXIS-controlled persistence or a separately authenticated, explicitly configured membership service. Never authorise a tenant solely from a request header, query parameter, or untrusted token custom claim.
8. Construct an immutable request context containing authenticated subject, resolved tenant, granted permissions, token/session identifiers where available, and correlation ID.
9. Enforce RBAC plus resource-level tenant scoping at every read/write boundary. Apply deny-by-default and least privilege.
10. Record security-relevant outcomes without logging bearer tokens, secrets, or unnecessary personal data.

### Required adapter contract

- TokenVerifier.verify(access_token, expected_audience) -> VerifiedPrincipal
- MembershipResolver.resolve(subject, requested_tenant) -> TenantMembership
- AuthorisationPolicy.check(principal, membership, action, resource) -> Decision

These are interface requirements, not claims that classes with these names already exist in the repository.

## 3. Tenant isolation

- Resolve tenant context only after successful authentication.
- Verify membership and tenant status on every request; define a bounded cache only after revocation semantics are documented.
- Scope database access through a transaction-scoped tenant context and enforce tenant predicates in repository methods. Consider PostgreSQL row-level security as defence in depth, not as a replacement for application checks.
- Use parameterised SQL. Never build tenant predicates through string concatenation.
- Ensure background jobs, exports, object storage paths, cache keys, search indexes and audit records carry tenant scope.
- Cross-tenant access attempts must return a non-disclosing denial and emit an audit event.
- Add negative tests for read, update, delete, list, export, job execution and object retrieval across two synthetic tenants.

## 4. Key management and secrets

### KMS adapter

Use a managed KMS/HSM provider selected during deployment. The application receives key identifiers and permission to invoke narrowly scoped operations; it must not receive or persist raw key material.

Required operations:
- Sign or verify only where a documented AXIS use case requires cryptographic signatures.
- Encrypt/decrypt data-encryption keys using envelope encryption for sensitive evidence where applicable.
- Expose key version, algorithm, key state and operation result for audit.
- Support rotation, disablement, revocation and recovery procedures.
- Separate staging keys from production keys and separate signing from encryption keys.

### Secrets adapter

Use the platform's managed secret store for database URLs, OIDC client secrets (only if the selected flow requires one), webhook secrets and service credentials. Inject secrets at runtime; never commit them, put them in images, print them in logs, or expose them to the browser.

Do not use a KMS signing key as a general-purpose application secret. Do not invent keys or credentials for setup examples.

## 5. Configuration contract

See deploy/battery-mvp/battery-staging.env.example. Values marked REPLACE are placeholders and must not be deployed literally. The database connection string must be supplied through Render's private environment/secret mechanism and must not be committed.

Configuration validation must happen at startup. Missing issuer, audience, JWKS/discovery configuration, tenant resolver, KMS adapter configuration, database URL, or required signing/encryption key references must stop startup with a safe, non-secret error.

## 6. Render staging sequence

1. Keep the existing LIVE web service and its environment untouched.
2. Create a separate staging web service from the intended Battery API entry point only after the repository has a verified host/application factory and passing startup tests.
3. Attach the existing staging PostgreSQL instance using Render's private database connection string. Require TLS where the provider endpoint supports it; prefer the internal connection URL for same-region Render services.
4. Set non-secret OIDC issuer/audience and adapter selection values explicitly. Add secret values only in the Render Dashboard's protected environment settings or a supported secret manager.
5. Restrict staging access; use synthetic data only. Do not ingest customer, vehicle, battery, or incident records until privacy, data rights and access controls are approved.
6. Run migrations as a controlled, repeatable release step; never run destructive schema changes automatically on web-service boot.
7. Verify health/readiness separately. Readiness must fail if database, migrations, identity verification, tenant resolution or required KMS operations are unavailable.
8. Run tenant-isolation, auth-negative, key-rotation, backup/restore and audit tests before any external pilot.
9. Record deploy commit, migration version, config revision (not secret values), test evidence and approver.

## 7. Minimum acceptance tests

- Invalid signature, expired token, wrong issuer, wrong audience, unsupported algorithm and unknown key are rejected.
- JWKS outage fails closed when no valid cached signing key exists.
- Missing/disabled tenant membership is denied.
- A valid user in tenant A cannot read or mutate tenant B resources through IDs, filters, exports, jobs, caches or object keys.
- Missing KMS permissions or unavailable KMS blocks protected operations; there is no plaintext/local-key fallback.
- Secret values do not appear in application logs, traces, exceptions, CI output or repository history.
- Key rotation and revocation behaviour is tested with non-production keys.
- Database backup restore is verified in an isolated staging database.

## 8. Release gates still open

This document alone does not implement the adapters or prove production readiness. Before staging can be called operational, engineering must verify the actual Battery API host factory, persistence layer, migrations, OIDC adapter, membership resolver, KMS adapter, object storage controls, observability, backup/restore and the tests above. Independent security review, domain validation, data/licence rights review and operational approval remain separate gates.

## 9. Provider selection record

The engineering direction is recorded in [ADR-AXIS-BATTERY-AWS-001](adr-axis-battery-aws-cognito-kms-staging.md): Amazon Cognito for OIDC, AWS Secrets Manager encrypted with AWS KMS for the tenant-context HMAC secret, and a separate AWS KMS asymmetric key for evidence/envelope signatures. This selection does not mean AWS resources or credentials exist. Record the actual AWS account/region, Cognito User Pool and app client, workload identity path, secret ARN, KMS key ARNs, tenant model, key ownership, retention, recovery contacts and service identities in the deployment record before adding credentials.
