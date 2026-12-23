# AXIS Skills Runtime & Execution Engine v0.1.0

This package implements a policy-gated execution orchestrator. It does **not** execute untrusted Skill code inside the AXIS application process.

## Execution sequence

1. Require an authenticated AXIS principal and `skills.execute` permission.
2. Restrict execution to the `test` environment.
3. Resolve an immutable Skill version through a trusted tenant-scoped registry adapter.
4. Require lifecycle state `approved_for_testing`.
5. Revalidate the manifest and enforce tenant identity, Skill-declared permission scopes, network declaration, and request/response mode.
6. Require an approval adapter and valid approval reference whenever the manifest requests human approval or declares high/critical risk.
7. Retrieve package bytes from a trusted package adapter and verify package and embedded-manifest digests.
8. Delegate to an explicitly configured external sandbox adapter with timeout, memory and network allowlist constraints.
9. Record a structured execution audit event.

## Adapter contracts

- `registry_get(tenant_id, skill_id, skill_version)` returns a tenant-bound record containing `tenant_id`, `skill_id`, `skill_version`, `lifecycle_status`, `manifest`, `package_sha256`, and `manifest_sha256`.
- `package_get(tenant_id, skill_id, skill_version)` returns the exact ZIP bytes whose digest is in the trusted registry.
- `sandbox_execute(**request)` must be an independently reviewed sandbox service. It must enforce isolation, CPU/memory/time limits, filesystem restrictions, network egress allowlists, secret isolation, output-size limits, process cleanup, and execution idempotency. The AXIS engine does not provide these controls itself.
- `approval_check(...)` must verify an independently authenticated, tenant-bound, unexpired human approval for the exact Skill version and input digest.
- `audit_append(event)` must durably append to the host's trusted audit/evidence system. Production deployments should bind this to a transactionally durable audit adapter.

## Deliberate restrictions

- Production execution is blocked in v0.1.0.
- Only `approved_for_testing` and `request_response` Skills can execute.
- Missing sandbox, approval, registry or package adapters fail closed.
- No automatic external side effects are authorised by this runtime.
- The package verifier does not scan malware, verify publisher identity, attest licences, or certify safety.
- Unit tests use fake adapters. No live sandbox, database, deployment, penetration test, or production security review is claimed.
- A Skill manifest is declarative metadata, not proof that its code is safe or its publisher is trusted.


## Secure Sandbox Broker integration

The Runtime can be wired directly to the AXIS Secure Sandbox Broker by passing
`sandbox_broker=broker` to `SkillExecutionEngine`. The broker's `execute`
method becomes the sole dispatch path. Do not also pass `sandbox_execute`;
the constructor rejects dual adapters.

The broker requires an independently configured backend, atomic durable job
store, and durable audit adapter. Its unit-test fakes demonstrate interface
composition only. A successful fake-backend test is not evidence of OS-level
isolation or production security. Keep execution disabled until the real
container/VM backend and supporting services are independently reviewed.
