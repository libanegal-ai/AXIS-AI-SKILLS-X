# Safe example (illustrative only)

## Supplied record
- Warranty record ID: `WARR-DEMO-02`
- Asset reference: `ASSET-DEMO-01`
- Issuer reference: `ISSUER-REF-DEMO`
- Source reference: `POLICY-DOC-REF-02`
- Coverage start: `2026-01-01`
- Coverage end: `2027-01-01`
- Covered items as supplied: “Selected components, subject to the full policy wording.”
- Exclusions as supplied: “See exclusions section in source document.”
- Recorded terms: “Illustrative warranty wording supplied by caller.”

## Expected handling
The Skill structures the dates and supplied wording, preserves issuer/source references, and reports missing fields. It sets `entitlementDeterminationMade` and `authenticityAssessed` to false.

## What the result does not mean
It does not establish that the warranty is valid or active, that any component is covered, or that a claim will be accepted. It does not authenticate the issuer or policy.

All identifiers and terms above are fictional.
