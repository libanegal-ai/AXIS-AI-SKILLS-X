---
name: "AXIS Human Approval & Escalation"
description: "Evaluates caller-supplied approval decisions against declared role and separation-of-duties rules, returning an auditable decision record."
---

# FND-008 — Human Approval & Escalation

**Skill ID:** `axis.foundational.human-approval-escalation`  
**Version:** `0.1.0`  
**Lifecycle:** draft; not approved for production or commercial distribution.

## Purpose
Provide a deterministic, read-only decision-record processor for human approval requests. It checks whether a supplied decision is structurally eligible under the request's declared approval role and maker-checker rule, records the supplied decision and identifies cases requiring escalation or further review.

## Supported decisions
- `pending`: no approval decision supplied; remains pending.
- `approve`: accepted only when approver identity and required role are supplied and the approver differs from the requester.
- `reject`: recorded as rejected when the same identity and role checks pass.
- `escalate`: routed to human escalation review; it does not grant approval.

## Core safeguards
- A requester cannot approve their own request.
- The supplied approver role must exactly match the required role.
- Missing or mismatched authority never produces an approved result.
- An escalation is not an approval.
- Each output includes an immutable-style event sequence for this single processing result; durable append-only storage and actor authentication belong to the host.
- Input claims about identity, role and authority are not independently authenticated by this Skill.

## Non-goals
This Skill does not authenticate people, manage accounts, deliver notifications, enforce a live access-control policy, persist audit records, sign approvals, execute workflows or determine legal/regulatory authority. It is not a substitute for a production approval service or qualified human judgement.

## Execution
Python 3.10+, deterministic in-memory processing, no network or filesystem access. See schemas, tests and limitations.
