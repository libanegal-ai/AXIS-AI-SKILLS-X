# AXIS Road Traffic Data Quality & Anomaly Detection v0.1.0

Clean-room first-party Skill for structural quality review of aggregate traffic observations.

## Checks
- Required references and timezone-aware, positive observation windows.
- Non-negative aggregate vehicle counts and bounded input size (500 records).
- Duplicate observation keys, overlapping windows and zero-count review flags.
- Deterministic SHA-256 digest of the supplied aggregate record set.

Flags are review prompts only. A zero count is not proof of sensor failure; overlap is not proof of invalid source data.

## Exclusions
No vehicle/person/device identification, plate or face recognition, raw camera/video, individual trajectories, live feeds, congestion/safety determination, traffic signal control, routing or enforcement.

Caller data is not independently authenticated. Host must enforce purpose limitation, privacy, tenant isolation, access and retention controls. Synthetic test fixtures only; draft/test status.

## Tests
```sh
python -m unittest discover -s tests -v
```
