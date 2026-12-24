# Human Safety Hazard Intake & Triage

- Skill ID: `axis.safety_security.human-safety-hazard-intake-triage`
- Domain: Safety & Security Intelligence
- Status: Proposed first-party baseline; domain review and validation required.

## Purpose
Triage reports of potential harm and prioritize evidence for a qualified responder.

## Safety boundary
This Skill only organises authorised evidence and prioritises supplied observations. It never operates physical controls, issues access decisions, dispatches responders, commands evacuation, controls fire suppression, disables alarms, overrides interlocks or autonomously enforces policy. All outputs are informational and require qualified human review.

## Privacy and security
- Tenant-scoped input; pseudonymous subject references only.
- No biometrics, face recognition, covert monitoring, direct personal identifiers or continuous worker tracking.
- No network access; no third-party dependencies.
- Evidence references are traceability pointers, not proof of authenticity.
- Critical findings must be routed through the organisation's approved emergency and incident procedures by authorised personnel.

## Inputs and outputs
Accepts timestamped authorised observations with evidence references and a supplied severity from 1 to 5. Returns a transparent priority band, record digest and mandatory human-review flag. The priority band is not a prediction or professional risk assessment.

## Tests
`python -m unittest discover -s skills/safety-security/human-safety-hazard-intake-triage/tests -v`
