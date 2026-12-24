# AXIS Road Work Zone & Road Closure Intelligence v0.1.0

Clean-room first-party Skill for structured review of caller-supplied work-zone and road-closure records.

## Capabilities
- Validates jurisdiction, source, work type, reported status and timezone-aware dates.
- Accepts optional caller-reported affected-lane count and closure flag.
- Produces a deterministic SHA-256 record digest.
- Marks every result for human review and explicitly reports that live status is unverified.

## Boundaries
No live closure feed, authority authentication, public alerting, navigation/routing, traffic direction, infrastructure control, enforcement or worker/vehicle/person identification. Reported status is not independently verified and is not a legal or operational instruction.

Host must enforce lawful authority, jurisdictional scope, tenant isolation, privacy, access controls and retention. Synthetic fixtures only; draft/test status.

## Tests
```sh
python -m unittest discover -s tests -v
```
