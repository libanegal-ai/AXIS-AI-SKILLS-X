# AXIS Road & Automotive AI Skills Inventory Audit

- Audit date: 24 December 2026
- Repository: `libanegal-ai/AXIS-AI-SKILLS-X`
- Branch inspected: `main`
- Scope: `skills/road/`, Road & Automotive domain package, and related conformance workflows
- Status: Repository inventory audit; not a legal opinion, safety assessment, security certification, or production-readiness approval.

## Executive result

The repository contains **17 Road Skill package directories**:

- **7 packages contain executable Python source and automated tests.**
- **10 packages are documentation/specification packages only**; they contain manifests, schemas, guidance and declarative test cases, but no executable `src/` implementation or automated Python test module.
- All 10 documentation-only packages contain rights notices stating that no reuse, adaptation, distribution or commercial-use permission is granted pending written rights-holder approval. They must not be copied, adapted, bundled, executed as code, redistributed or commercially used until documented permission is obtained.
- This audit did not change, execute or adapt any of those 10 restricted packages.

## Package inventory

| Skill package | Repository implementation observed | Audit classification |
|---|---|---|
| `vehicle-identity-configuration-linking` | `src/skill.py`, tests, schemas, manifest | Executable; CI previously passed 4 tests |
| `vehicle-service-evidence-structuring` | `src/skill.py`, tests, schemas, manifest | Executable; CI previously passed 3 tests |
| `fleet-maintenance-pattern-summary` | `src/skill.py`, tests, schemas, manifest | Executable; CI previously passed 3 tests |
| `recall-notice-applicability-triage` | `src/skill.py`, tests, schemas, manifest | Executable; CI previously passed 2 tests |
| `warranty-evidence-pack-preparation` | `src/skill.py`, tests, schemas, manifest | Executable; CI previously passed 2 tests |
| `charging-session-context-analysis` | `src/skill.py`, tests, schemas, manifest | Executable; CI previously passed 4 tests |
| `road-sign-condition-triage` | `src/triage.py`, tests, schemas, manifest, own workflow | Executable; CI previously passed 10 tests |
| `mobility-inspection-action-follow-up-tracking` | Manifest, schemas, `SKILL.md`, docs, examples, YAML test cases; no `src/` | Specification only; rights approval pending |
| `mobility-inspection-consistency-contradiction-detection` | Manifest, schemas, `SKILL.md`, docs, examples, YAML test cases; no `src/` | Specification only; rights approval pending |
| `mobility-inspection-evidence-provenance-validation` | Manifest, schemas, `SKILL.md`, docs, examples, YAML test cases; no `src/` | Specification only; rights approval pending |
| `mobility-inspection-findings-classification` | Manifest, schemas, `SKILL.md`, docs, examples, YAML test cases; no `src/` | Specification only; rights approval pending |
| `mobility-inspection-report-structuring` | Manifest, schemas, `SKILL.md`, docs, examples, YAML test cases; no `src/` | Specification only; rights approval pending |
| `mobility-inspection-risk-context-escalation-routing` | Manifest, schemas, `SKILL.md`, docs, examples, YAML test cases; no `src/` | Specification only; rights approval pending |
| `mobility-maintenance-history-service-record-linking` | Manifest, schemas, `SKILL.md`, docs, examples, YAML test cases; no `src/` | Specification only; rights approval pending |
| `mobility-recall-applicability-evidence-collection-human-review` | Manifest, schemas, `SKILL.md`, docs, examples, YAML test cases; no `src/` | Specification only; rights approval pending |
| `mobility-recall-manufacturer-safety-notice-record-structuring` | Manifest, schemas, `SKILL.md`, docs, examples, YAML test cases; no `src/` | Specification only; rights approval pending |
| `mobility-warranty-service-entitlement-record-structuring` | Manifest, schemas, `SKILL.md`, docs, examples, YAML test cases; no `src/` | Specification only; rights approval pending |

## Test evidence

### Six executable Skills

Workflow: `.github/workflows/road-automotive-skills-conformance.yml`

- Run: [51594499029](https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51594499029)
- Result: success
- Tests: 18/18 passed across six matrix jobs.

### Road sign Skill

Workflow: `.github/workflows/road-signs-conformance.yml`

- Run: [51592821171](https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51592821171)
- Result: success
- Tests: 10/10 passed.

These results establish that the listed tests passed in GitHub Actions. They do not establish production readiness, legal permission, safety certification, regulatory compliance, real-world accuracy, or integration with live vehicle/road infrastructure.

## Separate Road services

The repository also contains Road services outside `skills/road/`, including asset identity/configuration, vehicle data ingestion and repository, diagnostic triage, predictive maintenance, maintenance workflow, road-sign intelligence and roadside camera operations. These are service implementations, not additional Skill package directories, and must not be double-counted as Skills.

The Road domain package also contains proposed capability specifications and acceptance criteria. A specification or proposed capability is not evidence of an implemented service or executable Skill.

## Rights and reuse gate

The 10 specification-only packages have rights-status notices explicitly withholding permission pending written approval. Their public presence in GitHub is not a licence. Do not reuse their wording, schemas, examples, tests or other package contents in a new implementation unless the applicable rights holder grants documented permission covering the intended use.

If work must proceed before that permission is obtained, create a separately authored first-party implementation from a fresh requirements definition, without copying or adapting the restricted package materials. Use synthetic test fixtures and review any third-party dependencies separately.

## Recommended next engineering sequence

1. Maintain the seven existing executable packages and rerun their conformance suites after any changes.
2. Keep the 10 specification-only packages quarantined from execution, distribution and commercial use pending documented rights clearance.
3. Define a clean-room requirements baseline for the next Road Skill, starting with inspection report structuring or maintenance-history linking, and record its distinct inputs, outputs, permissions, failure cases and human-review boundaries.
4. Add executable source, schema validation, unit tests, negative/security tests and a dedicated CI workflow for each newly authored Skill.
5. Only then connect approved Skills to the AXIS registry/runtime, with tenant-bound permissions, human approval where required, durable audit and sandbox controls.

## Audit limitations

This was a repository-tree and selected manifest/rights-file inspection. It did not independently establish authorship or ownership, review every line of every file, run all repository workflows, validate every schema, conduct penetration testing, connect physical hardware, or perform a live production deployment.
