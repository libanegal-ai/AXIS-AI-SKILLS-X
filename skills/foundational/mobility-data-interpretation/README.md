# FND-001 — AXIS Mobility Data Interpretation

A proposed foundational package for bounded, read-only interpretation of mobility records.

## What it does
- Validates the request envelope and record structure.
- Checks declared provenance, timestamps, units and duplicate identifiers.
- Flags missing metadata and directly detectable same-field conflicts.
- Preserves original values and source references.
- Produces a machine-readable result with explicit uncertainty.

## What it does not do
It does not authenticate sources, query external systems, infer missing facts, perform domain-specific engineering analysis, establish compliance, make safety decisions or control assets.

## Package layout
- `SKILL.md`: operating contract.
- `manifest.json`: AXIS Universal Skill Manifest v1.0.0.
- `schemas/`: JSON Schema 2020-12 input/output contracts.
- `src/interpret.py`: deterministic standard-library implementation.
- `tests/test-cases.yaml`: planned/defined acceptance catalogue.
- `tests/test_interpreter.py`: executable Python unit tests.
- `docs/`: limitations and permission boundary.
- `examples/`: synthetic example only.

## Run locally
Requires Python 3.10 or later. From this directory:

```bash
python -m unittest discover -s tests -v
```

The tests use Python's standard library. JSON Schema validation is an integration responsibility of the calling runtime; no third-party validator is bundled.

## Invoke the reference function
Import `interpret` from `src/interpret.py` or run it through an approved wrapper. The function accepts a Python mapping and returns a mapping. It does not read files, access a network or persist data.

## Release status
Draft 0.1.0. No CI run, independent security review, domain validation or production deployment is claimed. Commercial use is not authorised pending rights review. See `LICENSE`.
