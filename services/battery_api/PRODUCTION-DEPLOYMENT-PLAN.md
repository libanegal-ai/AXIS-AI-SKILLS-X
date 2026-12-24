# AXIS Battery API — Staging-to-Production Deployment Plan

**Date:** 2026-12-25  
**Status:** Pre-deployment engineering plan; no production approval implied.

## Deployment model

The repository's intended WSGI runtime is `services/battery_api/src/runtime_entrypoint.py`, which calls the strict bootstrap in `services/battery_api/src/runtime.py`. The bootstrap requires all of the following before it starts:

- `AXIS_BATTERY_DATABASE_URL`: PostgreSQL connection string with `sslmode=verify-full`.
- `AXIS_BATTERY_HOST_FACTORY`: trusted `module:callable` factory.
- `AXIS_BATTERY_ENVIRONMENT`: `staging` or `production`.
- Optional bounded connection-pool settings.

The runtime deliberately fails closed. Do not point Gunicorn at this entrypoint until the host factory is implemented, tested and installed with all sibling source packages on `PYTHONPATH`.

## Existing composition components

The repository already contains:
- `services/battery_api/src/host_composition.py`: API and 16 Skill composition root.
- `services/battery_api/src/oidc_auth.py`: OIDC authenticator adapter, requiring injected verifier and authoritative identity stores.
- `services/identity/src/oidc_context.py`: issuer/audience/time and tenant-membership validation contract.
- `services/identity/src/kms_key_provider.py` and `signed_context.py`: KMS-backed key-provider contract and signed transaction context.
- `services/battery_energy_repository/src/host_adapters.py`: PostgreSQL transaction, audit and evidence metadata adapters.
- `services/battery_energy_repository/src/postgres_repository.py`: tenant-scoped repository.
- `services/battery_energy_integration/src/adapters.py`: fixed allowlist of 16 Skill callables.

These are composable building blocks, not a complete deployed identity/KMS host. The trusted issuer, JWKS verifier, account/membership/permission stores, active KMS key provider and evidence object-store authorizer must be supplied by the deployment host and independently tested.

## Safe deployment sequence

1. Keep the existing read-only reference dashboard online; do not replace its WSGI target with an unconfigured API target.
2. Build a dedicated staging host module that composes the repository components above and pins all source paths and runtime dependencies.
3. Implement and test a bounded, issuer-allow-listed OIDC/JWKS verifier and authoritative account/tenant/permission adapters.
4. Integrate a real KMS/HSM-backed active signing-key provider; verify key rotation and revocation.
5. Provision a staging PostgreSQL database, apply migrations, and verify TLS, signed tenant context, RLS and a least-privilege non-owner runtime role.
6. Implement controlled evidence object storage and tenant-scoped authorisation. Database evidence rows store metadata only; they do not upload evidence bytes.
7. Add the host module and deployment dependencies; run API, repository, identity and end-to-end tests on the exact commit.
8. Deploy to isolated staging through secret-manager environment variables; test health/readiness, authentication, cross-tenant denial, audit atomicity, restore and rollback.
9. Complete independent security review, battery-domain validation and rights/provenance clearance for all Skills.
10. Only after written release approval, create a separate production service and durable database, set production secrets, and deploy the exact approved commit.

## Current hosting constraint

The currently observed Render service is a free-plan reference dashboard. Its environment audit returned no service-level environment variables. The currently observed free PostgreSQL resource is temporary and expires on 2027-01-23. It is not suitable as production persistence. No secrets, database URLs, issuer values or KMS credentials are stored in this repository or this plan.

## Safety and commercial boundaries

- Do not deploy a mock authenticator, development signing key, hard-coded credential, bypassed tenant check or non-TLS database connection.
- Do not enable production Skill execution while any Skill remains draft or lacks documented commercial-use rights.
- Keep all outputs informational and human-reviewed; no battery device control, universal safety thresholds, certification or substitution for BMS/protection electronics or accredited labs.
- This plan is not a production release approval.
