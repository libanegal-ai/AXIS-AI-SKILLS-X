# AXIS Secure Skill Runtime v1.0

A fail-closed policy enforcement reference layer for host-injected AXIS Skill functions.

## Scope

- Tenant, actor, request and correlation identifiers are required and validated.
- Skill-required permission scopes and data classifications must be granted.
- Network-enabled Skills are denied by this runtime profile.
- Full JSON Schema validation is mandatory through a host-injected validator.
- Input/output JSON size and nesting limits are enforced.
- Production invocation requires explicit release approval, a published lifecycle state, and commercial-use permission.
- Human-approval-required Skills are blocked until a separate approval workflow has resolved the gate.
- Invocation start/completion/failure events contain payload hashes rather than raw payload data.
- The in-memory audit helper provides a verifiable hash chain and optional HMAC, but is not durable storage.

## Local tests

```bash
python -m unittest discover -s tests -p 'test_*.py' -v
```

## Important security boundary

This module is not an operating-system, container, VM or process sandbox. It invokes a Python callable in the current process. A malicious or compromised handler could access process memory or resources available to the host. Production must execute Skills in a separately isolated worker with restricted filesystem, network egress, CPU, memory and wall-clock limits.

The host must provide:
1. Authentication and authoritative actor identity.
2. Tenant-scoped data access and storage isolation.
3. A conforming JSON Schema 2020-12 validator.
4. A durable, access-controlled audit sink; production requires the sink to confirm persistence.
5. Key management, secret rotation and log access controls.
6. External process/container isolation and resource limits.
7. Independent security review, penetration testing and operational release approval.

No production deployment or security certification is implied. Existing Foundational Skills remain draft and commercial use remains unauthorised; production mode therefore blocks them.
