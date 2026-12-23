# AXIS Road Vehicle Intelligence & Diagnostic Triage Engine v0.1.0

**Status:** Proposed implementation; read-only triage component, not production approved.

## Purpose
Evaluate normalised observations from the Road Vehicle Data Pipeline against an explicitly supplied rule pack. The engine reports traceable review signals; it does not diagnose a confirmed fault.

## Rule contract
Each rule declares a unique `rule_ref`, field, canonical unit, minimum and/or maximum, severity (`info`, `warning`, `review_required`) and rationale. No built-in universal thresholds are supplied. Rule pack owners must document vehicle/variant, operating context, source, approval, effective period and validation outside this engine before operational use.

## Controls
- Requires the authenticated AXIS principal and `road.diagnostics.run` permission.
- Tenant is derived from the principal, never from request data.
- Rejects malformed rules, non-finite values and invalid identifiers.
- Unit mismatch and unsupported input units are surfaced rather than guessed.
- Read-only; no network, storage, OEM/BMS integration, vehicle actuation or repair instruction.

## Run tests
`PYTHONPATH=services/secure-runtime/src:services/identity/src:services/road_diagnostics/src python -m unittest discover -s services/road_diagnostics/tests -v`

Unit tests use in-memory inputs and an authenticated test principal. They do not establish rule validity, real-world diagnostic accuracy, safety, regulatory compliance, live identity integration or production readiness.
