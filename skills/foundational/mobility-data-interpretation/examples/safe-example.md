# Synthetic Example

This example uses invented, non-operational values solely to illustrate the request/response contract.

## Input
```json
{
  "request_id": "demo-001",
  "domain": "road_electric_mobility",
  "reference_time": "2026-12-23T10:00:00Z",
  "stale_after_seconds": 86400,
  "records": [
    {
      "record_id": "synthetic-record-01",
      "observed_at": "2026-12-23T09:30:00Z",
      "fields": {
        "odometer": { "value": 12000, "unit": "km" },
        "record_state": { "value": "inspection_note" }
      },
      "source": {
        "source_type": "inspection_record",
        "source_reference": "synthetic://inspection/01"
      }
    }
  ]
}
```

## Expected interpretation
- One record is accepted by the deterministic function.
- Field values and the synthetic source reference are preserved.
- No source authentication or asset-condition conclusion is made.
- Verification status remains `not_independently_verified`.

The example is not a real inspection record and must not be used as an operational dataset.
