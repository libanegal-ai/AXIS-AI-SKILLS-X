# AXIS Mobility Recall & Manufacturer Safety Notice Record Structuring

Structures caller-supplied recall and manufacturer safety notice information without verifying notices, determining asset applicability, or assessing safety.

## Package
- `SKILL.md`: behaviour and safety boundaries
- `manifest.json`: AXIS Universal Skill Manifest v1.0.0
- `schemas/`: input and output JSON Schemas
- `tests/test-cases.yaml`: proposed acceptance scenarios
- `docs/`: limitations and permissions
- `examples/`: fictional safe example

## Intended use
Organise notice identifiers, issuer and source references, affected model information, components, concern descriptions, issuer action text, remedies and status as supplied.

## Critical limitation
This Skill is not an official recall lookup or VIN checker. It cannot establish whether a notice applies to a vehicle, whether the notice is genuine/current, or whether a vehicle is safe. For vehicle-specific recall applicability and safety instructions, use the relevant official manufacturer or competent-authority channel and qualified human review. The Skill does not contact external parties.
