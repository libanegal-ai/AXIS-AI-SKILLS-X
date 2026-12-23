# AX-BAT-09 — Battery Compatibility & Configuration Assessment
Implementation report v0.1.0  
Date: 23 December 2026  
Status: Draft reference implementation; CI verification pending.

## Implemented
- Requirement-by-requirement comparison of caller-supplied battery/application attributes.
- Source reference required for each requirement.
- Equality, minimum, maximum and one-of comparisons.
- Explicit mismatch and missing-evidence outcomes.
- Numeric validation and operating voltage range consistency checks.
- Output always requires human review, marks evidence unverified and denies installation authorisation.

## Validation
Workflow: `.github/workflows/battery-compatibility-conformance.yml`. Suite contains 12 unit tests; verify CI before treating tests as passed.

## Limitations
A match only means supplied fields matched supplied requirements. No certification, safe-operation determination, physical fit validation, installation approval, OEM specification inference, live integration, persistence or device control.

## Rights
Synthetic example only. Use authorised technical specifications. No commercial-use permission is granted.
