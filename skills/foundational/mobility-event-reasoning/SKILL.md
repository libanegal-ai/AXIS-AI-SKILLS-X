---
name: "AXIS Mobility Event Reasoning"
description: "Builds a provenance-preserving timeline from supplied mobility events and flags bounded temporal issues without inferring causation."
---

# FND-005 — Mobility Event Reasoning

**Skill ID:** `axis.foundational.mobility-event-reasoning`  
**Version:** `0.1.0`  
**Lifecycle:** draft; not approved for production or commercial distribution.

## Purpose
Organise caller-supplied mobility events into a time-ordered view, retain event provenance, expose missing or ambiguous timestamps and flag limited temporal consistency issues.

## Use when
- Multiple mobility events need to be arranged into a timeline.
- Reviewers need to distinguish event occurrence time from record-ingestion time.
- Event references and related-event links need basic integrity checks.

## Do not use when
- A causal explanation, fault attribution or incident reconstruction is required.
- Operational control, dispatch, navigation, emergency response or safety-critical decisions are required.
- The input timestamps or source records must be independently authenticated.

## Workflow
1. Validate the event envelope and unique event identifiers.
2. Parse timezone-aware ISO 8601 occurrence timestamps.
3. Sort timestamped events chronologically; retain untimed events separately.
4. Preserve source reference, assertion status, event type and entity reference.
5. Flag missing timestamps, invalid timestamp values, unknown related-event references and record timestamps earlier than occurrence timestamps.
6. Treat time anomalies as review prompts, not proof of incorrect data.
7. Return a timeline and explicit limits on interpretation.

## Reasoning boundaries
Chronological order is not causation. Events occurring close together are not necessarily related. This version does not infer causality, sequence of physical actions, fault, responsibility, intent, risk severity or operational state. It does not resolve conflicting clocks or apply domain-specific event semantics.

## Safety and human review
Read-only. Do not use as the sole basis for aviation, maritime, railway, road, heavy-equipment, public-transport or micromobility operational decisions, nor for maintenance release or incident liability.

## Privacy and rights
Minimise personal and precise location data. The host must enforce access control, tenant isolation, retention and deletion. Commercial use and redistribution are not authorised pending documented rights review.
