# Heavy Equipment Maintenance & Predictive Context

- Skill ID: `axis.heavy-equipment.heavy-equipment-maintenance-predictive-context`
- Domain: Heavy Equipment
- Status: Proposed first-party implementation; subject to domain review and validation.

## Purpose
Provides structured heavy equipment maintenance predictive context intelligence from authorised, tenant-scoped evidence. Informational only; no operational control or statutory determination.

## Inputs and outputs
Inputs: tenant-scoped asset reference, authorised source reference, timezone-aware observation timestamp and evidence references. Outputs: traceable informational assessment, deterministic source-record digest and `human_review_required: true`.

## Safety, privacy and rights boundaries
Tenant isolation is enforced. Remote commands, actuator signals, movement authorities and safety-interlock overrides are prohibited. Personal/biometric fields are rejected. This Skill does not replace OEM protections, certified safety systems, statutory inspections, licensed operators or competent human decisions. Domain regulatory mapping, threat modelling, lawful data access, integration and independent review remain open gates. Tests use synthetic fixtures only.

## Test
`python -m unittest discover -s skills/heavy-equipment/heavy-equipment-maintenance-predictive-context/tests -v`
