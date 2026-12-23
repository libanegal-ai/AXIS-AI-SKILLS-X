# AX-BAT-07 — Battery Thermal Context & Risk Escalation

Version: 0.1.0  
Status: Draft reference implementation; domain and safety validation required.

## Purpose
Structure caller-supplied battery temperature observations and context, identify descriptive data-quality and caller-policy threshold events, and produce a human-review escalation record.

## Behaviour
- Preserve source, timestamp, sensor reference and unit.
- Convert only explicitly supported temperature units (Celsius, Fahrenheit, Kelvin).
- Apply thresholds only when supplied by an authorised caller with documented applicability to the chemistry, pack, sensor location and operating context.
- Never embed universal battery temperature limits.
- Distinguish an observed threshold event from a safety conclusion.
- Escalate missing, stale, conflicting or out-of-context evidence for qualified review.

## Safety
This is not a thermal-runaway detector, safety system, alarm controller or operational release decision. It does not control cooling, charging, contactors, BMS or any device. Follow OEM instructions and emergency procedures; never delay protective action while waiting for this software.

## Rights
Use only authorised data and policy thresholds. Public availability is not permission. No commercial-use permission is granted by this draft package.
