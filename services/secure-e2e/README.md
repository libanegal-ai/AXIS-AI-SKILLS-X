# AXIS Secure E2E Gateway v1.0

Wraps every one of the ten actual Foundational Skill callables with the existing SecureSkillRuntime before running the Foundational 10 workflow.

## Contract

The trusted host supplies:
- Authenticated `ExecutionContext` from its identity middleware.
- Exact Skill descriptors and input/output JSON Schema contracts.
- The ten Skill callables.
- A schema validator implementing the required JSON Schema dialect.
- A runtime audit sink.
- An approval authorizer that authenticates the approver and enforces tenant, role, maker-checker and policy rules.
- An approval audit sink that confirms persistence.

Each Skill invocation passes through tenant/actor/request context checks, permission scopes, data-classification grants, lifecycle/licensing policy, schema callbacks, payload bounds and invocation audit.

## Tests

```bash
PYTHONPATH=../secure-runtime/src:../foundational-integration/src:../foundational-e2e/src python -m unittest discover -s tests -p 'test_*.py' -v
```

## Tenant-isolation boundary

This gateway binds each invocation and audit event to the host-provided tenant context. It does not create database row-level security, tenant-specific encryption keys, queue namespaces, cache partitions or object-storage policies. Those must be enforced by the host services and tested independently. Never derive tenant identity from a request body or Skill payload.

## Security boundary

This remains a same-process reference gateway, not a container/process sandbox. The test validator is deliberately a lightweight test double, not a production JSON Schema validator. Production must use independently reviewed identity, policy, schema, durable audit and sandbox infrastructure. Current Skills are draft and unlicensed for commercial use; production remains blocked.
