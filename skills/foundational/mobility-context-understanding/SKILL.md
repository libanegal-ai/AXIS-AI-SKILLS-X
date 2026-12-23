---
name: "AXIS Mobility Context Understanding"
description: "Organises supplied mobility context into explicit facts, missing context, bounded interpretations and review flags."
---

# FND-003 — Mobility Context Understanding

**Skill ID:** `axis.foundational.mobility-context-understanding`  
**Version:** `0.1.0`  
**Lifecycle:** draft; not approved for production or commercial distribution.

## Purpose
Structure the context around a mobility event, asset or operational question. Separate caller-supplied facts from deterministic completeness observations and explicitly labelled interpretations.

## Scope
The common context envelope is designed for the AXIS mobility domains: road and electric mobility, aviation, maritime, railway, heavy equipment, public transport and micromobility. This package does not implement domain-specific operational rules or certify competence in each domain.

## Use when
- A caller needs supplied context organised before downstream analysis.
- Context completeness, provenance and uncertainty need to be made visible.
- Missing fields should be identified without silently filling them.

## Do not use when
- A safety-critical operational decision, dispatch, navigation, maintenance release or control action is required.
- The Skill is expected to infer an asset's actual state, location, environment or legal status without evidence.
- A domain-specific rule, threshold or regulatory interpretation is required.

## Workflow
1. Validate the request envelope and context items.
2. Preserve the caller's original values and source references.
3. Group items by context category.
4. Identify absent recommended categories as missing context, not as negative facts.
5. Mark caller-supplied assertions as supplied facts, not independently verified facts.
6. Emit bounded interpretation notes only from explicit relationships in the input.
7. Require human review where critical context is missing or a safety-critical use is declared.

## Context categories
Asset, operational, temporal, geographic, environmental, task, regulatory, evidence and stakeholder context. Categories are descriptive labels; this package does not independently validate their content.

## Output discipline
Every item remains a source assertion. Missing context is not evidence that an event or condition did not occur. No inferred field is silently promoted to fact. No external lookup, network call, database write or control action is performed.

## Human oversight and safety
The Skill is read-only. It must not be used as the sole basis for navigation, dispatch, vehicle or vessel operation, aviation or railway control, maintenance release, emergency response, or any safety-critical decision. Escalate to a qualified human and the relevant approved system.

## Privacy and rights
Minimise personal and location data. The host must enforce authorisation, tenant isolation, retention and deletion. See `docs/permissions.md`, `docs/limitations.md` and `LICENSE`. Commercial use and redistribution are not authorised pending documented rights review.
