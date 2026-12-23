# AXIS Mobility Recall Applicability Evidence Collection & Human Review

**Skill ID:** `axis.mobility.recall-applicability-evidence-collection-human-review`  
**Version:** `0.1.0`  
**Status:** Proposed specification; subject to review and validation  
**Domain:** Road and electric mobility

## Purpose
Prepare a structured evidence register and human-review handoff when a caller wants to organise material relating a supplied asset identity to a supplied recall notice. The Skill collects and organises; it does not decide whether the notice applies.

## Workflow
1. Validate the supplied request, tenant reference, asset reference and notice reference.
2. Retain caller-supplied vehicle identity attributes without decoding, enriching or externally checking them.
3. Register each evidence item with its supplied type, description, source, dates and provenance metadata.
4. Identify missing metadata and obvious internal inconsistencies as neutral observations only.
5. Preserve source references and caller-supplied digest values; never claim a digest was recomputed or verified.
6. Prepare a review handoff to a reviewer directory reference supplied by the caller.
7. Mark the result as prepared for human review or incomplete information. Do not record a reviewer conclusion.

## Evidence handling
Evidence may include registration documents, manufacturer build records, purchase documents, service/inspection records, manufacturer or regulator correspondence, photographs and identity-plate records. Store references and metadata only; this package does not require uploading, parsing, storing or transmitting source files.

## Mandatory boundaries
- No VIN/serial decoding, fuzzy matching, probabilistic matching, identity resolution or automated inclusion/exclusion conclusion.
- No official recall database lookup, manufacturer/regulator API, web access, email, messaging or external contact.
- No authentication of documents, source identity, signatures, file digests, chain of custody or issuer correspondence.
- No legal sufficiency, evidential admissibility or regulatory interpretation.
- No safety, defect, severity, urgency, roadworthiness or fitness-for-service assessment.
- No recommendation that an asset should continue operating, be stopped, repaired or returned to service.
- No repair instruction, recall completion verification or remedy certification.
- No reviewer decision may be fabricated or inferred.

## Human review
A competent reviewer must independently consult official manufacturer or competent-authority channels and apply the appropriate approved process. The reviewer decision occurs outside this Skill. This Skill only prepares an evidence handoff.

## Output invariants
`applicabilityDeterminationMade=false`, `authenticityAssessed=false`, and `safetyAssessmentMade=false`. The reviewer handoff is not a decision.

## Validation status
The test catalogue is proposed and has not been executed. This specification is not an implemented VIN checker, recall verification service, safety case, legal opinion or production approval.
