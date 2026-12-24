# AXIS Maintenance History Record Linking

Version 0.1.0 — Draft executable reference Skill; internal engineering evaluation only.

## Purpose

Links supplied maintenance records to one target asset using exact equality of caller-supplied asset references. Linked records are sorted by service date and record reference. Records for other references are excluded and explained. Decreasing odometer values within the same declared unit are flagged for human review.

## Run

```bash
python -m unittest discover -s tests -v
```

Python standard library only. Entrypoint: `src/skill.py:run(payload)`.

## Boundaries

- No VIN decoding, fuzzy matching, identity resolution or external lookups.
- Caller-supplied asset references, records, dates, odometer readings and sources are not authenticated.
- No inference that the returned history is complete or authoritative.
- No warranty entitlement, diagnosis, statutory inspection, compliance, safety or roadworthiness determination.
- Human review is required before operational use.

All tests use synthetic fixtures. Passing CI is not production approval, legal clearance or security certification.
