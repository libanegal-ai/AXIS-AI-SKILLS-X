# ADR-AXIS-BATTERY-AWS-001 — AWS Cognito and KMS staging integration

**Status:** Approved direction for engineering; implementation and security review pending.  
**Environment:** Dedicated AXIS Battery staging only.  
**Existing LIVE service:** Explicitly out of scope.

## Decision

Use the following AWS-backed components for the separate Battery staging environment:

1. **Amazon Cognito User Pool** as the OIDC identity provider for human/API access tokens.
2. **AWS Secrets Manager** for the AXIS tenant-context HMAC secret, encrypted at rest with a dedicated **AWS KMS symmetric encryption key**.
3. **AWS KMS asymmetric ECDSA key** for signing evidence/envelope artifacts where the existing `KmsEnvelopeSigner` interface is used. Keep this separate from the database tenant-context signature.
4. **AWS IAM workload identity / short-lived credentials** for the staging host. Do not put long-lived AWS access keys in the repository or Render environment if a supported workload identity/federation route is available. If Render-to-AWS federation is not configured, stop and design the least-privilege credential delivery path before deployment.

This decision selects the architecture, not a Cognito User Pool, AWS account, region, KMS key, secret, or Render credential. Those resources and identifiers have not yet been provisioned or supplied.

## Cognito access-token profile

The API accepts Cognito **access tokens**, not ID tokens, as bearer credentials.

The verifier must validate all of the following before returning claims:
- Signature using the exact User Pool JWKS URI: `https://cognito-idp.<region>.amazonaws.com/<userPoolId>/.well-known/jwks.json`.
- Exact issuer: `https://cognito-idp.<region>.amazonaws.com/<userPoolId>`.
- `token_use == "access"`.
- `client_id` equals the configured staging app client ID.
- `exp`, `iat`, optional `nbf`, `kid`, and configured asymmetric algorithm allowlist (RS256 only unless separately reviewed).
- Token is not an ID token; reject an ID token even if it has a valid signature.
- Unknown `kid`: refresh JWKS once under bounded cache/timeout rules; fail closed if refresh cannot establish a trusted key.
- Provider outage: use only a still-valid cached key under the documented cache policy; otherwise deny.

**Important integration note:** Cognito access tokens commonly identify the app client with `client_id`, while ID tokens use `aud`. The current generic AXIS OIDC validator expects an `aud` claim. The Cognito adapter must implement a provider-specific, reviewed mapping that checks `token_use=access` and exact `client_id`; it must not simply skip audience/client validation or accept ID tokens as a workaround.

Cognito `sub` is an external subject identifier only. Resolve it through an AXIS-controlled external-identity mapping, then load active AXIS account, tenant membership, roles, permissions and data-classification grants from authoritative stores. Cognito groups/custom claims must not independently grant AXIS tenant access.

## Tenant transaction signature — retain HMAC for PostgreSQL RLS

The current PostgreSQL migration `003_signed_tenant_context.sql` verifies HMAC-SHA256 inside PostgreSQL using `axis_context_signing_keys`. It cannot directly call AWS KMS asymmetric `Verify` from PL/pgSQL, and the current `SignedTenantContext` API expects raw HMAC key bytes. Therefore the AWS asymmetric signer is **not** a drop-in replacement for tenant transaction context.

For the initial AWS staging implementation:
- Keep the existing HMAC-SHA256 wire format for tenant transaction context until a separately reviewed database-verifier migration is available.
- Generate a random 256-bit-or-stronger HMAC secret in a controlled provisioning step.
- Store the application copy in AWS Secrets Manager, encrypted with a dedicated KMS symmetric key. The host retrieves it at runtime using least-privilege IAM; do not log or persist it outside the protected process memory.
- Provision the matching verifier copy into PostgreSQL `axis_context_signing_keys` using a separate privileged migration/rotation identity. The runtime application role must not have SELECT access to that table.
- Keep the PostgreSQL SECURITY DEFINER verification function and narrowly scoped grants. Review function ownership, search_path, table privileges and application-role permissions before enabling RLS.
- Rotation must be coordinated: add new key as active, deploy host using new key, verify transactions, then deactivate old key only after all in-flight transactions and rollback windows have elapsed. Revocation is fail-closed.

This means the database remains a trusted secret custodian for the verifier copy. That residual risk must be explicitly accepted by the security reviewer; if it is not acceptable, do not deploy this design. A future asymmetric design requires a database-supported public-key verification mechanism (for example, a supported and audited extension or a redesigned trusted verification boundary) plus a versioned migration. Do not invent such a mechanism.

## Separate KMS asymmetric signing

Use the existing `KmsEnvelopeSigner` only for artifacts whose verifier can call AWS KMS Verify or use a separately published public-key verification path. Store key identifiers and signature metadata, never private key material. Maintain a key-version allowlist for verification, and test rotation, disablement and revocation.

Do not reuse this asymmetric signature format for PostgreSQL RLS context unless the database verifier is independently implemented and reviewed.

## Required staging configuration (names only; values are supplied after provisioning)

- `AWS_REGION`
- `AWS_COGNITO_USER_POOL_ID`
- `AWS_COGNITO_APP_CLIENT_ID`
- `AWS_COGNITO_ISSUER`
- `AWS_COGNITO_JWKS_URL`
- `AWS_SECRETS_MANAGER_TENANT_HMAC_SECRET_ARN`
- `AWS_KMS_SECRET_ENCRYPTION_KEY_ARN`
- `AWS_KMS_EVIDENCE_SIGNING_KEY_ARN`
- `AXIS_BATTERY_DATABASE_URL` (Render protected secret setting; TLS verification required)
- `AXIS_BATTERY_HOST_FACTORY` (implemented module:callable only)

These are configuration identifiers, not credentials. Never commit real secret values, bearer tokens, database URLs, AWS access keys or private key material.

## Implementation progress and remaining work

The repository now contains:
- `RS256JWKSVerifier` for strict RS256/JWKS signature verification with bounded cache and key-rotation refresh.
- `CognitoAccessTokenVerifier` to enforce exact Cognito issuer, `token_use=access`, exact `client_id`, and configured API scopes before mapping the verified client ID to the AXIS generic audience field.
- `AWSSecretsManagerHMACKeyProvider` to retrieve a versioned HMAC secret through an injected AWS client, with a bounded in-process cache and explicit invalidation.
- Unit tests for Cognito profile rejection and Secrets Manager key retrieval/cache behaviour.

These are source additions, not verified live AWS integrations. The tests have not yet been run in CI for the latest commit. Remaining work:
1. Implement and review the bounded HTTPS JWKS transport for the exact Cognito JWKS URL (timeouts, redirects, response-size cap and egress policy).
2. Compose the Cognito verifier with `OIDCConfig` and `BatteryOIDCAuthenticator`; configure expected issuer, app client and API scopes from the real staging User Pool.
3. Implement authoritative AXIS external-subject, account, membership, role and permission lookups against the approved identity data source.
4. Instantiate the AWS SDK clients using a verified least-privilege workload identity path; pin and review the SDK dependency and licences.
5. Provision and rotate the matching PostgreSQL HMAC verifier key through a separate privileged process; verify app-role access restrictions.
6. Compose the actual Battery host factory, PostgreSQL pool, repository, audit/evidence adapters and all 16 Skill adapters.
7. Test Cognito invalid/expired/wrong-client/ID-token/unknown-kid cases; Secrets Manager and KMS denial/outage; HMAC rotation/revocation; and two-tenant RLS isolation.
8. Run migrations against the dedicated staging PostgreSQL database and verify backup/restore.
9. Only then create a restricted, synthetic-data-only Render staging web service. Do not alter the existing LIVE service.

## Open deployment inputs

The following are not yet known and must not be guessed: AWS account/region, Cognito User Pool ID, app client ID, staging API client flow, IAM role/federation path from Render, Secrets Manager secret ARN, KMS key ARNs, and the AXIS account/membership data source. If any are absent, staging deployment remains blocked.

## Security and release status

This ADR is an engineering direction, not a security certification, production approval or proof that AWS resources exist. Independent security review, legal/data-rights review, domain validation, operational readiness and written release approval remain mandatory.
