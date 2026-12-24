# Vehicle Service Evidence Structuring

**Version:** 0.1.0 — Draft reference Skill.

## Purpose
Structures caller-supplied service and repair records with provenance; it does not validate work quality or return-to-service.

## Execution
The host must authenticate the actor, enforce tenant isolation, purpose limitation and permission scope `road.vehicle.service-evidence.structure`, and write audit evidence before invoking this package. Call `src.skill.run(payload)` after validating the input schema.

## Safety boundary
Read-only and deterministic. All outputs require human review. No live external connections, actuation, enforcement, statutory approval or safety certification.

## Rights
First-party code and synthetic fixtures only. The included rights notice is not a licence grant. External redistribution or commercial use requires documented permission.
