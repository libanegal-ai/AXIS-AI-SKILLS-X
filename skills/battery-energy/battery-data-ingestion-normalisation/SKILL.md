---
name: AXIS Battery Data Ingestion & Normalisation
id: axis.battery.data-ingestion-normalisation
version: 0.1.0
status: draft
---

# AXIS Battery Data Ingestion & Normalisation

## Purpose
Convert authorised, caller-supplied battery observation records into a bounded canonical representation while preserving source values, original units, timestamps and provenance. This is a deterministic, read-only reference Skill.

## Supported input
A structured JSON payload containing request context and one or more observations. Initial supported measurement families:
- voltage: V, mV
- current: A, mA
- temperature: °C, °F, K
- energy: Wh, kWh
- capacity: Ah, mAh
- power: W, kW
- state of charge: %, fraction

The package does not parse arbitrary vendor binary files, PDFs, CAN frames, proprietary BMS protocols or device streams. Such adapters require separate specifications, documented rights and testing.

## Workflow
1. Validate request, application context, asset reference and source metadata.
2. Preserve each source value, source unit, source timestamp and source reference.
3. Parse numeric values using decimal arithmetic; reject booleans, NaN and infinity.
4. Convert only explicitly supported parameter/unit pairs.
5. Preserve the original timestamp and also provide UTC-normalised timestamp.
6. Mark unsupported parameter/unit combinations without guessing or silently converting them.
7. Preserve observation order and duplicates; do not aggregate, deduplicate, interpolate or infer missing values.
8. Return warnings and coverage counts.

## Safety boundaries
This Skill performs unit normalisation only. It does not determine battery safety, state of health, state of power, compatibility, fault status, charging permission or safe operating limits. It does not control BMS, charger, vehicle or energy equipment. No generic battery thresholds are applied.

## Permissions
No network, filesystem mutation, database, external service, OEM/BMS interface or device actuation. Authentication, tenant binding, asset access, retention and audit are host responsibilities.

## Rights
Only caller-provided data for which the caller has authority may be processed. No third-party dataset, vendor specification, standard text or proprietary protocol content is included. Commercial use remains unapproved pending documented rights review.
