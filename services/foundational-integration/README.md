# AXIS Foundational 10 Integration Runtime — Reference

A deterministic orchestration reference for running explicitly supplied Foundational Skill handlers in a declared dependency order.

## Capabilities
- Restricts execution to the ten registered Foundational Skill IDs.
- Accepts a host-supplied handler registry and per-step input payloads.
- Enforces unique step IDs and dependencies that refer only to earlier successful steps.
- Skips downstream steps when dependencies fail or are skipped.
- Captures structured outputs and propagates human-review indicators.

## Run tests
With Python 3.10+ from this directory:

```bash
python -m unittest discover -s tests -p 'test_*.py' -v
```

## Boundaries
This is an orchestration primitive, not proof that all ten Skills are compatible, tested, secure or production-ready. The host supplies reviewed adapters for each Skill's own contract. No Skill output is automatically treated as another Skill's input. This runner does not dynamically import code, call networks, persist data, retry, sandbox handlers or execute operational actions. Schema validation, tenant isolation, permissions, audit retention, secrets management, monitoring and deployment controls remain host responsibilities.
