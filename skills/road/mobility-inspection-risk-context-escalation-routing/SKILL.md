---
name: AXIS Mobility Inspection Risk Context & Escalation Routing
skill_id: axis.mobility.inspection-risk-context-escalation-routing
version: 0.1.0
status: draft
domain: road_electric_mobility
---

# AXIS Mobility Inspection Risk Context & Escalation Routing

## Purpose
Organise explicitly supplied inspection concerns and context into a transparent human-review routing suggestion. The Skill identifies the stated concern type, records why a human review may be appropriate, and maps it only to a user-configured role or queue. It does not assess actual risk or determine urgency from technical evidence.

## Operating model
1. Accept caller-supplied concern statements, source references, asset context, and an approved routing directory.
2. Preserve the original concern wording and source references.
3. Use only explicit caller-supplied routing rules and concern labels.
4. If no applicable approved route exists, return `unrouted_human_review`.
5. Never invent recipients, contact details, response times, priority levels, or escalation chains.
6. Mark uncertainty and missing context clearly.
7. Require a human to confirm the route and decide any action.

## Neutral routing outcomes
- `route_suggestion_available`
- `unrouted_human_review`
- `missing_routing_context`
- `ambiguous_concern`
- `duplicate_route_candidates`
- `human_review_required`

These are workflow states, not risk ratings or urgency levels.

## Explicitly supplied concern categories
A caller may supply descriptive labels such as:
- `safety_related_statement`
- `inspection_record_conflict`
- `documentation_gap`
- `maintenance_follow_up_statement`
- `environmental_or_operating_context`
- `other`

The Skill does not infer a category from technical signals. If a category is not supplied or is ambiguous, it requests human review.

## Routing directory requirements
A routing directory must be supplied and approved by the deploying organisation. Each route entry must identify:
- route ID;
- descriptive concern labels it accepts;
- destination role or internal queue identifier;
- accountable owner or administrator reference;
- whether human confirmation is required.

No live notification or dispatch occurs. This Skill returns a proposed route reference only.

## Prohibited functions
The Skill must not:
- calculate, predict, rank, or score risk, hazard, severity, urgency, or safety;
- diagnose defects or infer a physical condition;
- decide whether an asset may operate, should be stopped, or is roadworthy;
- prescribe repairs, maintenance, inspections, or protective actions;
- make emergency-service decisions or replace emergency procedures;
- determine regulatory compliance or certify an asset;
- contact, notify, dispatch, assign, or escalate to real people or systems;
- create a route, recipient, SLA, or priority not present in the approved input directory.

## Execution and data handling
- Read-only processing of supplied input.
- No network access, external services, notifications, dispatch, or tool calls.
- No hidden enrichment or external lookup.
- Do not retain input beyond execution context unless separately approved by data governance.
- Minimise personal and confidential data.

## Human oversight
Every result requires human review. The deploying organisation must maintain accurate routing ownership, escalation procedures, emergency instructions, and contact details outside this Skill. Users must follow applicable local emergency and safety procedures independently.

## Scope
Version 0.1.0 is limited to road and electric-mobility inspection workflow context. Other mobility domains require separate design and validation.

## Verification status
This is a proposed specification, not an implemented or validated routing service. Test cases are proposed and not represented as executed. Repository publication does not establish runtime compatibility, operational reliability, safety, compliance, or production readiness.
