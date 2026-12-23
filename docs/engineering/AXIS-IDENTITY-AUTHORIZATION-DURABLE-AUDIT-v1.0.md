# AXIS Identity, Authorization & Durable Audit Infrastructure v1.0

**Document ID:** AXIS-IADA-001  
**Version:** 1.0  
**Date:** 23 December 2026  
**Status:** Reference implementation and PostgreSQL migration proposed; live identity/RLS deployment not verified

## 1. Purpose

Provide a governed identity boundary for AXIS Secure Runtime: OIDC verification adapter contract, authoritative tenant membership resolution, RBAC/ABAC authorization, PostgreSQL row-level security and append-only audit records.

## 2. OIDC authentication

AXIS does not decode or trust bearer tokens itself. A host-injected verifier must validate signature against trusted issuer JWKS, key rotation, allowed algorithm, issuer, audience, token type and time claims. The adapter maps the issuer+subject pair through axis_external_identities to a local AXIS account; it never assumes the OIDC sub is an AXIS account UUID. It then checks active external identity mapping, active local account, active tenant, active membership, server-resolved roles/permissions and data-class grants.

Tenant selection comes from trusted host context and is checked against authoritative membership. Tenant claims inside a token are ignored. The resulting ExecutionContext is passed to Secure Runtime. The verifier implementation/provider is not bundled or connected.

## 3. RBAC and ABAC

Authorization denies by default and checks:
- RBAC: required permission resolved from authoritative membership/role grants.
- Tenant ABAC: resource tenant must equal authenticated principal tenant.
- Data ABAC: requested classification must be granted.
- Environment ABAC: resource environment must match execution environment.
- Authentication context: MFA and recent authentication for privileged actions.

This reference evaluator does not replace a policy administration service or transactional IAM store.

## 4. PostgreSQL RLS

Migration `services/identity/migrations/002_rls_and_durable_audit.sql` enables and forces RLS on selected identity tables. Tenant and actor context use transaction-local settings `axis.tenant_id` and `axis.actor_id`. Missing context fails closed. Use a non-owner application role without BYPASSRLS; set both values within each transaction from trusted authentication middleware and validated membership.

The external identity registry is intended for identity-service-only access and must not be granted to ordinary application roles. Sessions, password-reset events and identity audit use ENABLE policies but deliberately not FORCE RLS so the tightly restricted global reset function retains account-wide semantics. This preserves the tightly restricted SECURITY DEFINER global password reset function from migration 001, which must invalidate sessions account-wide across tenants. Application roles remain subject to RLS; table ownership and function grants must be tightly restricted and reviewed. The app must not own these tables or hold BYPASSRLS.

The migration does not secure every future tenant table. Apply reviewed policies to every tenant-owned table, view, stored procedure, worker, export and reporting path. Test missing context, forged tenant IDs and cross-tenant access using the actual non-owner application role.

## 5. Durable audit

Migration 002 adds the external OIDC subject registry, tenant-scoped account/organisation/role visibility policies, tenant audit events and per-tenant chain heads. Insert triggers lock each tenant head, assign sequence/previous hash and calculate a SHA-256 digest. Update/delete are rejected. The Python adapter uses parameterized SQL and rejects common credential-bearing field names.

A database superuser/DBA can still alter schema or data. This is tamper-evident application audit, not absolute immutability. Production should export to separately administered immutable/WORM storage, use KMS-managed signing keys, retention, alerting and independent verification.

## 6. Global password recovery

Previously approved policy remains unchanged: a successful account-wide reset changes the global credential version and invalidates sessions across every tenant. Migration 001 contains the proposed function. Reset challenge verification, replay resistance, delivery channel, and function privileges still require security validation. Migration 002 deliberately avoids FORCE RLS on the tables used by that privileged flow.

## 7. Files

- `services/identity/src/oidc_context.py`
- `services/identity/src/authorization.py`
- `services/identity/src/audit.py`
- `services/identity/migrations/002_rls_and_durable_audit.sql`
- `services/identity/tests/test_identity_security.py`
- `services/identity/tests/test_rls_migration_contract.py`

## 8. Release gates

1. Select/review OIDC provider and verifier; validate signature/JWKS rotation, revocation and token types.
2. Apply migrations in disposable PostgreSQL CI; test RLS under non-owner, non-BYPASSRLS roles.
3. Add adversarial cross-tenant tests for every tenant table, view, function, export, queue and cache.
4. Review SECURITY DEFINER ownership/search_path and grants; prevent direct audit-head mutation.
5. Export audit to separately administered immutable storage and implement key management/verification.
6. Validate global password reset, session invalidation and reset replay protection.
7. Complete independent penetration testing, privacy/legal review and recovery exercises.
8. Clear Skill licensing and production release approvals.

No production deployment, security certification, regulatory compliance or live tenant isolation is claimed.


## 9. Automated validation evidence

GitHub Actions run `51237966071` completed successfully at commit `8d3862d8f49a3471c8abc90b2192376a3950e5c6` with **16/16 jobs successful** across the full Foundational 10 conformance workflow.

The identity security job executed **33 tests**: 24 OIDC/RBAC/ABAC/audit adapter tests and 9 static PostgreSQL migration contract tests. The suite includes issuer/audience/authorized-party/time validation, external OIDC subject-to-local-account mapping, inactive account/tenant/membership denial, tenant claim non-authority, cross-tenant denial, permission/data/MFA/freshness controls, credential redaction and parameterized audit writes.

Run: https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51237966071

These are Python unit tests and static SQL contract checks. They do not execute migration 002 against a live PostgreSQL instance, prove actual RLS behaviour, connect an OIDC provider, verify real JWT signatures, or establish deployed durable audit and production security assurance.
