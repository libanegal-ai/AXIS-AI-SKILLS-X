# AXIS Battery & Energy Skills — Release Candidate 0.2.0

- Repository: `libanegal-ai/AXIS-AI-SKILLS-X`
- Base branch: `main`
- Candidate branch: `release/axis-battery-skills-0.2.0`
- Prepared: 25 December 2026
- Status: **DRAFT — NOT APPROVED FOR PRODUCTION OR COMMERCIAL DISTRIBUTION**
- Scope: the 16 Battery & Energy packages under `skills/battery-energy/`

## 1. Purpose and release decision

This document establishes a controlled release-candidate work plan for the 16 AXIS Battery & Energy Skills. It does not claim that implementation, testing, licensing, safety review, regulatory review, deployment or commercial release is complete.

The repository inventory audit dated 24 December 2026 reports source implementation and Python test-module presence for 16/16 Battery & Energy packages. Presence is not proof that tests pass on this candidate commit or that the packages meet production acceptance criteria.

**Current decision: HOLD.** Keep the Skills in draft/reference status until every applicable gate in this document has evidence tied to one release commit and the required human approvals have been recorded.

## 2. Package inventory in scope

The following 16 package directories are in scope:

1. `battery-identity-digital-passport`
2. `battery-data-ingestion-normalisation`
3. `battery-data-quality-evidence-assessment`
4. `battery-condition-intelligence`
5. `battery-diagnostic-fault-triage`
6. `battery-degradation-remaining-life`
7. `battery-thermal-context-risk-escalation`
8. `battery-charging-energy-performance`
9. `battery-compatibility-configuration-assessment`
10. `battery-testing-workflow-evidence-management`
11. `battery-service-lifecycle-record-intelligence`
12. `battery-incident-recall-safety-notice-triage`
13. `battery-warranty-insurance-evidence-preparation`
14. `battery-valuation-residual-value-analysis`
15. `battery-second-life-recycling-pathway-assessment`
16. `battery-compliance-carbon-sustainability-evidence`

## 3. Supplied repository evidence

The repository-wide inventory audit records:

- 16/16 Battery & Energy package directories have a manifest, schemas directory, tests directory, executable source file and Python test module.
- Package-level `LICENSE` files are present for all 16 Battery & Energy packages.
- The audit is a tree/presence inspection. It does not establish that every test passes, every schema validates, all code has been independently reviewed, or all rights have been cleared.
- The audit snapshot commit is `fa7098c01bd01d63c21cb452dfce893cd1eef5a1`.

Relevant evidence:
- `docs/testing/AXIS-AI-SKILLS-INVENTORY-AUDIT-v1.1.md`
- `docs/testing/AXIS-AI-SKILLS-COMPLETION-REGISTER-v1.0.md`

## 4. Manifest and identity normalisation

The inspected package manifests currently use more than one manifest shape and Skill-ID convention. Three inspected packages use the newer `manifestVersion` / `skill.id` structure; the remaining Battery & Energy manifests use legacy fields such as `skill_id`, `name`, `status` and `entrypoint`.

The three newer-style package IDs observed are:

- `axis.battery.data-ingestion-normalisation`
- `axis.battery.data-quality-evidence-assessment`
- `axis.battery.identity-digital-passport`

The legacy manifests use the `AX-BAT-xx` convention. Before changing identifiers, create a canonical mapping table preserving every existing ID as a backward-compatible alias. Do not silently rename IDs or break consumers.

Required migration deliverables:

1. A versioned canonical manifest schema and validator.
2. A complete old-ID to canonical-ID mapping for all 16 Skills.
3. Explicit package API/input/output schema compatibility tests.
4. A migration note and deprecation policy for legacy fields.
5. A package-by-package diff review before any manifest rewrite.

No package manifest is rewritten by this document.

## 5. Rights and commercial-use gate

The inspected manifests state that commercial use is not allowed or remains pending documented permission. At least the inspected newer manifests use `LicenseRef-AXIS-Pending-Approval`, with `commercialUseAllowed: false` and third-party review not completed.

The package-level `LICENSE` files are rights-status notices, not commercial licences. Their presence must not be interpreted as permission to copy, modify, distribute, sublicense, sell or commercially exploit the packages.

**Release block:** Do not publish paid Skills, bundle them into a paid product, sublicense them, or distribute derivatives until the rights holder has issued a clear written licence for the intended acts and territories and a qualified reviewer has checked third-party code, dependencies, datasets, standards-derived material and notices.

This candidate does not alter ownership assertions, licence text or commercial-use flags.

## 6. Required verification gates

| Gate | Required evidence | Current status |
|---|---|---|
| Package inventory | 16 package paths reconciled with catalogue | Inventory evidence available; recheck at candidate SHA |
| Canonical manifests | All 16 validate against one approved schema | Open |
| Stable identifiers | Canonical ID map and alias tests | Open |
| Source quality | Review of each entrypoint and bounded side effects | Open |
| Automated tests | Positive, negative, boundary, malformed-input and deterministic tests | Open; run at candidate SHA required |
| Tenant isolation | Cross-tenant access-denial tests where applicable | Open |
| Security | Dependency, secrets, input validation and threat review | Open |
| Data rights | Intended-use permissions for every source/dependency | Open |
| Commercial licence | Explicit distribution and commercial grant | Blocked |
| Battery domain review | Chemistry/application-specific review by qualified people | Open |
| Safety boundaries | Escalation, no unsafe actuation, no generic universal thresholds | Open |
| Runtime integration | Registry, approval, revocation and audit tests where applicable | Open |
| Release integrity | Commit SHA, package digests and fetch-back verification | Open |
| Operations | Monitoring, incident handling, rollback and support ownership | Open |

A gate may only be marked passed when its evidence is linked to the exact release commit and reviewed by its accountable owner.

## 7. Evidence classification for Skill outputs

All Skills must distinguish:

- **SUPPLIED EVIDENCE** — data, documents or observations supplied by an authorised source, retaining provenance.
- **VERIFIED-BY-SOURCE** — a specific claim corroborated by an identifiable authoritative source or completed test. Presence alone is not verification.
- **ESTIMATE** — a calculation or approximation with disclosed inputs, assumptions and uncertainty.
- **PREDICTIVE** — a model-derived forecast with limits and uncertainty.
- **RECOMMENDATION** — a decision-support suggestion, not an instruction to actuate equipment.
- **HUMAN-APPROVED** — a decision explicitly reviewed and approved by an accountable qualified person.

Missing, conflicting, stale, uncalibrated or implausible measurements must be flagged rather than silently repaired. Original values, units, timestamps, source identifiers and transformation history must remain traceable.

## 8. Battery safety and professional review boundaries

AXIS is decision-support software. It does not replace a battery management system (BMS), protection electronics, manufacturer safety controls, accredited testing laboratories, qualified technicians, emergency services or regulatory authorities.

- Do not define generic universal battery safety thresholds.
- Interpret values in the context of chemistry, pack design, operating conditions, manufacturer guidance and applicable jurisdiction.
- Escalate thermal events, suspected damage, conflicting safety-critical measurements and recall concerns to qualified personnel.
- Do not autonomously charge, discharge, isolate, repair, certify or return a battery to service.
- Do not claim laboratory validation, certification or regulatory compliance without the corresponding evidence.

## 9. Test and acceptance sequence

1. Freeze the candidate commit and record its SHA.
2. Validate all 16 manifests and referenced JSON schemas against the canonical contract.
3. Execute all 16 package test suites and the repository-wide CI matrix on the same SHA.
4. Add or verify negative, boundary, malformed-input, deterministic and tenant-isolation tests.
5. Review every dependency and licence for the intended use.
6. Obtain qualified battery-domain and independent security/privacy reviews.
7. Record evidence, reviewers, decisions and residual risks in the release register.
8. Only then consider a production release decision. Commercial publication remains blocked until the rights gate is passed.

## 10. Release status vocabulary

- `DRAFT`: work in progress; not approved.
- `ENGINEERING-REVIEW`: implementation and tests submitted for review.
- `ENGINEERING-ACCEPTED`: applicable engineering gates passed with evidence tied to the release SHA.
- `PRODUCTION-APPROVED`: separate operational, safety, privacy and security acceptance completed.
- `COMMERCIAL-APPROVED`: intended distribution and commercial rights explicitly documented and reviewed.

Do not infer one status from another. Passing CI alone does not establish production or commercial approval.

## 11. Preliminary static code-review findings

A limited source inspection was performed against files fetched from `main`. This is static inspection only; no test suite was executed in this review. These are findings to reproduce with regression tests before changing release status.

| Package | Observed code path | Finding | Required action |
|---|---|---|---|
| `battery-condition-intelligence` | `src/condition.py` | Numeric SOC/SOH/SOP values are type-checked, but the implementation does not explicitly reject non-finite floating-point values such as NaN. A NaN SOC/SOH can bypass ordinary range comparisons. | Reject non-finite values before range checks; add NaN and positive/negative infinity tests. |
| `battery-degradation-remaining-life` | `src/degradation.py` | Rated and measured capacities are checked for numeric/positive values but not explicitly for finiteness. NaN can bypass a `<= 0` check; infinity can enter retention and trend calculations. | Require finite numeric inputs for rated capacity, measured capacity and relevant numeric policy fields; add boundary tests. |
| `battery-thermal-context-risk-escalation` | `src/thermal.py` | Temperature and caller review threshold checks do not explicitly require finite values. Non-finite values can contaminate Celsius conversion or suppress threshold comparisons. | Reject non-finite temperatures and thresholds; validate policy and observation object types; add regression tests. |
| `battery-charging-energy-performance` | `src/charging.py` | Delivered and input energy checks reject booleans and negative values but do not explicitly reject NaN or infinity. These can flow into arithmetic and output. | Require finite non-negative energy values and test NaN/infinity cases. |

These findings do not establish exploitability in every deployment path; they identify defensive-validation gaps in the fetched reference entrypoints. JSON Schema validation is useful but must not replace runtime validation at the Skill boundary.

Additional review notes:
- The compatibility assessment contains an explicit finite-number helper for its principal numeric comparisons; retain this as a pattern and check all optional numeric fields consistently.
- The newer identity, ingestion and quality manifests declare the publisher and execution contracts in a different structure from the legacy manifests. The newer manifests also explicitly mark commercial use false and third-party review incomplete.
- The inspected package-level rights notices are not licences and do not authorise external or commercial use.

**Status of these findings: OPEN — not fixed, not regression-tested, not independently reviewed.**

## 12. Decision

**Release Candidate 0.2.0 remains DRAFT / HOLD.** This change adds a release-control document only. It does not rewrite package code or manifests, change licences, grant commercial rights, certify battery safety, or approve deployment.
