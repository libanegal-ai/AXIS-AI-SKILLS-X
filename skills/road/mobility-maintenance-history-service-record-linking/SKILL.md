# AXIS Mobility Maintenance History & Service Record Linking Skill

**Skill ID:** `axis.mobility.maintenance-history-service-record-linking`  
**Version:** `0.1.0`  
**Status:** Proposed specification; subject to review and validation  
**Domain:** Road and electric mobility

## Purpose
Organise caller-supplied maintenance and service records into a traceable history associated with a caller-supplied asset reference. Link records only through exact supplied identifiers or explicit supplied record references. Preserve source references, dates, descriptions, and evidence references without asserting that the underlying records are genuine or that work was performed correctly.

## Core behaviour
1. Validate the request against the input schema.
2. Preserve each supplied record and its source reference.
3. Compare only identifier type/value pairs explicitly supplied by the caller, or explicit record-to-record references.
4. Require tenant-reference consistency when tenant references are present; never bridge tenants.
5. Mark conflicting, ambiguous, missing, or non-comparable identifiers for human review.
6. Return linked and unlinked records separately, with the exact match basis.
7. Preserve supplied evidence references as opaque identifiers.

## Link outcomes
- `linked_by_exact_identifier`: exact identifier type and value match against the supplied asset reference.
- `linked_by_explicit_reference`: a caller-supplied explicit relationship identifies the target record or asset.
- `ambiguous`: more than one plausible supplied reference or insufficient context.
- `conflicting_identifiers`: supplied identifiers disagree.
- `not_linked`: no permitted explicit link exists.
- `human_review_required`: source data or tenant context requires review.

## Mandatory boundaries
- Never infer asset identity from descriptions, registration-like text, dates, images, model names, or approximate/fuzzy matches.
- Never merge records solely because they look similar.
- Never authenticate a service provider, workshop, technician, issuer, signature, timestamp, document, or evidence.
- Never validate whether maintenance was necessary, correctly performed, complete, compliant, safe, or manufacturer-approved.
- Never calculate remaining useful life, condition, risk, roadworthiness, warranty entitlement, or return-to-service status.
- Never retrieve external records, call APIs, search the network, update databases, or change source records.
- Do not treat an absent record as proof that maintenance did not occur.

## Data and privacy
Use opaque identifiers where possible. Preserve tenant boundaries. Avoid credentials and unnecessary personal data. The caller remains responsible for access control, lawful processing, retention, deletion, and source-system integrity.

## Output contract
Validate input/output using the accompanying schemas. Return a clear link status and match basis for every supplied record. Set `authenticityAssessed` to false. Include limitations and validation issues whenever a record cannot be linked safely.

## Validation status
The test catalogue is proposed and has not been executed. This package is a specification, not a deployed integration, authenticated maintenance ledger, verification service, safety assessment, or production approval.
