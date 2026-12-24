# Critical Utility Resilience

- Skill ID: `axis.safety_security.critical-utility-resilience`
- Domain: Safety & Security Intelligence
- Status: Proposed first-party baseline; review required.

## Purpose
map documented utility dependencies, outage impacts and resilience evidence.

## Controls
Read-only evidence prioritisation; qualified human review is mandatory. No remote control, dispatch, evacuation, access grant/deny, suppression control, biometric identification or covert surveillance. Tenant-scoped, network-disabled, no third-party dependencies. Evidence references are not proof of authenticity.

## Tests
`python -m unittest discover -s skills/safety-security/critical-utility-resilience/tests -v`
