# AXIS Battery staging — operator checklist

## Before provisioning the web service
- [ ] Confirm the Battery API application factory and startup command from repository code.
- [ ] Confirm migrations and migration rollback/forward-recovery plan.
- [ ] Select OIDC provider; create a dedicated staging tenant/application.
- [ ] Register the exact staging API audience and HTTPS callback/allowed origins as required.
- [ ] Select KMS provider; create separate staging signing/encryption keys with least-privilege service identity.
- [ ] Select secret manager and define rotation/incident ownership.
- [ ] Confirm data region, retention, backup and restore requirements.

## Render setup
- [ ] Do not edit the existing LIVE service.
- [ ] Use a separate staging web service and the existing staging PostgreSQL database.
- [ ] Add non-secret config from battery-staging.env.example.
- [ ] Add database URL and provider credentials only through Render's protected environment/secret interface.
- [ ] Never paste credentials into GitHub, issues, pull requests, chat, build arguments or logs.
- [ ] Keep staging private/restricted and synthetic-data-only.

## Verification before pilot
- [ ] Startup fails closed with missing or invalid configuration.
- [ ] OIDC negative tests pass.
- [ ] Tenant isolation tests pass across at least two synthetic tenants.
- [ ] KMS permission-denial, outage, rotation and revocation tests pass.
- [ ] Migration, backup and restore tests pass.
- [ ] Audit, monitoring and alerting are reviewed.
- [ ] Independent security, domain and data-rights reviews are completed.
- [ ] Written release approval is recorded.

**Stop condition:** If any required adapter is a stub, any secret is missing, or any isolation/security test fails, do not expose the staging API publicly.
