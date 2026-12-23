---
name: "AXIS Mobility Data Interpretation"
description: "Validates and structures supplied mobility data, preserving source provenance, uncertainty and domain context."
---

# FND-001 — Mobility Data Interpretation

**Skill ID:** `axis.foundational.mobility-data-interpretation`  
**Version:** 0.1.0  
**Lifecycle:** draft — not approved for production or commercial distribution.

## Purpose
Interpret the structure and declared meaning of supplied mobility records. This foundational Skill checks data shape, units, timestamps, source declarations, completeness and contradictions explicitly detectable from supplied fields. It returns a structured, traceable interpretation envelope.

## Supported domains
Road and electric mobility, aviation, maritime, railway, heavy equipment, public transport and micromobility. Domain support here means common metadata and record handling only; it does not imply specialist engineering or operational competence in any domain.

## Use when
- A caller needs a consistent first-pass reading of supplied, authorised mobility records.
- Data needs normalisation into a common envelope without changing source meaning.
- Missing, stale, contradictory or unprovenanced fields need to be surfaced.

## Do not use when
- A safety determination, diagnosis, airworthiness/seaworthiness/railworthiness decision, statutory inspection or regulatory conclusion is required.
- A record needs to control, configure or actuate an asset or operational system.
- The caller expects the Skill to retrieve external data, authenticate a source, verify a signature, infer unknown units or resolve contradictory facts automatically.

## Required inputs
See `schemas/input.schema.json`. Inputs must include a request ID, domain, records, and declared source metadata. Values are treated as untrusted data. Source declarations are assertions, not independent proof.

## Operating workflow
1. Validate the payload against the input contract.
2. Check each record's field names, value types, units, timestamps and provenance declarations.
3. Preserve raw values and source references; do not silently convert or overwrite source data.
4. Apply only deterministic checks implemented in `src/interpret.py`.
5. Mark missing, stale, contradictory or unsupported information as uncertainty.
6. Return findings with explicit evidence references and a human-review flag where unresolved issues matter.
7. Validate the result against the output contract.

## Interpretation model
- **Deterministic checks:** schema-level checks, missing metadata, duplicate record IDs, invalid timestamps, declared unit consistency and simple same-field value conflicts.
- **Model-assisted interpretation:** not implemented in this package. A future model-assisted adapter must be separately permissioned, evaluated, versioned and clearly labelled.
- **Verified:** never emitted by this Skill. It cannot authenticate source systems or certify facts.

## Tools and permissions
No external tools, network access, filesystem access beyond the package runtime, write operations or elevated permissions are required. The reference implementation is a pure, deterministic Python function using the standard library.

## Safety, privacy and human review
Read-only analysis only. No asset commands, safety thresholds, operational recommendations or certification claims. Human review is required when records conflict, provenance is incomplete, timestamps are invalid/stale, or a caller intends to use the interpretation in a consequential decision. Minimise personal and commercially sensitive data.

## Output
See `schemas/output.schema.json`. Statuses include `completed`, `partial`, `needs_review` and `rejected`. Every finding distinguishes observation from inference and carries source references where available.

## Limitations
See `docs/limitations.md`. This Skill does not understand every domain-specific data standard, infer physical meaning from arbitrary codes, or validate the truth of source assertions.

## Tests and examples
- Test catalogue: `tests/test-cases.yaml`
- Executable unit tests: `tests/test_interpreter.py`
- Synthetic example: `examples/safe-example.md`
- Implementation: `src/interpret.py`

## Rights and release
The package is a proposed AXIS-authored baseline. Third-party materials review is not complete; commercial use is not authorised. See `LICENSE` and manifest. Do not publish, sell or deploy commercially until ownership, licence and dependency review are completed and approved.
