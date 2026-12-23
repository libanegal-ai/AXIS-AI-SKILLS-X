# AXIS Mobility Maintenance History & Service Record Linking

A reference-linking Skill specification for caller-supplied road and electric mobility maintenance/service records.

## Package
- `SKILL.md`: purpose, behaviour, safety boundaries
- `manifest.json`: AXIS Universal Skill Manifest v1.0.0
- `schemas/`: input and output JSON Schemas
- `tests/test-cases.yaml`: proposed acceptance cases
- `docs/`: limitations and permissions
- `examples/`: safe illustrative example

## Linking model
Only exact caller-supplied identifier type/value pairs and explicit caller-supplied record references may establish a link. No fuzzy matching, identity inference, external lookup, or silent merging is allowed. Ambiguous or conflicting records are kept separate for human review.

## Important
A link is an administrative association, not proof of authenticity, ownership, service completion, maintenance quality, compliance, warranty validity, safety, or roadworthiness. The Skill does not persist or modify records and has no external integrations. Tests are not executed.
