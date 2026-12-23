# AXIS Mobility Inspection Consistency & Contradiction Detection

**Skill ID:** `axis.mobility.inspection-consistency-contradiction-detection`  
**Version:** `0.1.0`  
**Status:** Draft specification  
**Domain:** Road and electric mobility

## What it does
Compares explicitly supplied inspection findings, record excerpts, and maintenance-history statements. It flags apparent inconsistencies and explains what context is missing before a human reviewer considers the material.

## What it does not do
It does not decide which record is true, authenticate evidence, diagnose faults, assess safety or roadworthiness, recommend repairs, determine compliance, or certify an asset.

## Package map
- `SKILL.md` — operating contract and boundaries.
- `manifest.json` — AXIS Universal Skill Manifest.
- `schemas/` — proposed input and output JSON Schemas.
- `tests/test-cases.yaml` — proposed test catalogue; not executed.
- `docs/limitations.md` — limitations and safe-use constraints.
- `docs/permissions.md` — rights and third-party material controls.
- `examples/safe-example.md` — illustrative non-operational example.

## Expected workflow
1. Receive source statements and their supplied identifiers.
2. Check whether the requested fields are explicitly comparable.
3. Compare only comparable values and statements.
4. Return neutral classifications with source references and rationale.
5. Route all results to human review.

## Classification vocabulary
`consistent_as_supplied`, `apparent_contradiction`, `temporal_inconsistency`, `missing_context`, `not_comparable`, `requires_human_review`.

## Validation status
The package is a proposed specification. A list of test cases is not evidence that tests have run. Repository-level structural checks do not establish runtime correctness, security, accuracy, compliance, or production readiness.

## Rights
See [LICENSE](LICENSE) and [permissions](docs/permissions.md). No commercial or redistribution rights are granted until the rights holder approves and documents a suitable licence.
