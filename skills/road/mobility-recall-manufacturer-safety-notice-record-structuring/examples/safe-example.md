# Safe example (fictional and illustrative only)

## Caller-supplied notice
- Notice record ID: `NOTICE-DEMO-09`
- Asset reference ID: `ASSET-DEMO-04`
- Issuer reference: `MAKER-REF-DEMO`
- Source reference: `PUBLICATION-REF-DEMO`
- Notice type: `manufacturer_safety_notice`
- Notice identifier as supplied: `DEMO-NOTICE-2026-A`
- Affected make/model as supplied: `Example Motors / Model Z`
- Affected model year as supplied: `2024`
- Component as supplied: `Illustrative steering subassembly`
- Concern text as supplied: `Fictional example notice text for schema demonstration.`
- Issuer action as supplied: `Consult the issuer's official communication for instructions.`
- Notice status as supplied: `open`

## Expected handling
The Skill preserves the supplied text and references, structures the fields and identifies missing data. It sets `applicabilityDeterminationMade`, `authenticityAssessed`, and `safetyAssessmentMade` to false.

## What the result does not mean
It does not establish that a real notice exists, that any actual vehicle is affected, or that any vehicle is safe or unsafe.

All names, identifiers and content are fictional.
