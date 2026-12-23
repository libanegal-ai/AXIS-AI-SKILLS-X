# Synthetic Example

All values and references below are invented and are not operational battery, vehicle or asset data.

## Input concept
```json
{
  "request_id": "demo-fnd006-01",
  "entity_id": "synthetic-asset-01",
  "metric": "illustrative_usage_index",
  "unit": "index",
  "forecast_steps": 2,
  "declared_use": "informational",
  "observations": [
    {"observation_id":"o1","timestamp":"2026-12-01T00:00:00Z","value":10,"source_reference":"synthetic://demo/1","quality_status":"checked"},
    {"observation_id":"o2","timestamp":"2026-12-02T00:00:00Z","value":12,"source_reference":"synthetic://demo/2","quality_status":"checked"},
    {"observation_id":"o3","timestamp":"2026-12-03T00:00:00Z","value":14,"source_reference":"synthetic://demo/3","quality_status":"checked"}
  ]
}
```

## Expected interpretation
- The reference implementation fits a simple linear trend over the three supplied points.
- The two future values are exploratory extrapolations by observation step.
- The in-sample MAE is descriptive, not a calibrated uncertainty interval.
- This result is not a validated model, operational recommendation or safety determination.
