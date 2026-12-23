# AXIS Foundational 10 — Automated Conformance Audit v1.0

**Document ID:** AXIS-F10-ACA-001  
**Version:** 1.0  
**Date:** 23 December 2026  
**Branch reviewed:** `main`  
**Status:** Static repository inspection completed; executable CI validation pending  
**Owner:** Axis Ledger Lab Ltd

## 1. Executive result

The ten Foundational Skill packages are present in the repository. During this inspection, all ten manifests and all twenty input/output schema files were fetched. The manifests and schemas parsed as JSON, declared entrypoints were present, unit-test files and acceptance catalogues were found, and the ten package IDs were unique and consistently mapped to FND-001 through FND-010.

This is a **repository-structure and JSON-syntax audit**, not a full conformance certification. The audit script and GitHub Actions workflow now provide repeatable checks. The latest full run (run ID `51235248301`, tested commit `cc8725d9dd55f48be290840eec402a80accaa50e`) completed successfully: static audit passed and all eleven unit-test jobs passed.

## 2. Inspection results

| Check | Result | Evidence / qualification |
|---|---:|---|
| Foundational packages | 10/10 | FND-001 through FND-010 |
| Unique package IDs | 10/10 | All IDs unique and matched expected package |
| Manifest JSON syntax | 10/10 | All parsed successfully |
| Required top-level manifest sections | 10/10 | Required keys present in all inspected manifests |
| Input/output schema JSON syntax | 20/20 | All parsed successfully |
| Schema root structure | 20/20 | Object schemas with required-field arrays |
| Manifest schema JSON syntax | 1/1 | Canonical schema parsed successfully |
| Manifest schema required-key list | 1/1 | Contains required manifest sections |
| Entrypoint files | 10/10 | All manifest-declared Python entrypoints exist |
| Python unit-test files | 10/10 | One test file found for each Skill |
| Acceptance test catalogues | 10/10 | `tests/test-cases.yaml` found for each Skill |
| Unit test methods defined | 118 | Source inspection count; not executed |
| Acceptance cases defined | 128 | YAML text ID count; not executed |
| Network permission | 10/10 disabled | Each manifest declares `networkAccess: false` |
| Commercial-use permission | 10/10 restricted | Each manifest declares `commercialUseAllowed: false` |
| Lifecycle | 10/10 draft | None is marked production-ready |

## 3. Skill-by-Skill inventory

| Skill | Manifest | Entrypoint | Unit test methods | Acceptance cases |
|---|---|---|---:|---:|
| FND-001 Mobility Data Interpretation | Present | `src/interpret.py` | 10 | 15 |
| FND-002 Universal Asset Identity | Present | `src/identity.py` | 10 | 13 |
| FND-003 Mobility Context Understanding | Present | `src/context.py` | 10 | 12 |
| FND-004 Multi-Source Evidence Analysis | Present | `src/evidence.py` | 12 | 13 |
| FND-005 Mobility Event Reasoning | Present | `src/events.py` | 12 | 12 |
| FND-006 Predictive Intelligence | Present | `src/predictive.py` | 12 | 12 |
| FND-007 Simulation & Scenario Intelligence | Present | `src/scenario.py` | 13 | 12 |
| FND-008 Human Approval & Escalation | Present | `src/approval.py` | 13 | 13 |
| FND-009 Cross-System Interoperability | Present | `src/interoperability.py` | 13 | 13 |
| FND-010 Explainable Mobility Decision Support | Present | `src/explainability.py` | 13 | 13 |
| **Total** | **10/10** | **10/10** | **118** | **128** |

## 4. Automated audit implementation

The repository now includes:

- `tools/audit_foundational10.py` — standard-library static audit of expected package IDs, manifest sections, schema references, JSON syntax, entrypoints, unit-test files, acceptance catalogues, network restrictions and commercial-use flags.
- `.github/workflows/foundational-conformance.yml` — GitHub Actions workflow configured to run the static audit and execute each of the ten Skill test suites plus the integration runtime tests on matching pushes, pull requests and manual dispatches.

The workflow uses read-only repository permissions. Run `51235248301` completed with 12/12 jobs successful: one static audit job, ten Skill unit-test jobs and one integration-runtime test job.

## 5. First CI execution and corrective commits

The first GitHub Actions run (`51234971648`, commit `cb498a7e60fb77350ea52faa00a96eb504664ce3`) executed the static audit successfully. Eight of the eleven unit-test jobs completed successfully, including the Foundational Integration Runtime. Three Skill jobs exposed defects:

- **FND-005:** the timezone-normalisation test fixture labelled an event as earlier even though its UTC-normalised timestamp was later. The test data was corrected to reflect chronological order.
- **FND-006:** the OLS slope calculation referenced an undefined `y` variable. The calculation was corrected to pair each observation index with its corresponding value.
- **FND-009:** the required-target-field test fixture left the target field optional. The fixture now explicitly marks that target field as required.

Corrective commits were pushed:
- FND-005 test correction: `bf1797d8e1d0c1d8dbe01fa37b6ab6db777b9094`
- FND-006 calculation correction: `615d340b973133fde10a6c03bb68786ef2ae7df2`
- FND-009 test fixture correction: `32f2756cb62a8924382cea487de8ec9163d294c4`

A subsequent run verified the FND-005 and FND-009 corrections, but FND-006 exposed one remaining assertion wording mismatch: the test expected an older sentence while the implementation returned an equivalent, clearer statement that no calibrated prediction interval is provided. The assertion was aligned with the current output at commit `cc8725d9dd55f48be290840eec402a80accaa50e`. The latest full rerun, GitHub Actions run `51235248301`, completed successfully. All 12 jobs passed: ten Skill unit-test jobs, one integration-runtime test job and one static audit job.

## 6. Findings and remaining gaps

### F10-A01 — Full JSON Schema validation not yet evidenced

The audit confirms JSON syntax and basic schema shape. It does not validate every input/output schema against the JSON Schema 2020-12 metaschema, nor does it execute each Skill against its input and output contracts.

**Action:** Add a pinned, rights-reviewed JSON Schema validator in CI and test valid/invalid fixtures for all twenty schemas.

### F10-A02 — Unit tests have not yet been executed

118 Foundational Skill unit-test methods and 10 integration-runtime test methods are defined. All 11 corresponding CI jobs passed in run `51235248301`. The 128 YAML acceptance cases remain defined catalogues; they are not automatically executed by the current workflow.

**Action:** Run the new GitHub Actions workflow, inspect all eleven jobs, fix failures and retain the run URL, commit SHA and test summary.

### F10-A03 — Cross-Skill adapters remain incomplete

The integration runtime accepts host-supplied handlers and caller-supplied inputs. It does not automatically transform the output schema of one Skill into the input schema of another. No full ten-Skill end-to-end workflow has been demonstrated.

**Action:** Define explicit, versioned adapters for one bounded pilot workflow, with mapping tests and provenance preservation.

### F10-A04 — Runtime security controls are not production-grade

The reference runner does not sandbox handlers, authenticate handlers, enforce tenant isolation, validate each Skill's schema, persist tamper-evident audit events or provide secrets management.

**Action:** Design and independently review a hardened host runtime before any deployment involving sensitive or operational data.

### F10-A05 — Licensing and commercial rights remain restricted

All ten manifests explicitly disallow commercial use pending rights review.

**Action:** Complete ownership, dependency and third-party material review; update licences and manifests only after written rights clearance.

### F10-A06 — Domain validation and production approval remain open

No independent safety, engineering, regulatory or domain validation is established by package presence or this static audit.

**Action:** Conduct qualified validation separately for each target domain and use case; retain evidence and formal release approval.

## 7. Scope and limitations

- Inspection was limited to the repository's `main` branch and the listed Foundational 10 paths.
- JSON syntax was parsed; complete JSON Schema validation was not performed.
- YAML acceptance catalogues were counted by identifier text; full YAML parsing and case execution were not performed.
- Unit tests were counted from source files but were not executed during this inspection.
- The new GitHub Actions workflow has been committed but its execution result is pending.
- No deployment, live integration, performance test, penetration test, independent security review, legal opinion, certification or regulatory approval is claimed.

## 8. Release recommendation

**Current classification: Structured engineering baseline — pre-conformance.**

Do not market or label the Foundational 10 as fully integrated, production-ready, certified or commercially licensed. The next release gate is a successful CI run, followed by schema-level contract validation, explicit pilot adapters, independent security review, domain validation and written rights clearance.


## 9. End-to-end integration extension

The end-to-end service and CI job were added after the original static audit. GitHub Actions run `51235856957` completed successfully at commit `165ba990ef965f3927a7a710a3802000c3538ba8` with **13/13 jobs passing**:

- 10 Foundational Skill unit-test jobs.
- 1 Foundational Integration Runtime test job.
- 1 static repository audit job.
- 1 end-to-end integration test job invoking the actual ten Skill functions.

The end-to-end test suite contains 10 tests covering sequential execution, human-review propagation, upstream execution traceability, Skill registration, missing handlers, approval authorisation gate, evidence remaining unverified, domain validation and fail-closed handling of identity/authorisation errors.

Run: https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51235856957

This proves the reference workflow executed successfully in CI against the committed Skill functions and test fixture. It does not prove live external-system integration, production deployment, independent verification of mobility evidence, security assurance or domain certification.
