# AXIS Road Parking Management Intelligence v0.1.0

Clean-room, first-party Skill for structuring parking-facility metadata and caller-supplied capacity/occupancy counts.

## Functions
- Validates facility, operator, jurisdiction and source references.
- Validates total and occupied space counts.
- Derives an availability estimate only for facilities marked open.
- Marks the result as non-live and requires human review.
- Produces a SHA-256 digest of the submitted record.

## Boundaries
No live occupancy detection, sensor/camera/barrier integration, booking, payment, pricing, access control, ticketing, enforcement, penalties or vehicle identification. The output is not a live vacancy feed and must not be used as a guaranteed space reservation. Caller-supplied references and counts are not independently authenticated. Tenant isolation is a host-runtime responsibility.

## Tests
```sh
python -m unittest discover -s tests -v
```
Synthetic fixtures only. Draft/test-only; not production approval or legal clearance.
