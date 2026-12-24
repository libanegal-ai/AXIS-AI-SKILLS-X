# Micromobility Shared Fleet Operations Intelligence

- Skill ID: `axis.micromobility.micromobility-shared-fleet-operations`
- Domain: Micromobility
- Status: Proposed first-party implementation; subject to domain review and validation.

## Purpose
Provides structured micromobility shared fleet operations intelligence from authorised, tenant-scoped evidence. Informational only; no operational control or statutory determination.

## Inputs and outputs
Inputs: tenant-scoped asset reference, authorised source reference, timezone-aware observation timestamp and evidence references. Outputs: traceable informational assessment, deterministic source-record digest and `human_review_required: true`.

## Safety, privacy and rights boundaries
Tenant isolation is enforced. Remote commands, actuator signals, movement authorities and safety-interlock overrides are prohibited. Personal/biometric fields are rejected. OEM protections and competent human decisions remain authoritative. Lawful data access, privacy/retention review, integration and independent domain review remain open gates. Tests use synthetic fixtures only.

## Test
`python -m unittest discover -s skills/micromobility/micromobility-shared-fleet-operations/tests -v`
