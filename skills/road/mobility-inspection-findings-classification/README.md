# AXIS Mobility Inspection Findings Classification

**Skill ID:** `axis.mobility.inspection-findings-classification`  
**Version:** `0.1.0`  
**Lifecycle:** Draft  
**Initial scope:** Road and electric mobility

## What it does
Organises user-supplied inspection statements into neutral categories while preserving the exact source wording and provenance. It helps structure inspection records for subsequent human review.

## What it does not do
It does not diagnose faults, infer causes, assign severity or risk scores, assess roadworthiness, issue repair instructions, decide legal compliance, certify an asset, or control equipment.

## Package contents
- `SKILL.md` — behaviour and safety boundaries
- `manifest.json` — AXIS Universal Skill Manifest
- `schemas/` — input and output JSON Schemas
- `tests/test-cases.yaml` — proposed test catalogue; not evidence of execution
- `docs/limitations.md` — scope and limitations
- `docs/permissions.md` — rights and data-use requirements
- `examples/safe-example.md` — synthetic illustration

## Classification labels
`observation`, `measurement_reported`, `document_gap`, `condition_concern`, `contradiction`, `requires_human_review`.

These labels are descriptive only and must not be treated as severity levels or safety conclusions.

## Review requirement
A qualified human must review the original evidence before any maintenance, safety, operational, insurance, legal, or compliance decision.

## Validation status
Package files are a proposed specification. The presence of schemas and test cases does not establish runtime compatibility, test execution, security, regulatory compliance, or production readiness.

## Rights
See [LICENSE](LICENSE) and [docs/permissions.md](docs/permissions.md). No third-party assets or datasets are bundled.
