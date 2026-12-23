# Safe illustrative example

This example uses invented statements solely to demonstrate neutral comparison output. It is not an inspection, diagnosis, safety assessment, or maintenance instruction.

## Supplied statements

- Source `RPT-A`, statement `A-01`: “Recorded odometer value: 12,400 km.”
- Source `RPT-B`, statement `B-07`: “Recorded odometer value: 12,400 km.”

Assume for this illustration only that both records explicitly identify the same asset, the same field, and comparable recording context.

## Illustrative result

```json
{
  "comparison_id": "CMP-01",
  "classification": "consistent_as_supplied",
  "source_refs": [
    {
      "source_id": "RPT-A",
      "statement_id": "A-01",
      "verbatim_text": "Recorded odometer value: 12,400 km."
    },
    {
      "source_id": "RPT-B",
      "statement_id": "B-07",
      "verbatim_text": "Recorded odometer value: 12,400 km."
    }
  ],
  "rationale": "The two supplied statements report the same displayed value for the requested field under the comparability assumptions stated in this example. This does not verify either record or the underlying odometer.",
  "comparability_gaps": [],
  "review_questions": [
    "Can a qualified reviewer confirm that both records refer to the same asset and recording context?"
  ],
  "human_review_required": true
}
```

## Interpretation boundary
The classification means only that the supplied text is consistent on the requested field. It does not establish accuracy, authenticity, physical condition, safety, roadworthiness, or compliance.
