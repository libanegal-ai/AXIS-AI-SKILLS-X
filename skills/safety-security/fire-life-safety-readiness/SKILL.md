# Fire & Life Safety Readiness

- Skill ID: `axis.safety_security.fire-life-safety-readiness`
- Domain: Safety & Security Intelligence
- Status: Proposed first-party baseline; review required.

## Purpose
review inspection evidence for fire and life-safety readiness without controlling suppression systems.

## Controls
Read-only evidence prioritisation; qualified human review is mandatory. No remote control, dispatch, evacuation, fire suppression control, biometric identification, covert surveillance or continuous location tracking. Tenant-scoped, network-disabled, no third-party dependencies. Evidence references are not proof of authenticity.

## Tests
`python -m unittest discover -s skills/safety-security/fire-life-safety-readiness/tests -v`
