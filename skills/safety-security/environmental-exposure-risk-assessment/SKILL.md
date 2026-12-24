# Environmental Exposure Risk Assessment

- Skill ID: `axis.safety_security.environmental-exposure-risk-assessment`
- Domain: Safety & Security Intelligence
- Status: Proposed first-party baseline; review required.

## Purpose
prioritise recorded environmental exposure observations for qualified review.

## Controls
Read-only evidence prioritisation; qualified human review is mandatory. No remote control, dispatch, evacuation command, machinery actuation, permit approval, access grant/deny or autonomous enforcement. Tenant-scoped, network-disabled, no third-party dependencies. Evidence references are not proof of authenticity.

## Tests
`python -m unittest discover -s skills/safety-security/environmental-exposure-risk-assessment/tests -v`
