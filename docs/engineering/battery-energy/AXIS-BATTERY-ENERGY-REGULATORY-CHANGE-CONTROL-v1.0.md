# AXIS Battery & Energy Regulatory Change Control v1.0

## Purpose
Define how legal and technical regulatory content is reviewed, versioned and distributed across the 16 Battery & Energy Skills.

## Source hierarchy
1. Official legislation and consolidated legal text.
2. Official regulator and government implementation guidance.
3. Official delegated/implementing acts and published standards references.
4. Recognised standards bodies and official methodology owners.
5. Secondary commentary only as a discovery signal, never as final legal authority.

## Review cadence
- Weekly automated/manual source-change scan for priority UK and EU sources.
- Monthly legal-register freshness review.
- Immediate triage for new legislation, court decision, regulator notice, corrigendum or material guidance update.
- Quarterly cross-skill impact review.
- Before every customer deployment, verify the legal register is current for the customer's market and product category.

## Change lifecycle
DISCOVERED → TRIAGED → LEGAL_REVIEW → IMPACT_ASSESSED → DRAFT_REGISTER → DUAL_APPROVAL → TESTED → PUBLISHED → CUSTOMER_NOTIFIED → SUPERSEDED.

A change cannot progress to PUBLISHED without:
- source record and date;
- old/new text summary written in original words;
- territorial and category scope;
- affected obligations and Skills;
- effective/transition date and dependencies;
- legal owner and second reviewer;
- regression test evidence;
- version and rollback reference.

## Stop conditions
Set LEGAL_REVIEW_REQUIRED and suppress definitive status if:
- official source unavailable or conflicting;
- legal applicability uncertain;
- delegated/implementing act dependency unresolved;
- source is not current;
- customer market or battery category is unknown;
- evidence rights or authenticity unresolved.

## Versioning
Use semantic versions for register packages:
- MAJOR: jurisdiction model, obligation structure or interpretation changes.
- MINOR: new obligations, territories, categories or material evidence requirements.
- PATCH: source metadata correction or non-substantive clarification.

Retain immutable previous versions and assessment snapshots. Never silently rewrite historical outcomes.

## Separation of duties
- Regulatory analyst prepares source and impact record.
- Qualified legal/compliance owner approves applicability.
- Engineering owner approves schema and implementation.
- Independent reviewer approves material changes.
- Customer-facing compliance status is never approved by an AI agent alone.

## Audit record
Capture actor, timestamp, prior version, new version, source references, rationale, approvals, tests, deployment scope and customer notifications.
