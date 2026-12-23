# AXIS Mobility Inspection Action & Follow-up Tracking Skill

**Skill ID:** `axis.mobility.inspection-action-follow-up-tracking`  
**Version:** `0.1.0`  
**Status:** Proposed specification; subject to review and validation  
**Domain:** Road and electric mobility

## Purpose
Structure human-approved follow-up actions arising from supplied inspection records. Capture the action wording, source finding, responsible person or team reference, due date, workflow status, evidence references, and human decisions in a consistent, auditable response.

## Operating contract
- Request/response only; read-only with respect to external systems.
- Use only caller-supplied records and organisation-approved routing/identity references.
- Preserve source wording; do not invent tasks, owners, dates, evidence, or approvals.
- Return proposed action records as drafts unless an explicit, attributable human approval is supplied.
- Record status changes only when explicitly supplied by an authorised upstream workflow; this Skill does not authenticate the actor.
- A task can become `completed_human_confirmed` only when the input includes an explicit human completion confirmation with actor reference, timestamp, decision, and any supplied evidence references.
- Keep workflow status separate from vehicle/equipment safety, roadworthiness, fitness-for-service, hazard, severity, and compliance decisions.

## Workflow states
`proposed`, `awaiting_human_approval`, `approved`, `assigned`, `in_progress`, `blocked`, `awaiting_completion_review`, `completed_human_confirmed`, `cancelled`.

These states describe task administration only. They are not safety states and must not be translated into a safety conclusion.

## Required safeguards
1. No autonomous task approval, assignment, closure, cancellation, overdue escalation, dispatch, notification, ticket creation, or external communication.
2. No repair instructions, technical prescriptions, safety thresholds, risk scores, roadworthiness determinations, or return-to-service decisions.
3. No inference that an attachment exists, is authentic, proves work completion, or is technically adequate.
4. No external network, tools, APIs, integrations, or persistent storage.
5. Ambiguous, conflicting, incomplete, or unauthorised status inputs remain pending human review.
6. Minimise personal data; use pseudonymous actor and assignee references where possible.

## Input and output
Validate payloads against the accompanying JSON Schemas. Return structured task records, provenance, validation issues, and explicit limitations. Unknown fields must not be silently converted into facts.

## Safe failure
If required provenance or approval information is missing, retain the task as `proposed` or `awaiting_human_approval`; do not advance its state. If a requested operation exceeds this Skill's scope, return a limitation and require the appropriate human or authorised system.

## Non-goals
This Skill is not a maintenance-management system, identity provider, notification service, work-order executor, inspection authority, safety assessor, certification service, or source-of-truth for completion.

## Validation status
The included test catalogue is a proposed specification. It has not been executed. Publication of these files does not establish runtime compatibility, security assurance, regulatory compliance, or production readiness.
