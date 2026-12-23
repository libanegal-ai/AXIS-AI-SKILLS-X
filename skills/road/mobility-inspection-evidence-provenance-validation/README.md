# AXIS Mobility Inspection Evidence & Provenance Validation

**Skill ID:** `axis.mobility.inspection-evidence-provenance-validation`  
**Version:** `0.1.0`  
**Lifecycle:** Draft  
**Initial scope:** Road and electric mobility

## Purpose
Review whether submitted inspection-evidence records contain expected provenance metadata and whether visible fields are syntactically or internally consistent. This supports traceable record handling and human review.

## Critical boundary
This Skill does **not** authenticate evidence. It does not prove origin, identity, custody, integrity, accuracy, completeness, admissibility, or non-tampering. A supplied hash is not recomputed. A signature or certificate is not cryptographically validated.

## Metadata fields considered
Evidence reference, evidence type, source organisation or submitter claim, author role, capture/event timestamp, timezone text, submission timestamp, transfer/custody events, file name, media type, declared byte size, declared digest algorithm and digest text, and related inspection reference.

## Package contents
- `SKILL.md` — behaviour and safety boundaries
- `manifest.json` — AXIS Universal Skill Manifest
- `schemas/` — input and output JSON Schemas
- `tests/test-cases.yaml` — proposed test catalogue; not evidence of execution
- `docs/limitations.md` — scope and limitations
- `docs/permissions.md` — rights and data-use requirements
- `examples/safe-example.md` — synthetic illustration

## Review statuses
`present`, `missing`, `format_issue`, `inconsistent`, `not_assessed`.

These statuses describe metadata review only. They are not evidence-trust ratings or authenticity verdicts.

## Validation status
Draft specification only. The presence of schemas and test cases does not establish runtime compatibility, test execution, cryptographic verification, security, legal admissibility, or production readiness.

## Rights
See [LICENSE](LICENSE) and [docs/permissions.md](docs/permissions.md). No third-party assets or datasets are bundled.
