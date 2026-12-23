# AXIS Skills Policy-to-Runtime Pipeline v0.1.0

This composition layer wires the tenant-scoped Skill registry manifest, Permissions/Policy Engine and Skills Runtime into a single ordered test-execution path.

## Enforced sequence

1. Resolve the Skill version from a trusted tenant-scoped registry adapter.
2. Require exact tenant, Skill ID/version and approved_for_testing lifecycle.
3. Validate the registered manifest and derive requested scopes and data classes directly from it. Callers cannot supply weaker requirements.
4. Ask SkillPolicyEngine to evaluate tenant policy, authenticated permissions, data boundaries, MFA, authentication age, budget, per-call cost, usage quota and any required human approval.
5. Only after an allow decision, invoke Skills Runtime, which independently rechecks identity, permissions, lifecycle, manifest/package integrity and risk approval before external sandbox delegation.

## Construction

The host injects a trusted registry_get adapter, canonical SkillManifestValidator, SkillPolicyEngine and SkillExecutionEngine. The runtime continues to require its own registry/package/sandbox/audit adapters. Registry records must be immutable by Skill version so the preflight policy manifest and runtime manifest cannot diverge; the runtime independently checks package and manifest digests.

## Important limitations

- This is a composition layer, not a deployed HTTP endpoint or production execution service.
- Runtime remains test-environment-only and still requires a separately reviewed external sandbox adapter.
- Usage counters are read by the policy engine; this pipeline does not atomically reserve quota or settle actual charges. Concurrent budget enforcement requires a transactional reservation/settlement service.
- Approval capture and identity authentication remain trusted host responsibilities.
- Unit tests use fake adapters and prove call ordering/deny-before-dispatch only. No live registry, database, sandbox, billing, concurrency, security or production integration is claimed.
