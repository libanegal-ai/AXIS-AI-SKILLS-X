# AXIS Global Gap-to-Implementation Traceability Matrix
## 20 Global Gaps → 10 Capabilities → 30 Modules → Foundational 10 Skills → Tests → Evidence — v1.0

**Document ID:** AXIS-GTIM-001  
**Version:** 1.0  
**Date:** 23 December 2026  
**Owner:** Axis Ledger Lab Ltd.  
**Project:** AXIS AI SKILLS X  
**Status:** Proposed engineering control document — repository baseline established; implementation and validation status not yet demonstrated by this matrix  
**Branch:** `main`  
**Related controlling documents:**
- `docs/strategy/AXIS-GLOBAL-MOBILITY-GAP-REGISTER-v1.0.md`
- `docs/engineering/AXIS-STRATEGIC-ARCHITECTURE-v2.0.md`
- `docs/engineering/AXIS-MIB-006-v6.0.md`
- `standards/skill-manifest/skill-manifest.schema.json`
- `standards/skill-implementation/AXIS-USPT-001-v1.0.md`
- `standards/skill-implementation/AXIS-USS-001-v1.0.md`

---

## 1. Purpose

This matrix makes the AXIS global mobility gap assessment actionable and auditable. It provides a traceable relationship between:

**Global gap → strategic capability → logical infrastructure module → Foundational Skill and/or specialised Skill → acceptance test → evidence record → review and closure decision.**

It is a planning, engineering and governance control. It does not assert that a listed module, Skill, connector, test or production service has been implemented merely because it appears in an architecture document or repository.

## 2. Evidence and status rules

### 2.1 Status vocabulary

| Status | Meaning | Minimum evidence required |
|---|---|---|
| Proposed | A concept or intended capability is recorded | Approved or reviewed proposal |
| Specified | Requirements, architecture or contract are documented | Versioned specification and owner |
| Repository artifact exists | A file, schema, test definition or package is present in Git | Exact repository path, commit and content review |
| Implemented | Working code exists in a controlled branch/build | Source path, build result, code review and implementation record |
| Tested | Defined tests have actually been executed | Test run ID, environment, timestamp, results and logs |
| Security reviewed | Independent or formally assigned security review completed | Reviewer, scope, findings and remediation evidence |
| Domain validated | Relevant domain experts or authorised pilot users validate defined use cases | Signed review/pilot record and acceptance criteria |
| Pilot validated | Agreed pilot exit criteria are met | Pilot report, dataset rights, participant approval and evidence |
| Closed | The gap owner accepts the residual risk and closure evidence | Approved closure record; monitoring and reopening triggers |

**Current baseline:** The three controlling strategy/architecture documents and the canonical Skill standards/schema are repository artefacts. This establishes that the design is documented. It does **not** establish implementation, executed tests, independent review, domain validation or pilot validation. Unless a row has linked implementation evidence added later, its delivery status remains **Specified / implementation evidence pending**.

### 2.2 Evidence record minimum fields

Every material evidence item must record:
- Evidence ID and linked gap/capability/module/Skill IDs.
- Evidence type: requirement, design, source code, build, test, security review, domain review, pilot, operational telemetry or closure.
- Exact repository path or controlled evidence location; commit or immutable version.
- Author/source, creation time, environment and applicable version.
- Dataset/source rights and permitted purpose, including commercial permission where relevant.
- Method, expected result, actual result, limitations and unresolved issues.
- Reviewer, review date, decision and follow-up action.
- Integrity metadata where appropriate; never store secrets, private keys or unnecessary personal data.

### 2.3 No evidence inflation

- A Markdown specification is not executable code.
- A test case definition is not an executed test.
- A successful build is not a security review.
- A demo is not domain validation.
- A model output is not a verified fact or certified safety decision.
- Publicly accessible data or code is not automatically licensed for AXIS use or commercial use.
- A module may support several gaps; this does not mean it is fully delivered for every gap.
- A Skill may support several gaps; its declared scope and tested inputs still constrain its use.

---

## 3. Canonical capability register

| Capability ID | Strategic capability | Principal responsibility |
|---|---|---|
| CAP-01 | Universal Mobility Knowledge & Ontology Layer | Shared concepts, ontology, semantic mappings and domain context |
| CAP-02 | Universal Asset Identity & Lifecycle Registry | Asset identity resolution and lifecycle continuity |
| CAP-03 | Federated Mobility Data Interoperability | Governed ingestion, exchange, data contracts and source authority |
| CAP-04 | Universal AI Skills Registry & Runtime | Skill discovery, validation, permissions, versioning and execution |
| CAP-05 | Mobility Agent & Workflow Orchestration | Policy-governed multi-step workflows, events and bounded actions |
| CAP-06 | Trust, Evidence & Provenance Infrastructure | Source lineage, evidence integrity, explanations and review records |
| CAP-07 | Mobility Safety & AI Governance Engine | Risk controls, security, human oversight and domain-specific boundaries |
| CAP-08 | Predictive Intelligence & Digital Twin Network | Evaluated prediction, simulation and federated twin integration |
| CAP-09 | Global Benchmarking & Conformance Lab | Reproducible conformance, reliability, safety and compatibility testing |
| CAP-10 | Universal Gap Intelligence & Resolution Engine | Gap identification, prioritisation, routing, evidence tracking and closure |

CAP-10 is a cross-cutting capability and therefore links to all twenty gaps. It is not an additional module count.

---

## 4. Gap-to-delivery traceability matrix

The module references below use the reconciled AX-M01–AX-M30 inventory in MIB v6.0. Skill references use the canonical Foundational 10 identifiers. These are target responsibility mappings, not claims that all mapped components are implemented.

| Gap | Problem to resolve | Capability links | Primary module links | Foundational Skill links | Acceptance evidence required |
|---|---|---|---|---|---|
| GM-01 | Mobility data fragmentation | CAP-03, CAP-06, CAP-09, CAP-10 | AX-M07, AX-M23, AX-M25, AX-M26 | FND-001, FND-004 | Ingest at least two authorised heterogeneous sources; validate schema, units, timestamps and source lineage; reject or quarantine invalid data; demonstrate repeatable reconciliation. |
| GM-02 | Asset identity fragmentation | CAP-02, CAP-03, CAP-10 | AX-M07, AX-M25, AX-M30 | FND-002 | Resolve test assets across authorised systems; measure false merges and unresolved matches; preserve identifier source and confidence; demonstrate duplicate/collision handling and human review path. |
| GM-03 | Semantic interoperability | CAP-01, CAP-03, CAP-04, CAP-09, CAP-10 | AX-M06, AX-M09, AX-M21, AX-M25, AX-M26 | FND-001, FND-003, FND-009 | Versioned mappings to relevant domain standards; conformance fixtures; round-trip and compatibility tests; expert review of semantic loss and unmapped concepts. |
| GM-04 | Cross-domain data exchange | CAP-03, CAP-05, CAP-10 | AX-M09, AX-M18, AX-M25, AX-M26, AX-M28 | FND-005, FND-009 | End-to-end exchange between two distinct authorised domain adapters; contract validation, access control, audit trail, failure handling and documented data-rights basis. |
| GM-05 | Data ownership and access | CAP-03, CAP-06, CAP-07, CAP-10 | AX-M04, AX-M05, AX-M12, AX-M25, AX-M28, AX-M30 | FND-004, FND-008, FND-009 | Positive and negative permission tests; tenant-isolation and revocation tests; purpose limitation; access audit; documented authority/consent and commercial-use rights. |
| GM-06 | Predictive intelligence fragmentation | CAP-04, CAP-08, CAP-09, CAP-10 | AX-M19, AX-M20, AX-M22, AX-M23 | FND-003, FND-006, FND-007 | Evaluate on authorised representative hold-out data; compare with a baseline; report calibration, error, coverage and drift; state model/domain boundaries and abstain where evidence is insufficient. |
| GM-07 | AI model reliability | CAP-04, CAP-07, CAP-08, CAP-09, CAP-10 | AX-M03, AX-M06, AX-M10, AX-M19, AX-M23, AX-M30 | FND-001, FND-006, FND-010 | Reproducible evaluation; robustness and regression tests; model/version pinning; drift monitoring; fallback/rollback test; documented failure modes and release gate. |
| GM-08 | AI explainability | CAP-01, CAP-06, CAP-09, CAP-10 | AX-M07, AX-M21, AX-M30 | FND-001, FND-004, FND-010 | Reviewer can trace material output to input evidence, transformations, model/Skill version, assumptions and uncertainty; reproduce explanation from retained records. |
| GM-09 | Cross-domain reasoning | CAP-01, CAP-05, CAP-08, CAP-10 | AX-M17, AX-M18, AX-M20, AX-M21, AX-M22 | FND-003, FND-005, FND-007 | Expert-reviewed multi-domain scenarios; explicit domain-boundary checks; test unsupported combinations, conflicting facts and uncertainty escalation. |
| GM-10 | Real-time intelligence | CAP-05, CAP-08, CAP-10 | AX-M18, AX-M24, AX-M27, AX-M29 | FND-005, FND-006 | Measure end-to-end latency, event loss, ordering, back-pressure and recovery against use-case-specific objectives; record actual test environment and load. |
| GM-11 | Evidence provenance | CAP-06, CAP-07, CAP-10 | AX-M05, AX-M07, AX-M30 | FND-004, FND-010 | Reconstruct lineage from output to source; verify integrity/tamper-evidence controls, access history, transformation history and evidence export. |
| GM-12 | Lifecycle fragmentation | CAP-01, CAP-02, CAP-03, CAP-10 | AX-M07, AX-M21, AX-M25, AX-M30 | FND-002, FND-003, FND-004 | Demonstrate authorised lifecycle continuity across identity, service, inspection, warranty, recall and end-of-life records; preserve corrections, source attribution and conflicts. |
| GM-13 | Cybersecurity integration | CAP-04, CAP-07, CAP-10 | AX-M03, AX-M04, AX-M05, AX-M06, AX-M09, AX-M30 | FND-008, FND-009 | Threat-model review; least-privilege and tenant tests; dependency/secret scanning; secure build evidence; qualified penetration test; remediation and security regression evidence. |
| GM-14 | Safety assurance | CAP-07, CAP-08, CAP-09, CAP-10 | AX-M03, AX-M04, AX-M06, AX-M22, AX-M30 | FND-003, FND-007, FND-008, FND-010 | Hazard analysis and domain expert review; verify blocked/uncertain states and human escalation; demonstrate AXIS cannot override protected controls or represent estimates as certified decisions. |
| GM-15 | Skills supply-chain trust | CAP-04, CAP-06, CAP-07, CAP-09, CAP-10 | AX-M01, AX-M02, AX-M03, AX-M04, AX-M05, AX-M06, AX-M10, AX-M12, AX-M16 | FND-004, FND-008, FND-009 | Verify publisher/package identity, integrity, version, dependencies, declared permissions and licence; reject malformed or unauthorised packages; audit update, revocation and rollback. |
| GM-16 | Digital twin fragmentation | CAP-01, CAP-08, CAP-10 | AX-M20, AX-M21, AX-M22, AX-M25, AX-M26 | FND-003, FND-007, FND-009 | Controlled exchange of twin metadata/state with a partner or sandbox; test freshness, semantic mapping, model assumptions, boundary conditions and provenance. |
| GM-17 | Edge and offline continuity | CAP-05, CAP-07, CAP-10 | AX-M03, AX-M04, AX-M10, AX-M27, AX-M29, AX-M30 | FND-005, FND-008, FND-009 | Offline/online transition, local permission, queue integrity, conflict resolution, replay protection, resource-limit and synchronisation tests. |
| GM-18 | Cross-system workflow fragmentation | CAP-03, CAP-05, CAP-07, CAP-10 | AX-M09, AX-M17, AX-M18, AX-M25, AX-M27, AX-M30 | FND-005, FND-008, FND-009 | End-to-end workflow across authorised systems; test approval, idempotency, duplicate events, retries, compensation, revocation and audit. |
| GM-19 | SME access to intelligence | CAP-04, CAP-05, CAP-09, CAP-10 | AX-M02, AX-M08, AX-M11, AX-M14, AX-M24, AX-M29 | FND-001, FND-003, FND-010 | Representative small-operator usability pilot; measure onboarding effort, task completion, support burden, latency and total cost-to-serve. |
| GM-20 | Global Skills economy fragmentation | CAP-04, CAP-06, CAP-09, CAP-10 | AX-M01, AX-M02, AX-M08, AX-M11, AX-M12, AX-M13, AX-M14, AX-M15, AX-M16, AX-M28 | FND-004, FND-008, FND-009 | Demonstrate discovery, compatibility, licence checks, safe execution, metering, purchase/settlement test, creator reconciliation, dispute/audit and package revocation. |

---

## 5. Foundational 10 Skill delivery register

The Foundational 10 are shared platform Skills. Domain-specific Skills are separate specialisations and must not be counted as replacements.

| Skill ID | Canonical name | Main gap links | Minimum delivery proof | Current matrix status |
|---|---|---|---|---|
| FND-001 | Mobility Data Interpretation | GM-01, GM-03, GM-08 | Versioned package, schemas, deterministic fixtures, executed tests, provenance and limitations | Specified in architecture; package-level implementation evidence to be audited |
| FND-002 | Universal Asset Identity | GM-02, GM-12 | Identifier resolution contract, collision/ambiguity tests, confidence semantics and source traceability | Specified in architecture; package-level implementation evidence to be audited |
| FND-003 | Mobility Context Understanding | GM-03, GM-09, GM-14 | Domain/context schema, temporal and operational boundary tests, expert-reviewed examples | Specified in architecture; package-level implementation evidence to be audited |
| FND-004 | Multi-Source Evidence Analysis | GM-01, GM-08, GM-11 | Source comparison, contradiction handling, lineage and evidence integrity tests | Specified in architecture; package-level implementation evidence to be audited |
| FND-005 | Mobility Event Reasoning | GM-04, GM-10, GM-18 | Event contract, ordering/duplication/gap tests and workflow-safe outputs | Specified in architecture; package-level implementation evidence to be audited |
| FND-006 | Predictive Intelligence | GM-06, GM-07, GM-10 | Evaluation dataset rights, baseline, hold-out results, calibration, drift and abstention | Specified in architecture; model validation not demonstrated |
| FND-007 | Simulation & Scenario | GM-09, GM-14, GM-16 | Model boundary declaration, scenario fixtures, sensitivity and domain review | Specified in architecture; simulation validation not demonstrated |
| FND-008 | Human Approval & Escalation | GM-14, GM-18 | Role/authority policy, approval state machine, denial, timeout, revocation and audit tests | Specified in architecture; workflow implementation evidence to be audited |
| FND-009 | Cross-System Interoperability | GM-03, GM-04, GM-18 | Versioned contracts, authorised adapters, mapping and end-to-end exchange tests | Specified in architecture; integration evidence to be audited |
| FND-010 | Explainable Mobility Decision Support | GM-08, GM-14 | Evidence-linked explanation, uncertainty, model/Skill version and safety-boundary tests | Specified in architecture; package-level implementation evidence to be audited |

**Mandatory sequencing:** audit and complete FND-001 through FND-010 in order. Do not advance the Foundational Skill sequence by assigning a specialised domain Skill as the next foundational Skill.

---

## 6. Specialised Skills and domain traceability

Specialised Skills attach to one or more foundational capabilities and a defined domain. Their existence must be established by repository inspection, not by a proposed catalogue or an earlier conversation alone.

For every specialised Skill, maintain:
1. Canonical Skill ID, name, version and exact repository path.
2. Domain and use case; supported asset types, jurisdictions and operating context.
3. Parent Foundational Skill(s) and linked GM gap(s).
4. Inputs, outputs, schemas, source requirements and declared permissions.
5. Data/software/content licence and commercial-use permission evidence.
6. Safety limitations, prohibited uses and human review requirements.
7. Test fixture rights, test run IDs, results and reviewer.
8. Compatibility with the canonical manifest and executable Skill standard.

**Initial specialised package audit candidates** (confirm each path and current contents before marking it present):
- Mobility inspection report structuring.
- Mobility inspection findings classification.
- Mobility inspection evidence provenance validation.
- Mobility inspection consistency/contradiction detection.
- Mobility inspection risk-context escalation routing.
- Mobility inspection action/follow-up tracking (identity and package existence to be verified).
- Mobility warranty/service entitlement record structuring.
- Mobility recall/manufacturer safety notice record structuring.
- Mobility recall applicability evidence collection and human review.

These are audit candidates, not a verified complete Skills inventory. No total specialised-Skills count is asserted here.

---

## 7. Infrastructure module traceability and delivery gates

The target architecture contains 30 reconciled logical modules. Each module needs a module owner, requirements, dependency map, threat model, interfaces, acceptance tests and release evidence before implementation status can be claimed.

| Module range | Group | Principal gap families | Delivery gate |
|---|---|---|---|
| AX-M01–AX-M10 | Essential Core | GM-03, GM-05, GM-07, GM-11, GM-13, GM-14, GM-15, GM-18, GM-20 | Secure package lifecycle, permissions, runtime, evidence, testing, APIs and version control demonstrated |
| AX-M11–AX-M16 | Commercial Foundation | GM-05, GM-15, GM-19, GM-20 | Licence and ownership controls, pricing disclosure, metering, settlement reconciliation, abuse/dispute controls |
| AX-M17–AX-M24 | Advanced Intelligence | GM-01, GM-03, GM-06, GM-07, GM-09, GM-10, GM-12, GM-16, GM-19 | Evaluation, bounded orchestration, domain-aware reasoning, simulation and measured performance |
| AX-M25–AX-M30 | Global Infrastructure | GM-01, GM-03, GM-04, GM-05, GM-10, GM-11, GM-13, GM-14, GM-17, GM-20 | Governed interoperability, protocol mapping, offline/federated controls, observability and gap assurance |

Module group status in this matrix: **Specified target inventory**. Implementation status must be maintained per module, not inferred from the group or architecture.

---

## 8. Test and evidence catalogue

Create and maintain tests under the repository's approved test strategy. The following test families are mandatory planning categories; they are not a claim that tests have run.

| Test family | Applies to | Required scenarios |
|---|---|---|
| Schema and contract | All Skills, APIs, adapters | Valid/invalid payloads, missing fields, unknown fields, version compatibility, unit/time semantics |
| Data quality and provenance | GM-01, GM-03, GM-08, GM-11, GM-12 | Missing, stale, conflicting, duplicated, transformed and unauthorised data; lineage reconstruction |
| Identity resolution | GM-02, GM-12 | Duplicate IDs, collisions, ambiguous matches, source conflicts, false merge prevention |
| Permission and tenant isolation | GM-05, GM-13, GM-14, GM-15, GM-18 | Deny-by-default, cross-tenant access attempts, scope escalation, revocation and expired authority |
| Skill supply chain | GM-07, GM-13, GM-15, GM-20 | Invalid signatures/integrity, untrusted publisher, malicious dependency, licence mismatch, unsafe update |
| AI/model evaluation | GM-06, GM-07, GM-09 | Baselines, hold-out evaluation, calibration, robustness, drift, out-of-domain inputs and abstention |
| Explainability/evidence | GM-08, GM-11 | Source-to-output trace, explanation reproduction, tamper detection and export |
| Safety and human review | GM-14 | High-risk/uncertain output, blocked state, escalation, authorised approval, rejection and audit |
| Event/workflow reliability | GM-04, GM-10, GM-17, GM-18 | Ordering, duplication, retry, timeout, partial failure, compensation, offline replay and recovery |
| Interoperability/conformance | GM-03, GM-04, GM-16 | Mapping, protocol version, round-trip, semantic loss, twin metadata/state exchange |
| Usability and economics | GM-19, GM-20 | Onboarding, task completion, accessibility, cost-to-serve, metering and payout reconciliation |
| Operational resilience | GM-10, GM-13, GM-17 | Load, latency, back-pressure, backup/restore, monitoring, incident response and recovery |

Each executed test must produce an immutable test record with: test ID, commit/build, environment, fixture/data provenance and rights, preconditions, steps, expected and actual results, pass/fail, logs/artifacts, defects, reviewer and execution timestamp.

---

## 9. Data, licence and intellectual-property gate

No dataset, code, model, standard text, protocol implementation, document or other third-party material may be added, adapted or integrated unless the licence or documented permission clearly authorises the intended use, including commercial use where relevant.

- Record source URL or supplier, owner, licence/version and date checked.
- Record permitted use, redistribution, modification, commercial use, attribution and share-alike obligations.
- Treat unclear rights as **Not approved**; exclude the material until written permission or a suitable licence is confirmed.
- Do not treat a public URL, public repository or accessible dataset as permission.
- Use synthetic or explicitly licensed test fixtures where appropriate; label synthetic data clearly.
- Keep personal, confidential and security-sensitive data out of public examples and logs.

---

## 10. Domain safety boundaries

AXIS is a software intelligence and orchestration layer. It must integrate with, not replace or override, existing authorised systems and qualified decision-makers.

- Automotive: does not replace OEM safety controls, vehicle protection systems, statutory inspections or qualified technicians.
- Aviation: does not replace certified avionics, air traffic services, aircraft safety systems or authorised aviation personnel.
- Maritime: does not replace vessel navigation, safety equipment, statutory surveys or qualified maritime decisions.
- Railway: does not replace signalling, train protection, interlocking or safety-critical railway systems.
- Heavy equipment: does not override manufacturer protection controls, operator procedures or statutory inspection requirements.
- Public transport: does not replace operator control, emergency procedures or safety-critical dispatch.
- Micromobility: does not override battery protection, vehicle controls, local legal requirements or competent repair decisions.
- Battery & Energy: is a cross-domain vertical. Do not use generic universal battery safety thresholds; chemistry, pack configuration, application, sensor quality and operating context must be explicit.

All high-consequence outputs must be scoped, uncertainty-aware and routed to authorised human review where required.

---

## 11. Governance and ownership

Assign a named accountable owner for each gap, capability, module, Skill, test suite and evidence record. A single person may hold multiple roles in a small team, but approval and independent review must remain distinguishable for high-risk decisions.

Required roles:
- Product owner: scope, priority and acceptance.
- Architecture owner: module boundaries and technical consistency.
- Skill owner: package, schema, version and limitations.
- Security reviewer: threat model, security testing and remediation.
- Data/IP reviewer: rights, licence and data authority.
- Domain reviewer: domain assumptions, safety boundaries and pilot acceptance.
- Test owner: test execution and evidence integrity.
- Release approver: release gates and residual risk.

A gap can only be closed when its acceptance criteria are met, evidence is reviewed, unresolved risks are recorded and an authorised owner approves closure. Closure must be reversible if monitoring, incidents or changed standards show that the gap has reopened.

---

## 12. Immediate execution sequence

1. Freeze this matrix as the traceability baseline and record changes through version control.
2. Perform a repository inventory of all 30 modules, Foundational 10 packages, specialised Skills, schemas, tests and CI workflows.
3. Verify exact paths, manifest validity, package completeness, licensing and ownership for every Skill.
4. Mark each item using the status vocabulary in Section 2; do not infer implementation from documentation.
5. Complete FND-001 package audit and implementation plan; proceed sequentially through FND-010.
6. Define and execute the minimum P0 tests for data quality, identity, authority/tenant isolation, model reliability, provenance, cybersecurity and safety boundaries.
7. Select one bounded pilot only after data rights, partner authority, domain review, test fixtures and acceptance criteria are approved.
8. Publish a versioned evidence index and review the matrix at each release gate.

### First implementation work package

**WP-01 — Repository and Foundational 10 Audit**

Deliverables:
- Verified file inventory with exact GitHub paths and commits.
- Module-to-code map for AX-M01–AX-M30; mark modules with no code as specified only.
- Foundational Skill package checklist FND-001–FND-010.
- Specialised Skill inventory with verified package IDs and rights status.
- Test inventory distinguishing defined tests from executed tests.
- CI/build evidence and known failures.
- Gap/status dashboard with owners and next actions.

Exit criteria:
- Every one of the 20 gaps has a traceable capability, module, Skill/test path and accountable owner, or an explicit "not yet allocated" record.
- Every target module and Skill has a truthful status.
- No unlicensed material is included.
- No implementation, testing, security or domain-validation claim lacks its corresponding evidence.

---

## 13. Change control

Changes to gap definitions, capability mappings, module IDs, Foundational Skill IDs, acceptance criteria or status definitions require:
- Change rationale and affected records.
- Impact analysis across architecture, manifests, tests and pilots.
- Review by relevant owners.
- Versioned commit and change log.
- Migration notes where identifiers or contracts change.

Do not silently renumber the 30 modules or Foundational 10. Preserve historical references and record superseded mappings.

## 14. Approval and limitations

This matrix is a proposed engineering traceability baseline for review by Axis Ledger Lab Ltd. It is not a certification, regulatory opinion, safety case approval, independent audit, proof of implementation, investment offer or guarantee of commercial outcomes.

**Approval required:** product owner, architecture owner, security reviewer, data/IP reviewer and relevant domain reviewers.

**End of document.**
