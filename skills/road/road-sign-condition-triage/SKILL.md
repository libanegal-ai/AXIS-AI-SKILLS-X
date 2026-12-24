---
name: Road Sign Condition & Maintenance Triage
description: Structures authorised road-sign observations into traceable, human-review records.
---

# Road Sign Condition & Maintenance Triage

- Skill ID: axis.road.sign-condition-triage
- Version: 0.1.0
- Domain: Road & Automotive
- Lifecycle: draft; approved for testing only after repository review.

## Purpose
Convert an already-authorised, caller-supplied road-sign condition observation into a structured advisory record for a responsible road authority or approved operator.

## Use when
A permitted operator has supplied a sign reference, jurisdiction and authority references, sign type, sourced location and a timestamped condition observation.

## Do not use when
- The caller cannot demonstrate the required authority and permission through the AXIS host policy layer.
- A person expects image recognition, legal interpretation, statutory compliance, safety certification or a definitive engineering assessment.
- The task requires traffic signal control, road-user instructions, enforcement, penalties or dispatching maintenance crews.

## Required input
Use `schemas/input.schema.json`. Inputs must be JSON-compatible. Confidence is reporter-supplied, not model-calibrated. Timestamps must include a timezone.

## Procedure
1. Confirm the host runtime has enforced tenant identity, permission scope `road.signs.assess`, purpose limitation and audit requirements.
2. Validate the complete input against the input schema.
3. Call the deterministic reference function `src.triage.assess_observation`.
4. Preserve source references, reported confidence, timestamp and input digest.
5. Route the output to a responsible human reviewer. Do not infer statutory status or issue operational instructions.

## Output
Use `schemas/output.schema.json`. Every result requires human confirmation and states that statutory compliance was not determined.

## Safety and rights
This package uses first-party code and synthetic examples only. No third-party datasets, photographs, map tiles, road-authority records or proprietary specifications are included. No external network access or dependencies are required.
