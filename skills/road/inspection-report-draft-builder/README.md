# AXIS Road Inspection Report Draft Builder

Version: 0.1.0  
Status: Draft executable reference Skill; internal engineering evaluation only.

## Purpose

Deterministically structures caller-supplied road inspection metadata, notes and opaque evidence references into a draft report. It preserves finding order and source references and flags limited missing context.

## Run tests

```bash
python -m unittest discover -s tests -v
```

No third-party Python dependencies are required.

## Runtime contract

Entrypoint: `src/skill.py:run(payload)`

The host must enforce authentication, tenant isolation, purpose limitation, the `road.inspection.report.draft` permission, audit logging and any applicable human-approval policy.

## Safety and evidence boundaries

- Does not diagnose defects or assign severity, risk or urgency.
- Does not determine safety, roadworthiness, statutory inspection outcome or compliance.
- Does not authenticate inspector identity, authority, source records or evidence.
- Does not open, fetch, hash, sign or verify evidence files.
- Does not contact authorities, workshops, manufacturers or third parties.
- Output is a draft and requires qualified human review.

Tests use synthetic fixtures only. Passing tests do not constitute production approval, legal clearance, security certification or operational validation.
