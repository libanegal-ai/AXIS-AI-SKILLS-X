# AX-BAT-12 — Battery Incident, Recall & Safety Notice Triage

Version 0.1.0 | Draft reference implementation

## Purpose
Structure caller-supplied battery incident reports, recall notices and safety communications; identify potential asset-reference matches and route records for human review.

## Scope
- Incident and safety-notice record structuring.
- Recall notice metadata, issuer/source references, publication/effective dates and affected-product descriptors.
- Caller-declared affected asset references and transparent exact-field matching.
- Notice status and urgency labels only when supplied by the source/caller.
- Duplicate references, missing provenance and date anomalies.
- Human escalation queue metadata.

## Guardrails
No independent source or issuer authentication, recall validity determination, risk/severity assessment, safety verdict, diagnosis, affected-population completeness, regulatory compliance conclusion or permission to operate. Exact string matches are candidate links only. Never infer that an asset is safe or unaffected because no match is found. Follow official manufacturer/regulator instructions and qualified human assessment.

## Rights
Use only incident and notice records for which documented rights permit the intended processing. Public availability is not permission. No commercial-use permission is granted by this draft package.
