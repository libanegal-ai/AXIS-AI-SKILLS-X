# AXIS Foundational 10 Integration & Conformance Framework

**Document ID:** AXIS-F10-ICF-001  
**Version:** 1.0  
**Date:** 23 December 2026  
**Status:** Proposed integration baseline — implementation and validation pending  
**Owner:** Axis Ledger Lab Ltd

## 1. Purpose

Define how the ten AXIS Foundational Skills can be composed into governed workflows without erasing their individual contracts, limitations, safety boundaries or evidence provenance. This is an engineering baseline, not proof of completed integration, conformance, security assurance or production readiness.

## 2. The ten registered Skills

| ID | Skill | Responsibility |
|---|---|---|
| FND-001 | Mobility Data Interpretation | Interpret caller-supplied mobility observations |
| FND-002 | Universal Asset Identity | Structure identity claims and detect identifier collisions |
| FND-003 | Mobility Context Understanding | Structure asset, activity, environment and operating context |
| FND-004 | Multi-Source Evidence Analysis | Compare source records and surface conflicts |
| FND-005 | Mobility Event Reasoning | Structure event sequences without inferring causation |
| FND-006 | Predictive Intelligence | Produce bounded estimates/predictions from supplied observations |
| FND-007 | Simulation & Scenario Intelligence | Compare explicitly parameterised scenarios |
| FND-008 | Human Approval & Escalation | Process caller-supplied approval decisions under declared role rules |
| FND-009 | Cross-System Interoperability | Validate declared contracts and explicit field mappings |
| FND-010 | Explainable Mobility Decision Support | Explain claims, evidence, uncertainty and review needs |

## 3. Integration principles

1. Each Skill retains its own versioned input and output schema.
2. A Skill output is not automatically valid input to another Skill.
3. Host-owned adapters must explicitly map and validate fields; no implicit coercion.
4. Every material claim retains source/evidence references and its epistemic class.
5. Missing, stale, disputed or conflicting evidence remains visible.
6. Prediction and simulation outputs must never be represented as verified facts.
7. Human approval is a separate governed step; a Skill cannot authenticate an approver or grant authority.
8. No automatic write to mobility operational systems is permitted by this reference framework.
9. Tenant boundaries, authorisation, privacy, retention and audit persistence are host responsibilities.
10. Only rights-cleared schemas, data, code and materials may be integrated.

## 4. Proposed workflow

This is not a mandatory linear invocation of every Skill. A workflow selects relevant Skills and declares explicit dependencies.

- **Context preparation:** FND-001, FND-002 and FND-003.
- **Evidence and timeline:** FND-004 and FND-005, using explicit adapters.
- **Optional analysis:** FND-006 and FND-007, only where input quality and domain validation permit.
- **Interoperability:** FND-009 for declared contract mapping; it does not establish live connectivity.
- **Explanation:** FND-010 consolidates caller-supplied statements, rationale and evidence references.
- **Human governance:** FND-008 processes a separate approval payload after the review package is assembled, subject to the host's actual approval process.

The host must define and document payload adapters and the dependency graph for each use case. FND-008 is not automatically the final step where the approval process requires a different order or independent evidence.

## 5. Reference runtime

Location: `services/foundational-integration/`

- `src/pipeline.py`: deterministic sequential runner.
- `schemas/pipeline.schema.json`: pipeline definition schema.
- `tests/test_pipeline.py`: synthetic unit test definitions.
- `README.md`: execution and boundary guidance.

The runner accepts host-supplied handler callables and explicit per-step input payloads. It checks registered Skill IDs, unique step IDs, earlier-step dependencies and handler output shape. Failed dependencies block downstream steps. Human-review flags propagate to the pipeline result.

The runner does not dynamically import Skill packages, transform one Skill's output into another Skill's input, validate each Skill's JSON Schema, sandbox handlers, persist records or contact external systems.

## 6. Conformance gates

| Gate | Required evidence | Current status |
|---|---|---|
| Package presence | Ten packages present | Repository paths and manifests checked |
| Manifest consistency | IDs, versions and entrypoints match contents | Partial; automated audit pending |
| Schema validity | All ten input/output schemas validate | Complete-suite execution pending |
| Unit tests | All Skill tests executed and results retained | Not yet evidenced as a complete suite |
| Adapter conformance | Explicit source-to-target mapping tests | Not yet implemented for all Skills |
| Pipeline tests | Runtime tests executed in CI | Test definitions added; execution pending |
| Security | Threat review, sandbox, tenant isolation, access controls | Open |
| Data/IP rights | Written permission or licence for intended use | Open; commercial use not authorised |
| Domain validation | Qualified review in each target mobility domain | Open |
| Production readiness | Deployment, monitoring, recovery, incident and audit evidence | Open |

## 7. Minimum acceptance criteria

- All ten Skills have unique IDs and versioned manifests.
- Each adapter declares input/output schema versions.
- Unknown fields and unsupported versions are rejected or explicitly quarantined.
- No automatic data coercion or unsupported semantic inference.
- Failed upstream steps block dependent steps.
- Review-required state propagates to workflow result.
- Evidence lineage remains traceable through every adapter.
- No execution beyond declared permissions.
- Test results come from an actual CI/test run and link to a commit.
- No production or commercial claim until relevant gates are closed.

## 8. Security, safety and rights

The framework must not replace OEM controls, BMS protection, accredited testing, statutory inspections, aviation/rail/maritime safety systems or qualified human decisions. It is a software orchestration and evidence layer only.

No external dataset, code, API schema, standard text or other material may be included unless its licence or documented permission permits the intended use. Public accessibility is not a licence.

## 9. Implementation sequence

1. Freeze the ten package IDs, versions and schema references.
2. Run automated manifest/schema validation across all ten packages.
3. Execute each Skill's unit tests in isolated CI jobs.
4. Define one bounded pilot workflow and explicit adapters.
5. Execute pipeline and adapter conformance tests with synthetic fixtures.
6. Conduct independent security and domain reviews.
7. Resolve licensing and data-rights gates.
8. Deploy only after release approvals and operational controls are evidenced.

## 10. Decision record

The Foundational 10 catalogue is represented in the repository. The integration runtime is a proposed reference implementation. Package creation and file presence must not be described as completed integration, validated functionality, certification or production readiness.
