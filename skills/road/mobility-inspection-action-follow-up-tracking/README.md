# AXIS Mobility Inspection Action & Follow-up Tracking

Administrative task tracking for road and electric mobility inspection follow-ups.

## Package contents
- `SKILL.md`: behaviour, boundaries and workflow contract
- `manifest.json`: AXIS Universal Skill Manifest v1.0.0
- `schemas/`: input and output JSON Schemas
- `tests/test-cases.yaml`: proposed acceptance scenarios
- `docs/`: limitations and permissions
- `examples/`: safe illustrative payload

## Intended flow
1. Receive caller-supplied inspection finding and proposed follow-up wording.
2. Preserve the source reference and create a draft task.
3. Advance only on explicit human approval/status data supplied by an authorised upstream process.
4. Record assignee and due date only when supplied.
5. Record completion only with explicit human confirmation metadata.
6. Return a structured record for the caller to store or display.

## Important
This package does not itself authenticate users, assign work, send alerts, create tickets, evaluate evidence, authorise repairs, or determine safety/fitness for service. The test catalogue is not an executed test report. No commercial licence is granted by the placeholder licence notice.
