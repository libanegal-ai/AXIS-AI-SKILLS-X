# AXIS Road Vehicle Maintenance Workflow & Service Recommendation Engine

**Version:** 0.1.0  
**Status:** Proposed implementation baseline; CI-tested unit logic only.

## Purpose
Creates a draft, human-reviewed maintenance work package by organising diagnostic findings, predictive-maintenance trend signals and caller-supplied service-history context against an explicit service-policy pack.

## Inputs
- Authenticated AXIS principal with `road.maintenance.workflow.create`.
- Asset reference and unique work-package reference.
- Diagnostic result and predictive-maintenance result, both bound to the same authenticated tenant and asset.
- Service-history entries with service reference, task code, status, completion timestamp where completed, and source reference.
- Service-policy pack with task definitions, trigger codes, priority, review description and required evidence.

## Outputs
- Draft work package and task list.
- Source-signal references and input digests.
- Recent matching service-history context.
- Mandatory human approval flag and explicit no-dispatch flag.
- Unmatched signals become generic manual evidence-review tasks; they do not disappear.

## Governance
The engine does not independently verify service-policy approval or service-history authenticity/completeness. Previous completed service records are context only and do not automatically suppress new review tasks. The task descriptions are caller-supplied policy text, not generated repair instructions.

No parts ordering, booking, payment, external notifications, vehicle actuation, safety/roadworthiness decision, repair authorisation or return-to-service decision is performed. No third-party materials or datasets are included.

## Validation outstanding
Live PostgreSQL/RLS and application integration, real workshop workflow testing, policy-owner approval, service-history source verification, independent safety/security review, audit retention review, operational monitoring and deployment approval.
