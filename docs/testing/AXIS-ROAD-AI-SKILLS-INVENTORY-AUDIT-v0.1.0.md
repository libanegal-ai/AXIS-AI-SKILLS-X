# AXIS Road & Automotive AI Skills Inventory Audit (superseded snapshot)

- Corrected snapshot date: 24 December 2026
- Repository: `libanegal-ai/AXIS-AI-SKILLS-X`
- Branch: `main`
- Scope: all Road & Automotive package manifests under `skills/road/*/manifest.json`
- Status: package-tree inventory only; not legal, safety, security or production acceptance.

> **Current authoritative audit:** [AXIS AI Skills Repository-Wide Inventory Audit v1.1](AXIS-AI-SKILLS-INVENTORY-AUDIT-v1.1.md). This file is retained for historical continuity. The earlier 17-package / 7-source count in this document was stale and is superseded by the corrected figures below.

## Corrected repository inventory

The current repository tree contains **26 Road & Automotive Skill package manifests**:
- **16 packages** contain source implementation and a Python test module.
- **10 packages** are specification-only and contain no `src/` implementation or Python test module.
- All 26 have package manifests, schemas and test-related files.
- The 10 specification-only packages remain quarantined pending written rights-holder permission.

### 16 packages with source and Python test module

1. `charging-session-context-analysis`
2. `fleet-maintenance-pattern-summary`
3. `incident-evidence-management`
4. `infrastructure-asset-intelligence`
5. `inspection-report-draft-builder`
6. `maintenance-history-record-linking`
7. `parking-management-intelligence`
8. `recall-notice-applicability-triage`
9. `road-sign-condition-triage`
10. `roadside-assistance-breakdown-coordination`
11. `traffic-data-quality-anomaly-detection`
12. `traffic-mobility-flow-intelligence`
13. `vehicle-identity-configuration-linking`
14. `vehicle-service-evidence-structuring`
15. `warranty-evidence-pack-preparation`
16. `work-zone-road-closure-intelligence`

Presence of source and a test module does not establish that the tests passed on the current snapshot commit. Run and record the relevant workflow before marking a package test-verified.

### 10 specification-only packages — quarantined

1. `mobility-inspection-action-follow-up-tracking`
2. `mobility-inspection-consistency-contradiction-detection`
3. `mobility-inspection-evidence-provenance-validation`
4. `mobility-inspection-findings-classification`
5. `mobility-inspection-report-structuring`
6. `mobility-inspection-risk-context-escalation-routing`
7. `mobility-maintenance-history-service-record-linking`
8. `mobility-recall-applicability-evidence-collection-human-review`
9. `mobility-recall-manufacturer-safety-notice-record-structuring`
10. `mobility-warranty-service-entitlement-record-structuring`

These packages contain rights notices requiring written permission for intended use. Do not copy, adapt, execute, bundle, distribute or commercially use them unless documented permission clearly authorises that use. If permission is unavailable, author an independent clean-room replacement from fresh requirements without copying or adapting restricted material.

## Road-specific boundaries

- Road camera, parking, traffic and road-sign workflows require lawful authority, purpose limitation, data minimisation, access controls, retention limits, auditability and human oversight.
- No autonomous enforcement or statutory approval is implied.
- Vehicle, road and infrastructure intelligence must not override OEM controls, traffic-control authority, statutory inspections or accountable operators.
- Use synthetic fixtures unless the data owner has documented permission for the intended use.

## Acceptance requirements

For each Road Skill, record the unique ID, owner, intended use, manifest/schema validation, source and dependency rights, permission scopes, positive/negative/boundary/security tests, exact-commit CI evidence, package digest, registry/runtime integration, audit events, human-review boundaries and domain review.

A source implementation plus a passing unit test suite is not production approval. Legal rights, domain accuracy, safety, privacy, independent security review and operational deployment are separate acceptance gates.

## Audit method and limitations

The corrected counts were derived from the current recursive Git tree by counting package-level `manifest.json` files and checking for source files and Python test modules under each package. This is a file-presence audit only. It does not execute tests, independently establish ownership, review every dependency or prove legal rights, regulatory compliance, safety assurance, security certification or production readiness.
