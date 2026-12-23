# FND-009 Safe Example

Synthetic offline example only. No real endpoint or third-party contract is used.

```json
{
  "request_id": "demo-fnd009",
  "source_contract": {
    "system_id": "demo-fleet",
    "contract_id": "asset-v1",
    "version": "1.0",
    "supported_versions": ["1.0"],
    "fields": [
      {"name": "asset_ref", "type": "string", "required": true},
      {"name": "capacity", "type": "number", "required": false}
    ]
  },
  "target_contract": {
    "system_id": "demo-axis",
    "contract_id": "mobility-asset-v2",
    "version": "2.0",
    "supported_versions": ["2.0"],
    "fields": [
      {"name": "asset_id", "type": "string", "required": true},
      {"name": "energy_capacity", "type": "number", "required": false}
    ]
  },
  "field_map": [
    {"source_field": "asset_ref", "target_field": "asset_id"},
    {"source_field": "capacity", "target_field": "energy_capacity"}
  ],
  "record": {"asset_ref": "SYN-AX-001", "capacity": 64.5}
}
```

Expected: an in-memory mapped record. This does not contact either system or prove interoperability.
