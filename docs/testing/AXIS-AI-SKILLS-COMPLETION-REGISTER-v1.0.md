# AXIS Skills Catalogue — Current Completion Register v1.0

- Snapshot date: 24 December 2026
- Repository: `libanegal-ai/AXIS-AI-SKILLS-X`
- Branch: `main`
- Purpose: current repository inventory and evidence-aware implementation status.
- Status: partial implementation inventory; not a declaration that all AXIS Skills or domains are complete.

## Current detailed audit

See [AXIS AI Skills Repository-Wide Inventory Audit v1.1](AXIS-AI-SKILLS-INVENTORY-AUDIT-v1.1.md) for the current package-by-package manifest inventory, source/test presence, ten quarantined packages, rights gaps and audit limitations. The corrected Road-only inventory is linked from that report.

## 1. Current repository inventory

The repository tree contains **94 Skill package directories** across the groups below. A package directory is not automatically an approved, executable, tested, licensed or production-ready Skill.

| Group | Package directories | Source implementation present | Rights / status notes |
|---|---:|---:|---|
| Foundational | 10 | 10 | First-party implementation; CI status must be checked per commit |
| Battery & Energy | 16 | 16 | Cross-domain vertical; chemistry/application-specific controls |
| Road & Automotive | 26 | 16 | 10 specification-only packages quarantined pending rights clearance |
| Aviation | 3 | 3 | Initial domain Skills |
| Maritime | 3 | 3 | Initial domain Skills |
| Railway | 3 | 3 | Initial domain Skills |
| Heavy Equipment | 3 | 3 | Initial domain Skills |
| Public Transport | 3 | 3 | Initial domain Skills |
| Micromobility | 3 | 3 | Initial domain Skills |
| Safety & Security | 24 | 24 | Cross-domain vertical; read-only, human-reviewed decision support |
| **Total** | **94** | **84** | **10 quarantined packages have no executable source** |

All 94 directories have manifest/specification and test-related files in the current tree; the ten quarantined Road packages intentionally have no executable source. This is a filesystem inventory, not proof that every test runs or that every manifest passes the latest canonical schema.

## 2. Seven mobility domains

The six additional mobility domains now have three initial Skill packages each (18 total):

- Aviation: aircraft asset configuration; aviation maintenance evidence linking; aviation operations disruption intelligence.
- Maritime: vessel identity/voyage context; maritime port-call coordination; maritime maintenance evidence.
- Railway: rail asset condition; maintenance possession planning; service disruption intelligence.
- Heavy Equipment: asset configuration; maintenance predictive context; site utilisation.
- Public Transport: fleet availability; service performance; accessibility evidence.
- Micromobility: device identity/health; shared-fleet operations; parking/charging compliance.

Road & Automotive has 26 package directories, of which 16 have source implementations and ten remain quarantined. Battery & Energy is a cross-domain vertical, not an eighth mobility domain.

These are initial catalogue entries, not comprehensive coverage of each industry's full operational, statutory, engineering or safety requirements. Domain-specific validation and authorised integrations remain separate gates.

## 3. Cross-domain groups

### Foundational (10)
Mobility data interpretation; universal asset identity; mobility context understanding; multi-source evidence analysis; mobility event reasoning; predictive intelligence; simulation scenario intelligence; human approval/escalation; cross-system interoperability; explainable mobility decision support.

### Battery & Energy (16)
Battery identity/passport; data ingestion/normalisation; data quality; condition intelligence; diagnostic triage; degradation/remaining life; thermal context/risk escalation; charging/energy performance; compatibility/configuration; testing workflow/evidence; incident/recall; service lifecycle; warranty/insurance evidence; valuation; second-life/recycling; compliance/carbon/sustainability evidence.

### Safety & Security (24)
The current cross-domain group contains physical safety, infrastructure/digital-twin, cyber resilience, identity/access governance, environmental exposure and business-continuity Skills. These are not an eighth mobility domain and do not autonomously actuate physical systems, dispatch responders, exploit systems or make statutory decisions.

## 4. Rights-restricted Road packages

The following ten specification-only packages remain quarantined because documented rights-holder permission for the intended use has not been evidenced:

1. `skills/road/mobility-inspection-action-follow-up-tracking/`
2. `skills/road/mobility-inspection-consistency-contradiction-detection/`
3. `skills/road/mobility-inspection-evidence-provenance-validation/`
4. `skills/road/mobility-inspection-findings-classification/`
5. `skills/road/mobility-inspection-report-structuring/`
6. `skills/road/mobility-inspection-risk-context-escalation-routing/`
7. `skills/road/mobility-maintenance-history-service-record-linking/`
8. `skills/road/mobility-recall-applicability-evidence-collection-human-review/`
9. `skills/road/mobility-recall-manufacturer-safety-notice-record-structuring/`
10. `skills/road/mobility-warranty-service-entitlement-record-structuring/`

Do not copy, adapt, execute, bundle, distribute or commercially use these packages unless written permission clearly authorises the intended use. If permission is unavailable, replacements must be created from independently authored clean-room requirements without copying the restricted material.

## 5. Completion gates for each Skill

A Skill is complete only when its evidence register records:

1. First-party requirements, unique ID, named owner and intended users.
2. Manifest and input/output schemas validated against the canonical AXIS contract.
3. Source implementation with explicit permission scopes and bounded side effects.
4. Positive, negative, boundary, deterministic, security and tenant-isolation tests using synthetic fixtures.
5. CI run on the exact commit, with successful job logs and test counts.
6. Fetch-back verification of committed files and immutable package digest.
7. Licence, data rights, privacy, safety and human-review boundaries.
8. Registry/runtime integration, approval, revocation and audit tests where execution is intended.
9. Domain-expert and independent security review before production approval.

## 6. Platform-level catalogue targets

The AXIS architecture targets 30 AI Engines, 16 AI Agents, 12 Product Surfaces and 15 logical architecture layers. These are strategic architecture targets; this register does not assert that all engines, agents or surfaces are implemented. Their definitions, owners, interfaces, tests and release evidence must be maintained in the master project completion register.

## 7. Safety and evidence boundaries

- Battery intelligence integrates with existing BMS/OEM controls and does not replace them; no generic universal battery safety thresholds.
- Aviation, maritime and railway workflows do not replace certified systems, signalling, statutory inspections or accountable operators.
- Road cameras, signs and parking workflows require lawful authority, purpose limitation, privacy-by-design, access control, retention limits and human oversight; no implied autonomous enforcement.
- Use synthetic data unless intended-use rights and data-owner permission are documented.
- A hash proves integrity of the bytes hashed, not truth, origin, certification or independent verification.
- CI success is evidence for the tested commit and scope only, not production readiness or regulatory approval.

## 8. Current next priorities

1. Maintain one canonical machine-readable Skill catalogue and eliminate duplicated/ambiguous IDs.
2. Complete domain requirements and independent review for the six additional mobility domains.
3. Build and test the full 30-engine and 16-agent inventories rather than treating architecture counts as completed software.
4. Complete product-surface API integration, durable execution, marketplace/payment controls and production operations.
5. Run and archive a coherent full CI matrix against one release-candidate commit.
