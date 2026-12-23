# FND-008 — Human Approval & Escalation

A deterministic reference Skill for processing caller-supplied approval decisions.

## Behaviour
Checks required approver role, requester/approver separation, decision status and reason. It returns `approved`, `rejected`, `pending`, `escalated` or `blocked` per request, plus an event trail for each item.

## Run locally
From this directory, with Python 3.10+:

```bash
python -m unittest discover -s tests -p 'test_*.py' -v
```

The tests are specifications until executed in a controlled environment. No external dependencies are required.

## Important
Identity and role fields are assertions supplied by the caller. The host must authenticate actors, authorise roles, enforce tenant boundaries and persist audit events in tamper-evident storage. This draft is not production-ready and is not licensed for commercial use.
