# FND-004 — AXIS Multi-Source Evidence Analysis

A proposed deterministic, read-only Skill for comparing structured evidence records supplied by callers.

## What it does
- Preserves each evidence record and source reference.
- Groups claims by exact subject identifier and claim key.
- Identifies exact-value agreement, disagreement and single-source claims.
- Flags conflicts and malformed records for human review.
- Keeps source assertions distinct from independently verified facts.

## What it does not do
It does not authenticate issuers, verify documents, establish truth, rank source credibility, infer semantic equivalence, resolve conflicts or certify evidence.

## Run
Python 3.10+:

```bash
python -m unittest discover -s tests -v
```

No third-party runtime dependencies, network access, filesystem access or persistence are required by the reference implementation.

## Status
Draft 0.1.0. Test definitions and source files are not evidence of executed tests, deployment, security assurance, legal admissibility or domain validation. Commercial rights remain pending.
