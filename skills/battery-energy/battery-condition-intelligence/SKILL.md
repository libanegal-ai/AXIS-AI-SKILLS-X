# AXIS Battery Condition Intelligence (SOC / SOH / SOP Context)

**Skill ID:** AX-BAT-04  
**Version:** 0.1.0  
**Status:** Draft reference implementation — subject to domain validation

## Purpose
Structures supplied State of Charge (SOC), State of Health (SOH), and State of Power (SOP) estimates as distinct, context-dependent indicators. It evaluates whether the supplied evidence is sufficiently described for interpretation; it does not independently measure or certify battery condition.

## Safety boundary
- Read-only software. Never controls a BMS, charger, inverter, vehicle, thermal system or protection device.
- No universal battery thresholds, chemistry-independent limits or safety verdicts.
- SOC, SOH and SOP are not interchangeable and must retain their separate methods, units, timestamps and uncertainty.
- Missing, stale, conflicting or poorly described evidence must not be silently inferred or repaired.
- Outputs are informational and require qualified human review before consequential decisions.

## Inputs
A battery context (chemistry, application and operating conditions), zero or more condition indicators, source provenance, method, timestamp and optional uncertainty. See `schemas/input.schema.json`.

## Outputs
Per-indicator evidence status and preserved value, a structured review summary, explicit limitations and human-review requirement. See `schemas/output.schema.json`.

## Reference execution
`src/condition.py` validates and classifies supplied records deterministically. It does not calculate SOC/SOH/SOP from raw telemetry, fit electrochemical models, infer missing metrics or establish physical plausibility.

## Rights
This package is a draft implementation. The accompanying LICENSE file is a rights-status notice, not a licence grant. Commercial use remains blocked until documented rights are confirmed.
