# Aviation Operations Disruption Intelligence

- Skill ID: `axis.aviation.aviation-operations-disruption-intelligence`
- Domain: Aviation
- Status: Proposed first-party implementation; subject to domain review and validation.

## Purpose
Summarises operational disruption context from authorised, non-control operational records.

## Inputs
- Tenant-scoped asset reference.
- Authorised source reference and timezone-aware observation timestamp.
- Evidence references (synthetic fixtures in tests; production data requires documented rights and purpose).

## Outputs
- Traceable informational assessment with deterministic source-record digest.
- Explicit `human_review_required: true`; no operational command or statutory determination.

## Controls and limitations
- Tenant scope is enforced; missing or conflicting scope is rejected.
- Remote commands, actuator signals, movement authorities and safety-interlock overrides are prohibited.
- Personal/biometric fields are not accepted by this package.
- This Skill does not replace OEM protections, certified safety systems, statutory inspections, licensed operators, dispatchers, air/sea/rail traffic authorities or competent human decisions.
- Domain-specific regulatory mapping, threat modelling, integration and independent review remain open gates.

## Tests
Run: `python -m unittest discover -s skills/aviation/aviation-operations-disruption-intelligence/tests -v`
