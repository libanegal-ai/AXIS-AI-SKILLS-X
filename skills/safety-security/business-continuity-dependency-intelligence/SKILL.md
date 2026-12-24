# Business Continuity Dependency Intelligence

- Skill ID: `axis.safety_security.business-continuity-dependency-intelligence`
- Domain: Safety & Security Intelligence
- Status: Proposed first-party baseline; review required.

## Purpose
map critical service dependencies and documented continuity gaps.

## Controls
Read-only evidence prioritisation; qualified human review is mandatory. No remote control, dispatch, evacuation command, machinery actuation, permit approval, access grant/deny or autonomous enforcement. Tenant-scoped, network-disabled, no third-party dependencies. Evidence references are not proof of authenticity.

## Tests
`python -m unittest discover -s skills/safety-security/business-continuity-dependency-intelligence/tests -v`
