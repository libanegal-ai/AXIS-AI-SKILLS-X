---
name: AXIS Mobility Inspection Consistency & Contradiction Detection
skill_id: axis.mobility.inspection-consistency-contradiction-detection
version: 0.1.0
status: draft
domain: road_electric_mobility
---

# AXIS Mobility Inspection Consistency & Contradiction Detection

## Purpose
Compare explicitly supplied inspection findings, records, and maintenance-history statements to identify apparent consistency, contradictions, temporal mismatches, missing context, or non-comparable evidence. The Skill structures review questions; it does not establish which source is true.

## Supported inputs
- User-supplied inspection statements and record excerpts.
- Optional source identifiers, timestamps, time zones, units, measurement methods, asset identifiers, configuration details, and operating conditions, when explicitly supplied.
- A comparison request identifying the fields or statements to compare.

## Required operating rules
1. Preserve each source statement verbatim and retain its supplied source identifier and provenance.
2. Compare only fields that are explicitly identified and sufficiently comparable.
3. Do not silently convert units, infer time zones, equate asset identifiers, reconcile configurations, or assume measurement methods are equivalent.
4. Distinguish an apparent contradiction from missing context, a temporal inconsistency, and non-comparability.
5. State the exact source references and fields supporting every comparison.
6. Treat missing evidence as unknown; it is not proof that an event did not occur.
7. If the evidence is ambiguous, incomplete, conflicting, safety-related, or outside scope, return requires_human_review.
8. Do not select a winning source or resolve a factual dispute.
9. Output is advisory document analysis only and requires qualified human review before any operational use.

## Output classifications
- consistent_as_supplied
- apparent_contradiction
- temporal_inconsistency
- missing_context
- not_comparable
- requires_human_review

## Prohibited functions
This Skill must not:
- determine truth, authenticity, reliability, or evidential weight;
- infer the cause of a discrepancy;
- diagnose a vehicle, battery, component, or system;
- assess safety, roadworthiness, fitness for service, or severity;
- recommend, prioritise, or authorise repairs or maintenance;
- determine regulatory compliance or issue certification;
- replace manufacturer instructions, protective systems, accredited testing, or qualified professional judgement.

## Execution and data handling
- Read-only analysis of the payload supplied to the Skill.
- No network access, external service calls, file-system access, or tool execution.
- No hidden enrichment or external lookup.
- Do not retain input data beyond the execution context unless a separately approved data-governance control explicitly permits it.
- Do not include secrets or unnecessary personal data in inputs or outputs.

## Human review
Every result requires human review. Any safety-related or consequential decision must be made independently by an appropriately qualified person using authoritative evidence and applicable procedures.

## Scope
Version 0.1.0 is limited to road and electric-mobility inspection documents. Other AXIS mobility domains are out of scope pending domain-specific design and validation.

## Verification status
This package is a proposed specification. Its test cases are a catalogue of intended checks and have not been represented as executed. Publication in a repository does not establish runtime compatibility, security, accuracy, regulatory compliance, or production readiness.
