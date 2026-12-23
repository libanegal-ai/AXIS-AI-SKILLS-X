# Safe example (illustrative only)

## Supplied records
- Asset reference ID: `ASSET-DEMO-01`
- Identifier type: `caller_asset_id`
- Identifier value: `DEMO-VEHICLE-01`
- Service record ID: `SRV-DEMO-14`
- Record source reference: `WORKSHOP-EXPORT-REF-14`
- Record identifier type: `caller_asset_id`
- Record identifier value: `DEMO-VEHICLE-01`
- Record date: `2026-10-10T10:00:00Z`
- Work description as supplied: “Routine service recorded by submitting source.”

## Expected handling
The Skill may return `linked_by_exact_identifier` with match basis `exact_identifier_value_and_type`. It preserves the source reference and supplied description. It sets `authenticityAssessed` to false.

## What the result does not mean
It does not prove the vehicle's identity, that the workshop exists, that the service took place, that the work was complete or correct, or that the vehicle is safe or roadworthy.

All identifiers and descriptions above are fictional.
