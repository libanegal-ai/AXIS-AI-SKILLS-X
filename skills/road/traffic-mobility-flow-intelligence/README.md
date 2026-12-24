# AXIS Road Traffic & Mobility Flow Intelligence v0.1.0

Clean-room, first-party Skill for analysing aggregate road traffic observations.

## Capabilities
- Validates a road-segment reference, jurisdiction, source and timezone-aware observation window.
- Accepts aggregate vehicle counts and optional mean speed.
- Calculates an aggregate vehicles-per-minute rate.
- Rejects individual identifiers and personal tracking fields.
- Produces a deterministic source-record SHA-256 digest and requires human review.

## Boundaries
Aggregate caller-supplied data only. No camera/video ingestion, automatic vehicle recognition, plate reading, person tracking, device tracking, live feed, signal control, enforcement, routing command or public instruction. No generic congestion thresholds or capacity conclusions are asserted. Source authenticity and aggregation method are not independently verified.

Host must enforce purpose limitation, privacy safeguards, tenant isolation, access controls and retention. Synthetic fixtures only. Draft/test-only; not operational traffic control or production approval.

## Tests
```sh
python -m unittest discover -s tests -v
```
