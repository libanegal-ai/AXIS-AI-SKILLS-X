---
name: "AXIS Explainable Mobility Decision Support"
description: "Produces traceable, evidence-linked explanations for caller-supplied mobility assessments and recommendations without making autonomous safety or legal decisions."
---

# FND-010 — Explainable Mobility Decision Support

**Skill ID:** `axis.foundational.explainable-mobility-decision-support`  
**Version:** `0.1.0`  
**Lifecycle:** draft; not approved for production or commercial distribution.

## Purpose
Turn caller-supplied mobility findings into a structured explanation that makes the reasoning traceable: what is known, what is estimated or predicted, what is recommended, which evidence supports each statement, what is missing or conflicting, and whether qualified human review is required.

## Core behaviour
- Preserve each statement's declared epistemic class; never upgrade an estimate, prediction or recommendation into a verified fact.
- Link each rationale item to explicitly supplied evidence identifiers.
- Identify unsupported rationale, missing evidence references, stale evidence and conflicting claims.
- Separate facts, assumptions, uncertainty, limitations and proposed next steps.
- Produce a deterministic explanation record suitable for downstream audit storage.

## Epistemic classes
`INFORMATIONAL`, `ESTIMATED`, `PREDICTIVE`, `RECOMMENDATION`, `VERIFIED`, `HUMAN_APPROVED`, `BLOCKED`.

A `VERIFIED` or `HUMAN_APPROVED` label is reported only as caller-supplied metadata. This Skill does not independently verify evidence, identity, authority or approval.

## Decision and safety boundary
- This Skill explains; it does not authorise, approve, certify, diagnose, control, dispatch, operate or execute.
- Safety-critical, statutory, financial, insurance, warranty or other consequential decisions require the applicable qualified human and validated domain process.
- It must not infer causation from correlation or event order, fabricate missing evidence, calculate unsupported confidence scores or conceal conflicting information.
- If required evidence is missing, stale or conflicting, the output must make that visible and require review where material.

## Non-goals
No model inference, external retrieval, live system access, evidence authentication, legal interpretation, safety certification, automatic risk thresholding or autonomous action.
