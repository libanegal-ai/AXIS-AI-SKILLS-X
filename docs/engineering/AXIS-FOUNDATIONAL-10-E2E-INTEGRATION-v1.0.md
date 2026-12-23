# AXIS Foundational 10 — End-to-End Integration Blueprint v1.0

**Document ID:** AXIS-F10-E2E-001  
**Version:** 1.0  
**Date:** 23 December 2026  
**Status:** Reference integration prototype; CI end-to-end tests passed (run 51235856957)  
**Owner:** Axis Ledger Lab Ltd

## 1. Objective

Compose the ten existing Foundational Skills into one bounded mobility evidence workflow using explicit adapters and host-injected Skill functions. The objective is to demonstrate an end-to-end execution path while preserving each Skill's package boundary, output identity, provenance limitations and human-review requirements.

## 2. Design

- Sequential execution in the declared FND-001 to FND-010 order.
- Explicit case-to-Skill input adapters.
- Host supplies callable Skill functions; no dynamic loading or copied Skill implementation.
- Each Skill output must identify itself using the exact registered Skill ID.
- FND-010 produces a trace of upstream execution statuses and marks supplied evidence as unverified.
- Human review is propagated and never silently converted to approval.
- An approval or rejection requires a host-supplied authorisation callback returning exactly true.

## 3. Files

- `services/foundational-e2e/src/workflow.py`: adapter and orchestration service.
- `services/foundational-e2e/tests/test_workflow.py`: end-to-end tests invoking the actual ten Skill functions.
- `services/foundational-e2e/schemas/e2e-case.schema.json`: canonical workflow input contract.
- `services/foundational-e2e/README.md`: execution and security boundary.
- `docs/engineering/AXIS-FOUNDATIONAL-10-E2E-INTEGRATION-v1.0.md`: this design record.

## 4. Acceptance criteria

1. All ten registered Skill IDs are present exactly once.
2. Missing handlers are rejected before any Skill executes.
3. All ten actual Skill functions execute in order for a valid test case.
4. A Skill output with a mismatched identity is rejected.
5. Upstream execution status is traceable in FND-010 output.
6. Evidence remains marked unverified; execution does not imply independent verification.
7. Human-review flags are propagated.
8. Approve/reject decisions are blocked without a host authorisation callback.
9. Domain and required case sections are validated before execution.
10. Tests cover all above behaviours and execute in CI.

## 5. Safety and governance

The workflow is not authorised to issue safety instructions, determine airworthiness, vessel seaworthiness, railway safety, roadworthiness, battery safety, legal compliance, certification or asset ownership. It does not replace OEM systems, BMS/protection electronics, statutory controls, accredited laboratories or qualified professionals.

FND-006 is an exploratory unvalidated linear projection. FND-007 is a deterministic arithmetic scenario calculator, not a physical simulation or digital twin. All source assertions remain unverified unless a separate authorised verification process supplies evidence.

## 6. Production gates

- Full JSON Schema 2020-12 validation for workflow and Skill contracts.
- Authentication, authorisation, tenant isolation and host-controlled approval.
- Sandboxed Skill execution and dependency/supply-chain review.
- Durable, tamper-evident audit trail and data retention controls.
- Explicit data licensing and commercial rights clearance.
- Domain-specific validation, security review, operational monitoring and release approval.

A successful CI run proves only that the checked tests passed against the committed reference implementation. It does not prove production readiness or independent assurance.


## 7. CI execution evidence

GitHub Actions run `51235856957` completed with **13/13 jobs successful**, including the dedicated end-to-end integration job. The end-to-end suite invoked the actual ten Skill functions and passed all 10 integration tests.

Run URL: https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51235856957

The result is limited to the reference implementation and test fixture. It is not evidence of production deployment, live integrations, independent source verification, security certification or domain validation.
