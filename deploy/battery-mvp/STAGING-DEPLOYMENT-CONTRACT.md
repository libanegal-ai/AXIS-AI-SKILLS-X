# AXIS Battery & Energy — staging deployment contract

**Status:** staging preparation specification; not a deployable image or production approval.

This contract makes the host dependencies explicit before a controlled staging environment is provisioned. The repository currently provides the WSGI adapter, API composition root, PostgreSQL repository adapters, dashboard and Nginx gateway template. It does not yet provide a complete executable host entrypoint or production infrastructure.

## 1. Required host integrations

The staging host MUST inject all of the following through managed configuration/secrets. The application must fail closed if any required dependency is missing or unhealthy.

| Integration | Required contract | Not supplied by this repository |
|---|---|---|
| OIDC identity | Trusted issuer, audience, JWKS/signature verifier, account lookup, active tenant membership lookup and permission lookup | Identity provider and authoritative stores |
| Tenant signing | `SignedTenantContext` backed by a managed KMS/HSM signer; key ID, rotation, revocation and verification policy | KMS/HSM and key lifecycle |
| PostgreSQL | PostgreSQL 16+, TLS verification, least-privilege role, migrations applied in order, connection pool implementing `connection()` and connection `transaction()` | Database instance, credentials, pool and selected driver |
| WSGI server | Supported WSGI server with pinned version, non-root process, bounded workers/timeouts and graceful shutdown | Server package and launch entrypoint |
| Evidence object store | Private bucket/container, encryption, immutable/versioned object policy, malware/content controls, authorised upload/download flow | Object storage and evidence-byte upload |
| Gateway/ingress | Reviewed Nginx config, TLS termination, trusted proxy configuration, request-size/rate limits | DNS, certificate, ingress and deployment |
| Operations | Centralised redacted logs, metrics, alerting, backup/restore, incident ownership and rollback | Monitoring and operational service |

Do not place secrets in source control, image layers, browser storage, logs, Skill prompts or test fixtures. Use a managed secret provider and short-lived workload identity where available.

## 2. Startup requirements

The future host entrypoint MUST:

1. Load configuration from the deployment's approved secret/configuration provider.
2. Validate OIDC issuer/audience and prove JWKS retrieval/verification works.
3. Confirm KMS signing and verification with a non-production test context; never log token or signature material.
4. Open a TLS-verified PostgreSQL connection and verify the expected schema/migration version.
5. Verify signed tenant context is applied transaction-locally before any tenant-scoped query.
6. Construct the authenticator and call `build_battery_wsgi_app` with trusted adapters.
7. Verify exactly 16 allowlisted Skill adapters load.
8. Expose readiness only after all mandatory dependencies pass; liveness must not disclose internal configuration.
9. Exit non-zero on invalid or missing security configuration. No mock identity, development key or permissive fallback is allowed in staging.

The host must set a bounded connection pool, connection/acquisition timeout, statement timeout, TLS certificate verification, and explicit pool shutdown on process termination. Select and pin the PostgreSQL driver/pool only after its exact licence and transitive dependency inventory have been reviewed for the intended distribution model.

## 3. Database and migration controls

- Apply identity migrations before Battery migrations, in the repository's documented order.
- Use a dedicated application role; do not run the application as a schema owner or superuser.
- Keep row-level security enabled and forced on the protected tables.
- Verify the application role cannot bypass RLS.
- Run the signed two-tenant integration suite against the exact staging PostgreSQL major version before acceptance.
- Test backup restoration and migration rollback on disposable staging data.
- Do not use synthetic CI credentials or the CI database as a production data source.

## 4. Gateway and network controls

The supplied `nginx.conf` listens on port 8080 and is an internal gateway template. It is not HTTPS by itself. Deploy it only behind a reviewed TLS-terminating ingress, or add a separately reviewed TLS listener and certificate lifecycle. The API service must remain on a private network and must not be directly exposed.

Configure trusted forwarded headers only from the ingress; do not trust client-supplied forwarded identity. Preserve the same-origin dashboard API path. Confirm that access/error logs redact Authorization, tenant selectors, cookies and sensitive request bodies.

## 5. Acceptance tests

A staging release candidate is not accepted until all of these have recorded evidence:

- [ ] Reproducible build from an immutable commit and pinned dependencies.
- [ ] Dependency licence inventory and vulnerability scan reviewed.
- [ ] SBOM generated, downloaded, parsed and reviewed (not merely artifact-uploaded).
- [ ] OIDC issuer, audience, expiry, signature, account status, tenant membership and permission negative tests pass.
- [ ] KMS key rotation/revocation and signature rejection tests pass.
- [ ] Live PostgreSQL signed-context and cross-tenant read/write isolation tests pass.
- [ ] API authentication, authorisation, payload limits, rate limits and error handling tests pass.
- [ ] Evidence object upload/download authorisation, integrity, retention and malware controls pass.
- [ ] All 16 Skill contracts pass with authorised, chemistry/application-appropriate test fixtures.
- [ ] Independent security assessment and penetration test findings are remediated.
- [ ] Monitoring, alerting, backup/restore, incident response and rollback are rehearsed.
- [ ] Named engineering, security, legal and battery-domain approvers sign the release record.

## 6. Battery safety boundary

AXIS is decision-support software. It does not replace BMS, protection electronics, OEM controls, charger safeguards, accredited testing laboratories or qualified engineering judgement. Do not enable operational control or safety-critical actuation through this staging package. Chemistry- and application-specific outputs remain subject to authorised datasets, calibrated measurements and qualified review.

## 7. Current release decision

**Staging deployment: not yet executed. Production deployment: not approved. Commercial release: not approved.**

The successful automated conformance and tenant-isolation runs are useful evidence for the code baseline, but they do not substitute for the external host integrations, staging acceptance, legal rights review, independent security review or battery-domain validation listed above.
