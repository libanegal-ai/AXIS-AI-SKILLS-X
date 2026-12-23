# FND-005 — AXIS Mobility Event Reasoning

A proposed deterministic, read-only Skill for arranging caller-supplied mobility events into a provenance-preserving timeline.

## Behaviour
- Validates unique event identifiers.
- Parses timezone-aware ISO 8601 event occurrence times.
- Sorts timestamped events chronologically and keeps untimed events separate.
- Preserves source references and assertion status.
- Flags missing timestamps, invalid times, unknown related-event references and recorded-before-occurrence anomalies.
- Does not infer causation, fault or operational state.

## Run
Python 3.10+:

```bash
python -m unittest discover -s tests -v
```

No third-party runtime dependencies, network access, filesystem access or persistence are required by the reference implementation.

## Status
Draft 0.1.0. Test definitions and source files do not prove execution, deployment, safety assurance or domain validation. Commercial rights remain pending.
