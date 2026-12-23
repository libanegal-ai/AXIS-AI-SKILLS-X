# AXIS Mobility Recall & Manufacturer Safety Notice Record Structuring Skill

**Skill ID:** `axis.mobility.recall-manufacturer-safety-notice-record-structuring`  
**Version:** `0.1.0`  
**Status:** Proposed specification; subject to review and validation  
**Domain:** Road and electric mobility

## Purpose
Structure caller-supplied vehicle recall and manufacturer safety notice records into consistent fields while preserving issuer wording, source references, identifiers, affected-vehicle descriptions, status wording and supplied action/remedy text.

## Core behaviour
1. Validate the request against the input schema.
2. Preserve the source and issuer references exactly as supplied.
3. Structure notice type, identifier, dates, affected make/model/year/variant, component, concern text, potential consequence, issuer action, remedy and status.
4. Identify missing or conflicting metadata without inferring a resolution.
5. Keep issuer-provided recommendations clearly attributed to the issuer.
6. Flag ambiguous asset-to-notice matching for independent human or issuer review.
7. Preserve evidence references without authenticating or validating evidence.

## Mandatory safety boundaries
- Do not determine whether a notice is authentic, current, complete, legally effective, or applicable to a particular asset.
- Do not infer vehicle inclusion from partial model, year, VIN, serial, range or component information.
- Do not determine defect existence, probability, severity, urgency, hazard level, safety status, roadworthiness or fitness for service.
- Do not tell a person that a vehicle is safe to drive, should be driven, or may continue operating.
- Do not replace official recall lookup, manufacturer instructions, regulator notices, qualified inspection, or competent authority direction.
- Do not generate repair instructions or represent a remedy as completed.
- Do not contact manufacturers, regulators, dealers or owners; no network, external service, notification, claim, ticket or record update.
- Do not convert an issuer's statement into an AXIS finding.

## Handling urgent or safety-related text
Preserve official issuer or competent-authority instructions with clear attribution and source reference. If the supplied text appears to contain an immediate safety instruction or the caller requests a safety decision, return a human-review-required outcome and direct the caller to consult the relevant official issuer or competent authority. Do not reinterpret or soften the supplied instruction.

## Output contract
Return structured notice records, missing-field indicators, validation issues and limitations. The top-level and per-record flags `applicabilityDeterminationMade`, `authenticityAssessed`, and `safetyAssessmentMade` must remain false.

## Human governance
Asset applicability and any operational response must be established through official manufacturer/regulator channels and qualified human processes. This Skill only organises information supplied to it.

## Validation status
Test cases are proposed and have not been executed. This specification is not a recall database, VIN checker, safety assessment, regulatory opinion, or production approval.
