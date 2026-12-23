# AXIS Foundational 10 End-to-End Integration v1.0

This service composes the ten existing Foundational Skill functions into one bounded, sequential mobility evidence workflow.

## Execution boundary

The host must inject a mapping of the ten registered Skill IDs to their callable functions. The service does not dynamically load code or access networks. The Skill code remains in its own package and is not copied into this service.

## Local test command

From this directory, with the Foundational Integration Runtime and all ten Skill source directories available in the repository:

```bash
PYTHONPATH=../foundational-integration/src python -m unittest discover -s tests -p 'test_*.py' -v
```

The test module adds the ten package source directories to its import path and calls the actual Skill functions.

## Workflow stages

1. Mobility data interpretation.
2. Universal asset identity structuring.
3. Mobility context structuring.
4. Multi-source evidence comparison.
5. Mobility event timeline reasoning.
6. Exploratory predictive intelligence.
7. Arithmetic scenario comparison.
8. Human approval and escalation processing.
9. Explicit source-to-target contract mapping.
10. Explainable trace of the nine prior Skill execution results.

## Human approval gate

A caller-supplied `approve` or `reject` decision is not trusted by this service. Such decisions require a host-provided `approval_authorizer` callback to return exactly `True`. The host callback must authenticate the actor, enforce tenant and role policy, and produce durable audit evidence. The reference service does not do those things.

## Important limitations

- This is a deterministic reference workflow, not a deployed service.
- It does not validate the complete JSON Schema 2020-12 contracts at runtime.
- It does not provide sandboxing, authentication, tenant isolation, durable audit, retries, secrets management, live system connectivity or production observability.
- Evidence is explicitly marked unverified; a sequence of successful function calls does not verify the underlying asset, data or safety condition.
- FND-006 remains an exploratory unvalidated OLS projection; FND-007 is arithmetic scenario comparison, not a physical simulator or digital twin.
- Human review remains mandatory where indicated by Skills or host policy.
- Commercial use remains restricted by each Skill's current licence manifest.

This package is an engineering integration prototype only. Independent security review, domain validation, legal/licensing clearance and release approval remain separate gates.
