# FND-002 — AXIS Universal Asset Identity

A proposed, read-only identity-claim structuring Skill for the seven AXIS mobility domains.

## Core behaviour
- Preserves caller-supplied AXIS asset IDs and external identifiers.
- Treats identifiers as namespace-scoped claims, not universal truths.
- Detects duplicate identifiers and cross-asset namespace/value collisions in a request.
- Preserves issuer and evidence provenance.
- Never upgrades source-asserted verification state.
- Does not merge assets or access external registries.

## Package
- `SKILL.md`: operating contract.
- `manifest.json`: canonical AXIS Skill manifest structure.
- `schemas/`: JSON Schema 2020-12 contracts.
- `src/identity.py`: deterministic Python reference implementation.
- `tests/test_identity.py`: executable standard-library tests.
- `tests/test-cases.yaml`: acceptance catalogue.
- `docs/`: limitations and permissions.
- `examples/safe-example.md`: synthetic example.

## Run
Python 3.10+:

```bash
python -m unittest discover -s tests -v
```

The host runtime must validate the input/output JSON Schemas and enforce authentication, authorisation, tenant isolation and retention. This package does not provide those platform services.

## Release status
Draft 0.1.0. No CI execution, independent security review, domain validation, registry integration or production deployment is claimed. Commercial use is not authorised pending rights review.
