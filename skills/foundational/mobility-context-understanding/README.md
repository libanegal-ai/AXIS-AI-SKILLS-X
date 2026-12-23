# FND-003 — AXIS Mobility Context Understanding

A proposed deterministic, read-only Skill for structuring supplied context across mobility domains.

## Behaviour
- Groups supplied items by context category.
- Preserves original values, source references and assertion status.
- Identifies absent recommended context categories.
- Does not turn missing information into negative facts.
- Flags incomplete or safety-critical context for human review.
- Performs no network access, persistence or external actions.

## Package
- `SKILL.md`: operating contract.
- `manifest.json`: AXIS manifest.
- `schemas/`: JSON Schema 2020-12 input/output contracts.
- `src/context.py`: standard-library deterministic implementation.
- `tests/test_context.py`: executable unit tests.
- `tests/test-cases.yaml`: acceptance catalogue.
- `docs/`: limitations and permissions.
- `examples/safe-example.md`: synthetic example.

## Run
Python 3.10+:

```bash
python -m unittest discover -s tests -v
```

The host must enforce authentication, authorisation, tenant isolation, schema validation and data retention. Test definitions and source files do not constitute execution evidence.

## Status
Draft 0.1.0. No production deployment, CI execution, independent security review, domain validation or commercial licence approval is claimed.
