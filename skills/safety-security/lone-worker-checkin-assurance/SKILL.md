# Lone Worker Check-in Assurance

- Skill ID: `axis.safety_security.lone-worker-checkin-assurance`
- Domain: Safety & Security Intelligence
- Status: Proposed first-party baseline; review required.

## Purpose
review voluntary check-in events using pseudonymous references without continuous location tracking.

## Controls
Read-only evidence prioritisation; qualified human review is mandatory. No remote control, dispatch, evacuation, fire suppression control, biometric identification, covert surveillance or continuous location tracking. Tenant-scoped, network-disabled, no third-party dependencies. Evidence references are not proof of authenticity.

## Tests
`python -m unittest discover -s skills/safety-security/lone-worker-checkin-assurance/tests -v`
