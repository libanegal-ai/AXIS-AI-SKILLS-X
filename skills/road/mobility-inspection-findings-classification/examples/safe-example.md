# Synthetic safe example

This example is fictional and contains no real asset or customer information.

## Input

```json
{
  "domainContext": "road_electric_mobility",
  "inspectionReference": "SYNTHETIC-INSPECTION-001",
  "findings": [
    {
      "findingId": "F-01",
      "sourceText": "Inspector observed a scratch on the left body panel.",
      "sourceReference": "Synthetic note A"
    },
    {
      "findingId": "F-02",
      "sourceText": "No service record was included in the supplied document pack.",
      "sourceReference": "Synthetic note B"
    }
  ]
}
```

## Illustrative output

```json
{
  "skillId": "axis.mobility.inspection-findings-classification",
  "skillVersion": "0.1.0",
  "results": [
    {
      "findingId": "F-01",
      "sourceText": "Inspector observed a scratch on the left body panel.",
      "primaryCategory": "observation",
      "rationale": "The statement describes a visual observation.",
      "supportingText": "observed a scratch",
      "sourceReference": "Synthetic note A",
      "uncertainty": "The text does not establish cause, extent, or significance.",
      "humanReviewRequired": true
    },
    {
      "findingId": "F-02",
      "sourceText": "No service record was included in the supplied document pack.",
      "primaryCategory": "document_gap",
      "rationale": "The statement explicitly reports that a record was absent from the supplied pack.",
      "supportingText": "No service record was included",
      "sourceReference": "Synthetic note B",
      "uncertainty": "This does not establish whether a service record exists elsewhere.",
      "humanReviewRequired": true
    }
  ],
  "humanReviewRequired": true,
  "disclaimer": "Descriptive text classification only. This output is not a diagnosis, severity or risk assessment, safety or roadworthiness determination, repair instruction, legal or compliance decision, or certification."
}
```

## Interpretation
The example shows text organisation only. It does not verify the scratch, establish that a service record does not exist, assess asset condition, or support a roadworthiness decision.
