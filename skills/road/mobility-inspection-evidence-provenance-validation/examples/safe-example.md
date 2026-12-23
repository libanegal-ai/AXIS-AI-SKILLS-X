# Synthetic safe example

This example is fictional. It illustrates metadata review only and does not authenticate an evidence file.

## Input

```json
{
  "inspectionReference": "SYNTHETIC-INSPECTION-007",
  "domainContext": "road_electric_mobility",
  "evidenceRecords": [
    {
      "evidenceId": "SYNTHETIC-EV-IMG-01",
      "evidenceType": "image_reference",
      "sourceOrganisationClaim": "Example Workshop",
      "submitterClaim": "staff-role-17",
      "authorRoleClaim": "inspection technician",
      "eventTimestamp": "2026-12-20T10:15:00+00:00",
      "timezoneText": "UTC",
      "submittedAt": "2026-12-20T10:20:00+00:00",
      "sourceReference": "synthetic://record/EV-IMG-01",
      "fileMetadata": {
        "fileName": "synthetic-inspection-image.jpg",
        "mediaType": "image/jpeg",
        "declaredByteSize": 123456,
        "digestAlgorithm": "SHA-256",
        "digestText": "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"
      },
      "custodyEvents": [
        {
          "eventDescription": "Submitted to example inspection record",
          "actorClaim": "staff-role-17",
          "eventTimestamp": "2026-12-20T10:20:00+00:00",
          "recordReference": "synthetic://custody/event/01"
        }
      ],
      "relatedInspectionReference": "SYNTHETIC-INSPECTION-007"
    }
  ]
}
```

## Illustrative output

```json
{
  "skillId": "axis.mobility.inspection-evidence-provenance-validation",
  "skillVersion": "0.1.0",
  "inspectionReference": "SYNTHETIC-INSPECTION-007",
  "evidenceReviews": [
    {
      "evidenceId": "SYNTHETIC-EV-IMG-01",
      "checks": [
        {
          "field": "evidenceId",
          "status": "present",
          "rule": "Evidence identifier is required.",
          "explanation": "An evidence identifier was supplied.",
          "sourceValue": "SYNTHETIC-EV-IMG-01"
        },
        {
          "field": "eventTimestamp",
          "status": "present",
          "rule": "Record the event timestamp as supplied.",
          "explanation": "A timestamp with an explicit UTC offset was supplied; its truth has not been independently established.",
          "sourceValue": "2026-12-20T10:15:00+00:00"
        },
        {
          "field": "fileMetadata.digestText",
          "status": "present",
          "rule": "Record digest metadata without claiming cryptographic verification.",
          "explanation": "Algorithm label and digest text are present. No file bytes were accessed and no digest was recomputed.",
          "sourceValue": "SHA-256 digest text supplied"
        }
      ],
      "unresolvedIssues": [
        "Submitter identity and authority are not verified.",
        "Underlying image bytes were not accessed.",
        "Digest was not recomputed or compared.",
        "Custody claims are submitter-provided and not independently corroborated."
      ],
      "humanReviewRequired": true
    }
  ],
  "humanReviewRequired": true,
  "disclaimer": "Metadata review only. This output does not authenticate evidence or prove origin, identity, custody, integrity, accuracy, completeness, admissibility, or non-tampering. No cryptographic hash or signature verification is performed."
}
```

## Interpretation
The output records that selected metadata fields were supplied. It does not prove that the named workshop, submitter, image, timestamps, custody event, or digest are genuine. It does not prove the image is unchanged or that the inspection occurred.
