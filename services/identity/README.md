# AXIS Identity & Authorization Foundation v1.0

Reference components for OIDC verified-principal adaptation, active tenant membership, deny-by-default RBAC/ABAC, PostgreSQL RLS and append-only tenant audit.

## OIDC trust boundary

`authenticate_bearer_token` never decodes a bearer token. It calls a host-injected verifier that must validate signature against trusted issuer JWKS, key rotation, allowed algorithm, issuer, audience, token type and standard time claims. This module then checks issuer/audience/time claims, active account/tenant membership and server-resolved permissions. Tenant selection comes from trusted host context and is checked against the authoritative membership store; token tenant claims are ignored.

## PostgreSQL RLS

Migration `migrations/002_rls_and_durable_audit.sql` enables and forces RLS on selected tenant identity tables. The host must set transaction-local `axis.tenant_id` and `axis.actor_id` from authenticated server context. Use a non-owner application role without BYPASSRLS. Never set tenant context from an untrusted request body. Some identity tables deliberately do not FORCE RLS so the tightly restricted account-wide password reset SECURITY DEFINER function from migration 001 retains global session invalidation semantics; the app role remains subject to RLS.

RLS does not automatically secure future product tables, views, functions, exports, caches, queues or worker processes. Each requires its own policies and adversarial cross-tenant tests.

## RBAC + ABAC

Deny-by-default evaluator checks exact resource tenant, server-resolved permission, data classification, environment, MFA and authentication freshness.

## Durable audit

PostgreSQL trigger assigns a serialized per-tenant sequence and SHA-256 hash chain. Update/delete are rejected. Python sink uses parameterized SQL and rejects common credential fields. Database superusers/DBAs can still alter infrastructure; export to separately administered immutable/WORM storage and use managed signing keys for stronger evidence.

## Tests

```bash
PYTHONPATH=../secure-runtime/src:src python -m unittest discover -s tests -p 'test_*.py' -v
```

No OIDC provider is connected, no cryptographic verifier is bundled, and no live PostgreSQL migration/RLS test has been executed. This is not production security assurance.
