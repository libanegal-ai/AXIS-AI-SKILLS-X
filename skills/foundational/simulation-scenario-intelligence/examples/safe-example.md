# Synthetic Example

All values below are invented and have no relationship to a real vehicle, battery, vessel, aircraft, railway or industrial asset.

## Input concept
```json
{
  "request_id": "demo-fnd007-01",
  "metric": "illustrative_monthly_cost",
  "unit": "synthetic_units",
  "baseline_value": 100,
  "declared_use": "informational",
  "scenarios": [
    {
      "scenario_id": "scenario-base",
      "label": "No change",
      "multiplier": 1,
      "additive_delta": 0,
      "assumptions": ["Illustrative baseline retained."]
    },
    {
      "scenario_id": "scenario-alt",
      "label": "Illustrative 10 percent reduction plus 5 units",
      "multiplier": 0.9,
      "additive_delta": 5,
      "assumptions": ["Multiplier 0.9 is hypothetical.", "Additive delta is hypothetical."]
    }
  ]
}
```

## Expected interpretation
- Baseline scenario result is 100 synthetic units.
- Alternative scenario result is 95 synthetic units.
- Difference is -5 synthetic units (-5 percent).
- These are arithmetic outputs conditional on invented assumptions, not predictions or operational evidence.
