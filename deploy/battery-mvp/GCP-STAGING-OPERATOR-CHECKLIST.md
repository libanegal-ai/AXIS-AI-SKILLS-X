# AXIS Battery — Google Cloud staging operator checklist

## Cloud project and identity
- [ ] Create/select a dedicated non-production Google Cloud project.
- [ ] Confirm billing, region, data residency, retention and support ownership.
- [ ] Enable Identity Platform and configure a dedicated staging tenant/provider.
- [ ] Record exact issuer, project audience, tenant ID (if applicable) and supported token-verification profile.
- [ ] Configure account lifecycle, disabled-user/revocation checks and authorised callback/origin allowlists.

## Keys, secrets and IAM
- [ ] Create a dedicated Secret Manager secret for the tenant-context HMAC key using a controlled generation process.
- [ ] If required, configure Secret Manager CMEK with a dedicated Cloud KMS symmetric encryption key and verify service-agent permissions.
- [ ] Create a separate Cloud KMS asymmetric signing key for evidence/envelope signing.
- [ ] Create a least-privilege service account; grant only required Secret Manager and KMS operations.
- [ ] Verify Render Workload Identity Federation support and actual issuer/audience/subject before creating a WIF provider.
- [ ] Restrict WIF attribute conditions to the exact service identity; do not use wildcard trust.
- [ ] If federation is unsupported, stop and obtain an explicit architecture/risk decision. Do not store service-account JSON keys in GitHub or ordinary environment variables.
- [ ] Approve the PostgreSQL HMAC verifier-copy custody risk and document rotation/revocation ownership.

## Application and database
- [ ] Implement and test Google Identity Platform token verification using a maintained Google library.
- [ ] Implement authoritative AXIS external identity, account, membership, role and permission lookups.
- [ ] Implement Google Secret Manager and Cloud KMS adapters; pin and review dependency licences.
- [ ] Implement the real Battery API host factory and all required persistence/audit/evidence/Skill adapters.
- [ ] Provision PostgreSQL verifier key only through a separate privileged identity; runtime role cannot read verifier-key table.
- [ ] Run migrations, two-tenant RLS tests, key rotation/revocation tests and backup/restore tests.

## Render deployment
- [ ] Keep the existing LIVE service unchanged.
- [ ] Create a separate restricted staging service only after all implementation and security gates pass.
- [ ] Keep database URL and any secret references in protected settings; never commit secret values.
- [ ] Use synthetic data only; restrict ingress and access; enable redacted logs, monitoring and alerts.

## Release gates
- [ ] Startup fails closed with missing or invalid configuration.
- [ ] Wrong-project, wrong-tenant, expired, revoked and invalid-signature tokens are rejected.
- [ ] Identity Platform, Secret Manager and KMS outage/permission-denial behaviour is tested.
- [ ] HMAC key rotation and revocation are tested end-to-end.
- [ ] Tenant isolation, migration, backup and restore tests pass.
- [ ] Independent security, domain and data-rights reviews are complete.
- [ ] Written staging/pilot release approval is recorded.

**Stop condition:** No public staging endpoint if a provider adapter, host factory, credential federation, key custody decision or security test is incomplete. The current Render LIVE service must not be modified by this work.
