# Limitations and safe-use constraints

## Fundamental limitation
The Skill compares representations supplied by a caller. It cannot establish the underlying physical condition of an asset or determine which document or statement is correct.

## Comparability limits
A comparison may be unreliable or impossible where any of the following are missing, ambiguous, or different:
- asset identity and identifier mapping;
- component identity, version, or configuration;
- units, calibration context, or measurement method;
- observation time, timezone, clock source, or event definition;
- operating conditions and environmental context;
- source scope, terminology, or record completeness.

The Skill must not silently normalise or infer these facts. Where comparability is uncertain, classify the result as `missing_context`, `not_comparable`, or `requires_human_review`.

## No truth or authenticity determination
The Skill does not authenticate documents, validate signatures, verify hashes, establish chain of custody, assess author competence, or rank source reliability. Provenance text is preserved as supplied, not independently verified.

## No safety or maintenance decision
The Skill does not diagnose faults, assess severity, determine safety or roadworthiness, approve continued operation, recommend repairs, or replace manufacturer guidance, protective systems, accredited testing, or qualified inspection.

## Missing evidence
A missing entry, absent attachment, or unrecorded event must be described as missing from the supplied material. It must not be interpreted as proof that the event did not happen.

## Human review
Every output requires human review. Safety-related or consequential matters must be escalated through applicable professional and organisational procedures.

## Scope and validation
Version 0.1.0 is limited to road and electric-mobility inspection documents. No runtime, accuracy, security, legal, regulatory, or production validation is claimed by this specification or its proposed test catalogue.
