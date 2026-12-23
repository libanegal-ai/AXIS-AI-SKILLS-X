# AXIS Developer API Gateway v1.0

Framework-neutral gateway reference and dependency-free Python SDK boundary.

## Execution path
1. Host authentication adapter validates OIDC/session and resolves authoritative tenant membership.
2. Gateway binds request/correlation/tenant to the authenticated principal; caller body cannot set actor identity.
3. Existing RBAC/ABAC authorizer checks `skills.execute`.
4. Registry resolves exact Skill ID and version; descriptor binding is checked.
5. SecureSkillRuntime enforces lifecycle, licence, scopes, data classes, schema and audit policy.
6. Host idempotency store returns an earlier result or atomically stores the new result.
7. Host audit sink must confirm persistence.

## Host adapters required
OIDC/session authentication, registry, policy decision, handlers, full JSON Schema validator, persistent idempotency store, durable audit. These are mandatory injections; no fake defaults are supplied.

## Idempotency
Scope key by tenant + account. Store request hash, Skill ID/version, response and retention expiry. Enforce atomic uniqueness/claim semantics in the backing store. Same key with different request returns 409. Production implementation must handle concurrent requests using a transactional claim/lease; this reference's callback contract does not itself implement locking.

## SDK
`sdk/python/axis_client.py` is a transport-injected client contract; it performs no network I/O. The integrating application must supply a reviewed HTTPS transport and secure token provider.

## Security and release boundaries
No HTTP server/framework, API deployment, public API key issuance, rate limiter, billing/usage meter, production registry, distributed idempotency backend, or external SDK package is included. No live Skill execution is claimed. Current draft/licence states continue to be enforced by SecureSkillRuntime.
