# Vehicle Identity & Configuration Linking

**Version:** 0.1.0 — Draft reference Skill.

## Purpose
Links only exact caller-supplied vehicle identifiers and configuration references; conflicting or incomplete records remain unresolved.

## Execution
The host must authenticate the actor, enforce tenant isolation, purpose limitation and permission scope `road.vehicle.identity.link`, and write audit evidence before invoking this package. Call `src.skill.run(payload)` after validating the input schema.

## Safety boundary
Read-only and deterministic. All outputs require human review. No live external connections, actuation, enforcement, statutory approval or safety certification.

## Rights
First-party code and synthetic fixtures only. The included rights notice is not a licence grant. External redistribution or commercial use requires documented permission.
