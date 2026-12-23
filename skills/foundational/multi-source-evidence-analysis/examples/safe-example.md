# Synthetic Example

All records below are invented and are not evidence about a real asset.

## Input concept
```json
{
  "request_id": "demo-fnd004-01",
  "declared_use": "informational",
  "evidence_records": [
    {
      "record_id": "ev-001",
      "subject_id": "synthetic-asset-001",
      "claim_key": "reported_status",
      "value": "parked",
      "source_reference": "synthetic://fleet/event-1",
      "source_type": "system",
      "assertion_status": "system_reported"
    },
    {
      "record_id": "ev-002",
      "subject_id": "synthetic-asset-001",
      "claim_key": "reported_status",
      "value": "parked",
      "source_reference": "synthetic://operator/note-1",
      "source_type": "human",
      "assertion_status": "user_reported"
    }
  ]
}
```

## Expected interpretation
- Both records belong to the same supplied subject and claim key.
- Their structured values are exactly equal, so the comparison status is `exact_agreement`.
- The result does not authenticate either source or prove that the asset was parked.
- Verification status remains `not_independently_verified`.
