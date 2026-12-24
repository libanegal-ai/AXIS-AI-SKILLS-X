# Security Incident Evidence Triage

- Skill ID: `axis.safety_security.security-incident-evidence-triage`
- Domain: Safety & Security Intelligence
- Status: Proposed first-party baseline; review required.

## Purpose
organise authorised incident evidence and recommend accountable human review.

## Controls
Read-only evidence prioritisation; qualified human review is mandatory. No remote control, dispatch, evacuation, access grant/deny, suppression control, biometric identification or covert surveillance. Tenant-scoped, network-disabled, no third-party dependencies. Evidence references are not proof of authenticity.

## Tests
`python -m unittest discover -s skills/safety-security/security-incident-evidence-triage/tests -v`
