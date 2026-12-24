# AXIS AI Skills — Repository-Wide Inventory Audit v1.1

- Audit date: 24 December 2026
- Repository: `libanegal-ai/AXIS-AI-SKILLS-X`
- Branch inspected: `main`
- Snapshot commit: `fa7098c01bd01d63c21cb452dfce893cd1eef5a1`
- Scope: all package manifests under `skills/*/*/manifest.json`
- Method: recursive Git tree inventory; package-level presence checks for source, Python test modules, schemas, manifest, Skill instructions, licence and permission-notice files.
- Status: repository inventory audit only; not a production, safety, security, legal, regulatory or independent quality acceptance.

## 1. Executive result

<summary>
The repository contains **94 Skill packages**:
- **84 packages (89.4%)** have an executable source file and a Python test module.
- **10 packages (10.6%)** are specification-only and have no executable source or Python test module; they remain quarantined pending written rights-holder permission.
- **94/94** have a `manifest.json`.
- **94/94** have a package-level `schemas/` directory.
- **94/94** have a `tests/` directory, but the ten quarantined packages contain declarative test cases rather than executable Python tests.
</summary>

**Important:** 84 means source and test files are present. It does not mean all 84 tests passed on the snapshot commit, the package licences have been fully reviewed, every schema is valid against the canonical runtime contract, or the Skills are production-ready. **Formally accepted/production-approved Skills are not established by this inventory audit.**

## 2. Inventory by catalogue group

| Catalogue group | Packages | Source + Python test module | Specification-only |
|---|---:|---:|---:|
| Foundational | 10 | 10 | 0 |
| Battery & Energy | 16 | 16 | 0 |
| Road & Automotive | 26 | 16 | 10 |
| Aviation | 3 | 3 | 0 |
| Maritime | 3 | 3 | 0 |
| Railway | 3 | 3 | 0 |
| Heavy Equipment | 3 | 3 | 0 |
| Public Transport | 3 | 3 | 0 |
| Micromobility | 3 | 3 | 0 |
| Safety & Security | 24 | 24 | 0 |
| **Total** | **94** | **84** | **10** |

Battery & Energy is a cross-domain vertical, not an eighth mobility domain. Safety & Security is also cross-cutting, not an additional mobility domain.

## 3. Package-level inventory

Every package listed below was identified by a package-level `manifest.json` in the inspected repository tree.

### Foundational — 10/10 source + Python test module
- `cross-system-interoperability`
- `explainable-mobility-decision-support`
- `human-approval-escalation`
- `mobility-context-understanding`
- `mobility-data-interpretation`
- `mobility-event-reasoning`
- `multi-source-evidence-analysis`
- `predictive-intelligence`
- `simulation-scenario-intelligence`
- `universal-asset-identity`

### Battery & Energy — 16/16 source + Python test module
- `battery-charging-energy-performance`
- `battery-compatibility-configuration-assessment`
- `battery-compliance-carbon-sustainability-evidence`
- `battery-condition-intelligence`
- `battery-data-ingestion-normalisation`
- `battery-data-quality-evidence-assessment`
- `battery-degradation-remaining-life`
- `battery-diagnostic-fault-triage`
- `battery-identity-digital-passport`
- `battery-incident-recall-safety-notice-triage`
- `battery-second-life-recycling-pathway-assessment`
- `battery-service-lifecycle-record-intelligence`
- `battery-testing-workflow-evidence-management`
- `battery-thermal-context-risk-escalation`
- `battery-valuation-residual-value-analysis`
- `battery-warranty-insurance-evidence-preparation`

### Road & Automotive — 26 total; 16 source + Python test module; 10 quarantined
Source and Python test module present:
- `charging-session-context-analysis`
- `fleet-maintenance-pattern-summary`
- `incident-evidence-management`
- `infrastructure-asset-intelligence`
- `inspection-report-draft-builder`
- `maintenance-history-record-linking`
- `parking-management-intelligence`
- `recall-notice-applicability-triage`
- `road-sign-condition-triage`
- `roadside-assistance-breakdown-coordination`
- `traffic-data-quality-anomaly-detection`
- `traffic-mobility-flow-intelligence`
- `vehicle-identity-configuration-linking`
- `vehicle-service-evidence-structuring`
- `warranty-evidence-pack-preparation`
- `work-zone-road-closure-intelligence`

Specification-only; no `src/` implementation or Python test module; written rights permission required before reuse:
- `mobility-inspection-action-follow-up-tracking`
- `mobility-inspection-consistency-contradiction-detection`
- `mobility-inspection-evidence-provenance-validation`
- `mobility-inspection-findings-classification`
- `mobility-inspection-report-structuring`
- `mobility-inspection-risk-context-escalation-routing`
- `mobility-maintenance-history-service-record-linking`
- `mobility-recall-applicability-evidence-collection-human-review`
- `mobility-recall-manufacturer-safety-notice-record-structuring`
- `mobility-warranty-service-entitlement-record-structuring`

### Aviation — 3/3 source + Python test module
- `aircraft-asset-configuration-intelligence`
- `aviation-maintenance-evidence-linking`
- `aviation-operations-disruption-intelligence`

### Maritime — 3/3 source + Python test module
- `maritime-maintenance-evidence`
- `maritime-port-call-coordination`
- `vessel-identity-voyage-context`

### Railway — 3/3 source + Python test module
- `rail-asset-condition-intelligence`
- `railway-maintenance-possession-planning`
- `railway-service-disruption-intelligence`

### Heavy Equipment — 3/3 source + Python test module
- `heavy-equipment-asset-configuration`
- `heavy-equipment-maintenance-predictive-context`
- `heavy-equipment-site-utilisation`

### Public Transport — 3/3 source + Python test module
- `public-transport-accessibility-evidence`
- `public-transport-fleet-availability`
- `public-transport-service-performance`

### Micromobility — 3/3 source + Python test module
- `micromobility-device-identity-health`
- `micromobility-parking-charging-compliance`
- `micromobility-shared-fleet-operations`

### Safety & Security — 24/24 source + Python test module
- `backup-recovery-resilience-assurance`
- `business-continuity-dependency-intelligence`
- `contractor-work-permit-safety`
- `critical-utility-resilience`
- `crowd-safety-density-assessment`
- `cyber-asset-inventory-intelligence`
- `emergency-evacuation-readiness`
- `environmental-exposure-risk-assessment`
- `fire-life-safety-readiness`
- `human-safety-hazard-intake-triage`
- `identity-access-governance-review`
- `infrastructure-asset-identity-registry`
- `infrastructure-digital-twin-state-reconciliation`
- `infrastructure-maintenance-lifecycle-intelligence`
- `infrastructure-spatial-topology-mapping`
- `infrastructure-telemetry-data-quality`
- `infrastructure-utility-dependency-impact`
- `lone-worker-checkin-assurance`
- `physical-access-control-review`
- `secure-configuration-posture-review`
- `security-event-evidence-correlation`
- `security-incident-evidence-triage`
- `structural-asset-condition-risk`
- `vulnerability-exposure-prioritisation`

## 4. Rights and licence findings

- The ten Road specification-only packages contain explicit rights notices. They remain excluded from implementation, execution, adaptation, bundling, distribution and commercial use until written permission clearly authorises the intended use.
- Package-level `LICENSE` files are present for all 16 Battery & Energy packages, all 10 Foundational packages and 25 of the 26 Road packages. Presence of a licence file is not itself a legal review; its text, authorship, scope, dependencies and compatibility must be checked.
- The 18 initial Skills across Aviation, Maritime, Railway, Heavy Equipment, Public Transport and Micromobility, and the 24 Safety & Security Skills, do not have package-level `LICENSE` files in the inspected tree. Their intended rights basis and redistribution/commercial-use permissions must be explicitly documented before public or commercial distribution.
- The 10 quarantined Road packages have `docs/permissions.md`; this is a rights restriction/notice, not permission to use them.
- Do not infer permission from public GitHub availability. Review code, datasets, standards, SDKs, examples and other dependencies separately.

## 5. What is and is not verified

| Check | Result from this audit |
|---|---|
| Package manifest present | 94/94 |
| Package schemas directory present | 94/94 |
| Tests directory present | 94/94 |
| Executable source file present | 84/94 |
| Python test module present | 84/94 |
| Specification-only packages identified | 10/94 |
| All tests passed on this snapshot commit | NOT VERIFIED by this tree audit |
| Every manifest/schema passes canonical validation | NOT VERIFIED |
| Licence and commercial-use rights fully cleared | NOT VERIFIED |
| Runtime/registry integration accepted for every Skill | NOT VERIFIED |
| Domain expert validation completed for every Skill | NOT VERIFIED |
| Independent security review completed for every Skill | NOT VERIFIED |
| Production approval for all Skills | NOT ESTABLISHED |

## 6. Completion gate per Skill

A Skill may be marked **ENGINEERING-ACCEPTED** only after all applicable evidence is linked to the exact release commit:

1. Unique Skill ID, first-party requirements, accountable owner and intended use.
2. Manifest and input/output schemas pass canonical validation.
3. Source implementation is independently authored or has documented rights for the intended use.
4. Explicit permission scopes, prohibited actions and bounded side effects.
5. Positive, negative, boundary, deterministic, malformed-input and security tests.
6. Tenant-isolation and privacy tests where applicable.
7. CI run and successful logs tied to the exact commit SHA.
8. Package digest and fetch-back verification.
9. Runtime/registry, approval, revocation and audit tests where execution is intended.
10. Domain review and human approval boundaries for safety-sensitive outputs.

**PRODUCTION-APPROVED** is a separate status requiring operational integration, production controls, competent domain review and independent security/privacy assurance. A source file and passing unit tests alone cannot satisfy it.

## 7. Corrections and audit limitations

This audit supersedes earlier conflicting Road inventory figures in the older Road-only audit document. The current repository tree shows **26 Road package manifests, 16 with source and Python test modules, and 10 specification-only packages**. The older Road-only document's 17/7 count is stale and must not be used for current totals.

This was a repository-tree presence audit. It did not execute all 84 test modules, inspect every line of every package, validate every licence or dependency, test real hardware, establish regulatory compliance, perform penetration testing or deploy the platform. A follow-up CI matrix and package-by-package rights/domain review are required before any higher completion claim.
