# FND-010 — Explainable Mobility Decision Support

A deterministic, offline reference Skill that structures explanations for caller-supplied mobility statements, rationale and evidence references.

## Run tests
From this directory with Python 3.10+:

```bash
python -m unittest discover -s tests -p 'test_*.py' -v
```

No third-party dependencies or network access are required.

## Output
The Skill returns an explanation record with epistemic classes, evidence links, unsupported claims, missing/stale/conflicting evidence, uncertainty notes, limitations and human-review requirement.

## Important boundary
The Skill does not establish whether a source is genuine, whether evidence is true, whether an assessment is safe, or whether an approver has authority. It does not make or execute decisions. Draft only; commercial use is not authorised.
