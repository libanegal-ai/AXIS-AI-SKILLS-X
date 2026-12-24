# Physical Access Control Review

- Skill ID: `axis.safety_security.physical-access-control-review`
- Domain: Safety & Security Intelligence
- Status: Proposed first-party baseline; review required.

## Purpose
review authorised access-control events for policy exceptions without biometric identification.

## Controls
Read-only evidence prioritisation; qualified human review is mandatory. No remote control, dispatch, evacuation, access grant/deny, suppression control, biometric identification or covert surveillance. Tenant-scoped, network-disabled, no third-party dependencies. Evidence references are not proof of authenticity.

## Tests
`python -m unittest discover -s skills/safety-security/physical-access-control-review/tests -v`
