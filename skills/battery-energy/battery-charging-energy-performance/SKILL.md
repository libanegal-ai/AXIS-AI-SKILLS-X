# AX-BAT-08 — Charging & Energy Performance Intelligence

Version 0.1.0 | Draft reference implementation

## Purpose
Structure caller-supplied charging-session and energy observations, calculate transparent descriptive metrics, and flag incomplete or inconsistent evidence.

## Metrics
- Session duration from timezone-aware start/end timestamps.
- Energy delivered and energy consumed where both are supplied on a comparable basis.
- Descriptive energy conversion ratio only when measurement boundaries are explicitly declared comparable.
- Average power from supplied energy and duration.
- Cost per delivered energy only when caller supplies amount, currency and delivered energy.

## Guardrails
No inferred charger efficiency, battery efficiency, battery health, charging safety, charge acceptance, degradation, tariff correctness or equipment performance verdict. No universal charging limits. Do not compare AC input with DC output as if they shared a measurement boundary. Human review is required for consequential interpretation.

## Rights
Use only authorised data and tariff material. This draft grants no commercial-use permission.
