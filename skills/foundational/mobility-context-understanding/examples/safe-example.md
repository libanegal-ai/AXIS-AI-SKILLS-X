# Synthetic Example

All data below is invented.

## Input concept
```json
{
  "request_id": "demo-fnd003-01",
  "domain": "road_electric_mobility",
  "declared_use": "informational",
  "context_items": [
    {
      "category": "asset",
      "key": "asset_reference",
      "value": "synthetic-asset-001",
      "source_reference": "synthetic://source/asset-1",
      "assertion_status": "system_reported"
    },
    {
      "category": "operational",
      "key": "reported_state",
      "value": "parked",
      "source_reference": "synthetic://source/state-1",
      "assertion_status": "user_reported"
    }
  ],
  "required_categories": ["asset", "operational", "temporal", "evidence"]
}
```

## Expected interpretation
- Asset and operational items are grouped and retained as source assertions.
- Temporal and evidence categories are reported as missing.
- Missing temporal context does not mean the event has no time.
- No live location, vehicle state or external fact is inferred.
- Overall verification remains `not_independently_verified`.
