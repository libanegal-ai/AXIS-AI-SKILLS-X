# Synthetic Example

All values below are invented and non-operational.

## Input concept
```json
{
  "request_id": "demo-fnd002-01",
  "domain": "road_electric_mobility",
  "asset_records": [
    {
      "axis_asset_id": "ax-demo-asset-001",
      "asset_type": "synthetic_vehicle",
      "manufacturer": "Example Manufacturer",
      "model": "Example Model",
      "identifiers": [
        {
          "namespace": "demo.fleet-id",
          "value": "FLEET-0001",
          "issuer": "Example Fleet",
          "evidence_reference": "synthetic://evidence/fleet-0001",
          "asserted_at": "2026-12-23T08:00:00Z",
          "declared_verification": "source_asserted"
        }
      ],
      "source": {
        "source_type": "system_export",
        "source_reference": "synthetic://source/export-01"
      }
    }
  ]
}
```

## Expected interpretation
- The caller-supplied AXIS asset ID is retained.
- The identifier is recorded in its declared namespace.
- Issuer and evidence reference are preserved as assertions.
- The Skill does not contact a registry or authenticate the identifier.
- Overall verification remains `not_independently_verified`.
