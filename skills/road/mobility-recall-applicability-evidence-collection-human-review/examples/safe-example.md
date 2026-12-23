# Safe example (fictional)

## Supplied references
- Request ID: `REQ-DEMO-010`
- Tenant reference: `TENANT-DEMO`
- Asset reference: `ASSET-DEMO-010`
- Notice record ID: `NOTICE-DEMO-010`
- Issuer reference: `ISSUER-DEMO`
- Source reference: `SOURCE-DEMO`

## Evidence item
- Evidence reference: `EVIDENCE-DEMO-01`
- Type: `vehicle_registration_document`
- Description as supplied: `Fictional registration extract; example make/model/year fields included for schema illustration.`
- Origin description: `Provided by the caller as a sample document reference.`
- Relevant fields as supplied: `make, model, model_year`

## Expected output
The evidence reference and provenance are preserved. Any missing metadata is listed as a neutral observation. The packet may be marked `prepared_for_human_review` only if a reviewer directory reference is supplied.

The flags `applicabilityDeterminationMade`, `authenticityAssessed`, and `safetyAssessmentMade` remain false. No vehicle match or safety conclusion is produced.

All identifiers and content are fictional.
