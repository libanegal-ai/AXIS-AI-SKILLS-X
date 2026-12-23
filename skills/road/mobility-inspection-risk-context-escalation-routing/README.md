# AXIS Mobility Inspection Risk Context & Escalation Routing

**Skill ID:** `axis.mobility.inspection-risk-context-escalation-routing`  
**Version:** `0.1.0`  
**Status:** Draft specification  
**Domain:** Road and electric mobility

## Purpose
Structures inspection concerns and proposes a destination role or internal queue using only an explicitly supplied, organisation-approved routing directory.

## Key safety boundary
Despite the product name, this Skill does **not** calculate or assess risk. It does not assign severity, urgency, priority, or a safety rating. It does not decide what action should be taken.

## What it does
- Preserves caller-supplied concern statements and source references.
- Uses caller-supplied descriptive concern labels.
- Matches labels to an approved routing directory.
- Returns a route suggestion or a clear unresolved state.
- Requires a human to confirm every proposed route.

## What it does not do
- Send notifications, dispatch staff, contact recipients, or trigger external workflows.
- Invent contacts, service levels, deadlines, or escalation paths.
- Replace emergency procedures, qualified review, manufacturer instructions, or organisational policies.

## Package contents
- `SKILL.md` — operating contract and prohibited functions.
- `manifest.json` — AXIS Universal Skill Manifest.
- `schemas/` — proposed input and output contracts.
- `tests/test-cases.yaml` — proposed test catalogue, not executed.
- `docs/limitations.md` — limitations and safe-use constraints.
- `docs/permissions.md` — rights and third-party material controls.
- `examples/safe-example.md` — synthetic illustrative example.

## Rights and validation
See [LICENSE](LICENSE) and [permissions](docs/permissions.md). No commercial or redistribution rights are granted until approved in writing. This specification is not evidence of implementation, runtime validation, security review, or production readiness.
