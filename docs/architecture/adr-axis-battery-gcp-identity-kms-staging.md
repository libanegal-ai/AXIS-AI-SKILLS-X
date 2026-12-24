# ADR-AXIS-BATTERY-GCP-001 — Google Cloud identity and key management

**Status:** Proposed engineering direction; implementation, provider provisioning and independent security review pending.  
**Scope:** Dedicated AXIS Battery staging only.  
**Hosting:** Keep the existing Render LIVE service unchanged.  
**Supersedes:** The proposed AWS/Cognito/KMS staging direction in PR #5. That AWS proposal must not be merged or deployed.

## Decision

Use Google Cloud as the managed identity and cryptographic-services provider for a separate, restricted AXIS Battery staging environment:

1. **Identity Platform** for user identity and signed identity tokens. Configure a dedicated staging project/tenant and exact authorised sign-in providers.
2. **Secret Manager** for the tenant-context HMAC secret, with a dedicated Cloud KMS symmetric key used as the Secret Manager CMEK where supported and configured.
3. **Cloud KMS asymmetric signing key** for evidence/envelope signatures where the existing signer contract supports remote signing and verification. Keep this separate from tenant-context HMAC.
4. **Cloud IAM service account** with narrowly scoped roles for the staging application.
5. **Workload Identity Federation (WIF)** only if Render can provide a supported, verifiable OIDC identity/token that Google STS can validate. Do not assume Render supports this or invent an issuer, audience, subject claim, or trust condition. If federation is unavailable, keep deployment blocked until a reviewed short-lived credential path is selected. Do not put service-account JSON keys in GitHub or ordinary Render environment variables.

This ADR selects a proposed architecture; it does not create a Google Cloud project, Identity Platform tenant, service account, key, secret, or federation provider.

## Identity token profile

Use Identity Platform/Firebase-compatible signed ID tokens only if the implementation uses Google's maintained token-verification library and validates the exact staging project and tenant configuration.

Required validation:
- Signature and key ID using Google's published signing keys through a maintained verifier with bounded cache/refresh.
- Exact issuer for the configured project: `https://securetoken.google.com/<PROJECT_ID>`.
- Exact audience equal to the configured project ID.
- Valid `exp`, `iat`, `auth_time`, and non-empty `sub`; enforce a bounded clock-skew policy.
- Validate tenant identity where multi-tenancy is enabled; reject tokens from other tenants.
- Validate revocation/disabled-user state according to the approved session policy.
- Reject unsigned tokens, unexpected algorithms, wrong issuer/audience, expired tokens, unknown tenants and unverifiable keys; fail closed on provider failure when no valid cached verification material exists.

The token's subject is an external identity only. Resolve it through an AXIS-controlled external-identity mapping, then load active AXIS account, tenant membership, roles, permissions and data-classification grants from authoritative AXIS stores. Identity Platform custom claims or tenant identifiers must not independently grant AXIS access.

Do not treat a decoded JWT payload as verified claims. Do not trust tenant IDs, roles or permissions from client headers.

## Tenant transaction signature — preserve current PostgreSQL contract initially

The current `SignedTenantContext` computes HMAC-SHA256 locally using raw key bytes, while PostgreSQL migration `003_signed_tenant_context.sql` verifies the signature using `axis_context_signing_keys`. Cloud KMS remote asymmetric ECDSA signing is not a drop-in replacement.

For an initial staging implementation:
- Preserve the existing HMAC-SHA256 wire format.
- Store the application HMAC secret in Secret Manager; use Secret Manager CMEK backed by a dedicated Cloud KMS symmetric encryption key if enabled and supported for the selected project/region.
- Provision the matching verifier copy into PostgreSQL using a separate privileged migration/rotation identity. The runtime application role must not SELECT from the verifier-key table.
- Keep the PostgreSQL SECURITY DEFINER verification function and narrowly scoped grants; review function owner, search_path, table privileges and application-role permissions before enabling RLS.
- Coordinate key rotation: add a new active key, deploy the host with the new key, verify transactions, then deactivate the old key only after the rollback and in-flight transaction window. Revocation must fail closed.

This design leaves PostgreSQL holding a verifier copy of the HMAC secret. That residual custody risk must be explicitly accepted by the independent security reviewer. If it is not acceptable, do not deploy this design. A future remote-MAC design using Cloud KMS MACSign/MACVerify requires redesigning the trusted verification boundary because PostgreSQL's current PL/pgSQL function cannot directly call Cloud KMS. Do not silently change the wire format or invent a database extension.

## Evidence signing

Use a dedicated Cloud KMS asymmetric signing key for evidence/envelope artifacts only where the verifier can call Cloud KMS Verify or use a separately reviewed public-key verification path. Store key resource names and signature metadata, never private-key material. Test key versioning, rotation, disablement and revocation.

Do not reuse this asymmetric signature format for PostgreSQL RLS tenant context unless the database verifier protocol and migration are independently designed, implemented and reviewed.

## Render-to-Google Cloud identity

The application is currently hosted on Render. Before granting it Google Cloud access:
- Verify whether Render supplies a supported outbound OIDC identity suitable for Google Workload Identity Federation.
- Record the actual issuer, audience, subject and token lifetime from official Render documentation and a live, non-secret test.
- Restrict the Google WIF provider attribute condition to the exact Render service/workspace identity; never use a broad wildcard.
- Grant only the minimum Secret Manager access and Cloud KMS operations required.
- Test token expiry, provider outage, audience mismatch, subject mismatch and permission denial.

If Render cannot provide a supported federated identity, stop. Do not substitute a long-lived service-account private key without a separately approved risk decision. Moving the Battery API to Cloud Run with an attached service account is a possible alternative, but it is a hosting change and requires separate approval.

## Required non-secret configuration names

- `GCP_PROJECT_ID`
- `GCP_REGION`
- `IDENTITY_PLATFORM_TENANT_ID` (only if multi-tenancy is enabled)
- `IDENTITY_PLATFORM_ISSUER`
- `IDENTITY_PLATFORM_AUDIENCE`
- `IDENTITY_PLATFORM_JWKS_URL` (only if required by the selected verifier; do not hand-build discovery)
- `GCP_SECRET_MANAGER_TENANT_HMAC_SECRET_RESOURCE`
- `GCP_KMS_SECRET_CMEK_RESOURCE` (if Secret Manager CMEK is enabled)
- `GCP_KMS_EVIDENCE_SIGNING_KEY_RESOURCE`
- `AXIS_BATTERY_DATABASE_URL` (Render protected secret setting; TLS verification required)
- `AXIS_BATTERY_HOST_FACTORY` (implemented module:callable only)

These are configuration identifiers, not credentials. Never commit secret values, service-account private keys, database URLs, bearer tokens or private signing material.

## Required implementation before staging

1. Confirm the actual Identity Platform token profile and implement the maintained Google verifier with exact project/tenant checks.
2. Implement bounded key refresh and revocation/disabled-user handling.
3. Implement authoritative AXIS external-subject, account, membership, role, permission and data-classification lookups.
4. Implement Google Secret Manager and Cloud KMS adapters using reviewed, pinned dependencies and least-privilege credentials.
5. Verify Render-to-GCP federation or select a separately approved hosting/credential architecture.
6. Resolve the HMAC verifier-key custody decision and implement privileged provisioning/rotation.
7. Compose the actual Battery API host factory, PostgreSQL pool, repository, audit/evidence adapters and all 16 Skill adapters.
8. Test wrong/expired/revoked tokens, wrong project/tenant, key refresh, IAM denial/outage, HMAC rotation/revocation and two-tenant RLS isolation.
9. Run migrations on the dedicated staging PostgreSQL database and verify backup/restore.
10. Only then create a restricted, synthetic-data-only Render staging service. Do not modify the existing LIVE service.

## Release boundary

This is an engineering architecture proposal, not a security certification, production approval, proof of cloud resources, or proof of a working deployment. Independent security review, domain validation, data-rights review, operational readiness and written release approval remain mandatory.
