# AXIS Developer API, Gateway & Universal Skills Execution v1.0

**Document ID:** AXIS-DAPG-001  
**Version:** 1.0  
**Date:** 23 December 2026  
**Status:** Framework-neutral execution gateway and tests implemented; host deployment integrations pending.

## 1. Purpose
Provide a stable API boundary for authorised developers and enterprise systems to discover and invoke versioned AXIS Skills without bypassing identity, tenant, permission, evidence or runtime controls.

## 2. Request flow
HTTPS edge -> OIDC/session middleware -> tenant membership resolution -> RBAC/ABAC -> Skill Registry -> SecureSkillRuntime -> durable idempotency -> durable audit -> response.

Actor and tenant context are derived by trusted middleware. Never accept actor_id, account_id, role, permission, or authoritative tenant context from a JSON payload. The tenant header is only a selector; host identity middleware must verify active membership.

## 3. Implemented reference
`services/developer-api/src/gateway.py` provides:
- Framework-neutral execution entry point.
- Host-injected authentication, registry, authorizer, handlers and schemas.
- Exact Skill ID/version binding.
- Existing SecureSkillRuntime enforcement.
- Request size/JSON bounds and deny-by-default handling.
- Tenant/account-scoped idempotency callback contract and 409 conflict semantics.
- Durable audit confirmation gate.
- Standard JSON response envelope and request correlation header.

`sdk/python/axis_client.py` supplies a transport-injected Python client contract requiring HTTPS. It makes no network calls and holds no credentials.

## 4. API operation
`POST /v1/skills/{skillId}/{version}/executions`
- Bearer token, tenant selector, Idempotency-Key.
- JSON Skill input payload.
- 200 completed; 400 invalid request; 403 policy denial; 404 unknown Skill/version; 409 idempotency conflict; 413 invalid/oversized payload; 500 internal failure.
- Production implementation should add 202 asynchronous execution backed by distributed queue/outbox; do not expose that status until the durable worker path is connected.

## 5. Idempotency contract
Unique key is scoped by tenant and account. Persist canonical payload hash, Skill ID/version, status and response. Same key and same request returns original result; changed payload or Skill version returns 409. Production storage must use atomic insert/claim, lease expiry and concurrency tests. The reference gateway relies on host callbacks and does not claim to implement distributed locking.

## 6. Developer SDK
The Python client injects a transport and token provider, enforces HTTPS base URL, and sends bearer token, tenant selector and idempotency key. A real HTTP transport, retries, timeout policy, TLS pinning policy, telemetry redaction and package publishing remain deployment tasks.

## 7. Mandatory production controls
- API gateway/WAF, TLS, request and response size limits.
- Distributed per-IP, account, tenant and operation rate limiting.
- OIDC verifier/JWKS rotation and session revocation.
- Durable registry and version immutability.
- Full JSON Schema validator, sandboxed workers and least privilege.
- PostgreSQL RLS, durable idempotency and append-only audit.
- Usage metering, billing and licensing enforcement.
- OpenTelemetry instrumentation, abuse monitoring, incident response and penetration testing.

## 8. Release gates
Connect staging IdP, PostgreSQL, registry, distributed idempotency store and audit sink; deploy behind HTTPS gateway; execute concurrent idempotency, cross-tenant, permission, payload abuse, timeout, retry, rate-limit and failure-injection tests; independent security review; legal review of every Skill licence.

## 9. Evidence limits
Unit tests exercise injected in-memory adapters. They do not establish live API deployment, production authentication, rate limiting, database idempotency, worker isolation, billing, SLA, certification or commercial rights. Existing Skill manifests and runtime lifecycle/licence gates remain authoritative.
