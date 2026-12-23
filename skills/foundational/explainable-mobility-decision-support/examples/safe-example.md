# FND-010 Safe Example

Synthetic example only. Evidence identifiers are illustrative and are not verified records.

```json
{
  "request_id": "demo-fnd010",
  "assessment_id": "synthetic-battery-review-001",
  "statements": [
    {
      "statement_id": "S1",
      "text": "The supplied inspection record reports a measured capacity of 64 kWh.",
      "class": "INFORMATIONAL",
      "evidence_ids": ["E1"],
      "assumptions": [],
      "uncertainty_notes": []
    },
    {
      "statement_id": "S2",
      "text": "A trend model estimates possible capacity decline.",
      "class": "PREDICTIVE",
      "evidence_ids": ["E2"],
      "assumptions": ["Historical trend may continue."],
      "uncertainty_notes": ["Prediction has not been independently validated."]
    },
    {
      "statement_id": "S3",
      "text": "Obtain qualified review before using this assessment operationally.",
      "class": "RECOMMENDATION",
      "evidence_ids": ["E1", "E2"],
      "assumptions": [],
      "uncertainty_notes": []
    }
  ],
  "evidence": [
    {"evidence_id": "E1", "source_label": "Synthetic inspection record", "status": "available"},
    {"evidence_id": "E2", "source_label": "Synthetic trend result", "status": "unverified"}
  ],
  "rationale": [
    {
      "rationale_id": "R1",
      "text": "The reported measurement is linked to the supplied inspection record.",
      "supports_statement_ids": ["S1"],
      "evidence_ids": ["E1"]
    }
  ],
  "conflict_groups": []
}
```

Expected: the informational statement, prediction and recommendation remain separate; unverified evidence is visible as uncertainty; the Skill does not approve the assessment.
