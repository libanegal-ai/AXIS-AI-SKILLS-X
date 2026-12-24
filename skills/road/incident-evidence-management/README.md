# AXIS Road Incident & Evidence Management v0.1.0

Clean-room first-party Skill for structuring road incident reports and indexing opaque evidence references.

## Capabilities
- Validates incident category, jurisdiction/source references, status and timezone-aware report time.
- Indexes up to 100 opaque evidence references with optional caller-provided capture time and SHA-256 digest.
- Rejects duplicate evidence references and malformed digests.
- Produces a deterministic source-record digest and requires human review.

## Safety, privacy and evidence boundaries
No raw media or witness content is ingested. No source or evidence is authenticated, independently hashed, opened, copied or retained. Do not place names, contact details, registration numbers or other unnecessary personal data in reference fields. The host application must enforce purpose limitation, least-privilege access, tenant isolation, retention/deletion controls and audit logging.

This Skill does not determine fault, liability, injury, urgency, legal status or insurance outcomes. It does not dispatch emergency services, issue public alerts, direct traffic, enforce laws or make operational safety decisions.

## Tests
```sh
python -m unittest discover -s tests -v
```
Synthetic fixtures only. Draft/test-only; not legal clearance, evidence-chain certification or production approval.
