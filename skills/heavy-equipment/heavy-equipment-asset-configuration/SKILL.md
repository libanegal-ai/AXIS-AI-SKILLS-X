# Heavy Equipment Asset & Configuration Intelligence

- Skill ID: `axis.heavy-equipment.heavy-equipment-asset-configuration`
- Domain: Heavy Equipment
- Status: Proposed first-party implementation; subject to domain review and validation.

## Purpose
Structures equipment identity, model, configuration and attachment context from authorised records.

## Inputs
Tenant-scoped asset reference, authorised source reference, timezone-aware observation timestamp and evidence references. Tests use synthetic fixtures only.

## Outputs
Traceable informational assessment, deterministic source-record digest, `human_review_required: true`, and no operational command or statutory determination.

## Safety, privacy and rights boundaries
Tenant isolation is enforced. Remote commands, actuator signals, movement authorities and safety-interlock overrides are prohibited. Personal/biometric fields are rejected. This Skill does not replace OEM protections, certified safety systems, statutory inspections, licensed operators, dispatchers, aviation/maritime/rail traffic authorities or competent human decisions. Domain regulatory mapping, threat modelling, lawful data access, integration and independent review remain open gates.

## Test
`python -m unittest discover -s skills/heavy-equipment/heavy-equipment-asset-configuration/tests -v`
