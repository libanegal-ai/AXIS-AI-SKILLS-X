# Contractor Work Permit Safety

- Skill ID: `axis.safety_security.contractor-work-permit-safety`
- Domain: Safety & Security Intelligence
- Status: Proposed first-party baseline; review required.

## Purpose
review permit-to-work evidence and highlight missing approvals or control evidence.

## Controls
Read-only evidence prioritisation; qualified human review is mandatory. No remote control, dispatch, evacuation command, machinery actuation, permit approval, access grant/deny or autonomous enforcement. Tenant-scoped, network-disabled, no third-party dependencies. Evidence references are not proof of authenticity.

## Tests
`python -m unittest discover -s skills/safety-security/contractor-work-permit-safety/tests -v`
