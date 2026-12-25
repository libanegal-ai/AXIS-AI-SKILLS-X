# AXIS Battery & Energy Skills — Commercial Rights Audit Addendum

**Review date:** 2026-12-25  
**Repository:** `libanegal-ai/AXIS-AI-SKILLS-X`  
**Branch:** `production-readiness/axis-battery-skills-2026-12-25`  
**Scope:** 16 Battery & Energy Skill packages, package notices/manifests, declared runtime dependency inventory and dataset manifest  
**Decision:** **NO EXTERNAL DISTRIBUTION OR COMMERCIAL RELEASE AUTHORISED**

## 1. Executive result

A repository-level inspection was completed for all 16 Battery & Energy Skill packages.

- **16/16** packages contain a package-level `LICENSE` file.
- **16/16** package-level files are rights-status notices, not grants of an open-source or commercial licence.
- **16/16** manifests record commercial use as disabled. Most use the top-level `commercialUseAllowed` field; the data-quality, ingestion and identity packages use the nested `licensing.commercialUseAllowed` field.
- The three nested-schema packages also identify the licence as `LicenseRef-AXIS-Pending-Approval` and state that third-party materials have not been reviewed.
- All packages remain draft. No manifest or notice was changed by this audit.

**Interpretation:** package-level notices are present and consistent with a hold on distribution. They do not establish that Axis Ledger Lab Ltd owns every contribution or has authority to license every component. The user/project owner's ownership assertion is not a substitute for signed assignment, contributor permission or third-party rights evidence.

## 2. Package-by-package repository check

| # | Package | `LICENSE` file | Manifest commercial-use field | Manifest lifecycle | Audit outcome |
|---:|---|---|---|---|---|
| 1 | battery-charging-energy-performance | Present — no licence grant | `false` | draft | Blocked |
| 2 | battery-compatibility-configuration-assessment | Present — no licence grant | `false` | draft | Blocked |
| 3 | battery-compliance-carbon-sustainability-evidence | Present — no licence grant | `false` | draft | Blocked |
| 4 | battery-condition-intelligence | Present — no licence grant | `false` | draft | Blocked |
| 5 | battery-data-ingestion-normalisation | Present — internal draft notice | `licensing.commercialUseAllowed=false` | draft | Blocked |
| 6 | battery-data-quality-evidence-assessment | Present — internal draft notice | `licensing.commercialUseAllowed=false` | draft | Blocked |
| 7 | battery-degradation-remaining-life | Present — no licence grant | `false` | draft | Blocked |
| 8 | battery-diagnostic-fault-triage | Present — no licence grant | `false` | draft | Blocked |
| 9 | battery-identity-digital-passport | Present — internal draft notice | `licensing.commercialUseAllowed=false` | draft | Blocked |
| 10 | battery-incident-recall-safety-notice-triage | Present — no licence grant | `false` | draft | Blocked |
| 11 | battery-second-life-recycling-pathway-assessment | Present — no licence grant | `false` | draft | Blocked |
| 12 | battery-service-lifecycle-record-intelligence | Present — no licence grant | `false` | draft | Blocked |
| 13 | battery-testing-workflow-evidence-management | Present — no licence grant | `false` | draft | Blocked |
| 14 | battery-thermal-context-risk-escalation | Present — no licence grant | `false` | draft | Blocked |
| 15 | battery-valuation-residual-value-analysis | Present — no licence grant | `false` | draft | Blocked |
| 16 | battery-warranty-insurance-evidence-preparation | Present — no licence grant | `false` | draft | Blocked |

The three packages with nested manifest licensing metadata must be handled by tooling that reads the correct nested field; a validator that checks only the top-level field could incorrectly treat the value as missing. Do not treat a missing top-level field as permission.

## 3. Runtime dependency evidence

The repository's `docs/security/THIRD-PARTY-RUNTIME-LICENCES.md` is explicitly a **preliminary direct-dependency inventory**, not a complete transitive audit. It records:

| Distribution | Pinned version | Declared licence in repository inventory | Required follow-up |
|---|---:|---|---|
| psycopg | 3.2.9 | LGPL-3.0-only | Review actual distribution/linking and redistribution obligations; retain notices |
| psycopg-pool | 3.2.8 | LGPL-3.0-only | Review actual distribution/linking and redistribution obligations; retain notices |
| gunicorn | 23.0.0 | MIT | Collect exact upstream licence and notices |
| jsonschema | 4.23.0 | MIT | Collect exact upstream licence and notices |
| cryptography | 44.0.2 | Apache-2.0 OR BSD-3-Clause | Confirm selected licence/notice treatment for the shipped distribution |

The repository also contains `services/distributed-runtime/THIRD_PARTY_NOTICES.md`, which records pg8000 1.31.8 (BSD-3-Clause) and nats-py 2.17.0 (Apache-2.0). It notes that the referenced PyPI files lack provenance attestations.

**Open dependency work:** generate a release-specific SBOM from the exact resolved build; enumerate every transitive dependency; capture exact licence texts, copyright notices, NOTICE files, source/binary hashes and provenance; check copyleft and redistribution obligations against the actual delivery model; and have an authorised reviewer approve the disposition. A successful SBOM-generation workflow is not itself a completed legal licence review.

## 4. Dataset rights and attribution

The repository dataset manifest records two selected datasets as CC BY 4.0:

1. **NMC 58Ah prismatic cell characterisation and ageing dataset** — Zenodo DOI `10.5281/zenodo.22301764`.
2. **P45B 1S4P battery module measurement dataset** — Zenodo DOI `10.5281/zenodo.18405243`.

The manifest contains attribution text and the CC BY 4.0 licence URL. Preserve appropriate credit, link the licence, identify modifications and do not imply creator endorsement. Confirm the record's current licence/metadata and the exact downloaded files before each external release.

Dataset permissions do not grant rights to AXIS package code, schemas, documentation, brand, prompts or third-party dependencies. The two dataset QA passes are ingestion-quality evidence, not commercial rights approval, model-training approval or production approval.

## 5. Rights evidence still required

| ID | Required evidence | Responsible reviewer | Status |
|---|---|---|---|
| R-01 | Signed IP assignment/ownership records covering original code, schemas, prompts, documentation and examples | Authorised company/legal owner | Pending |
| R-02 | Contributor agreements and employer/contractor permissions for every contributor | Authorised company/legal owner | Pending |
| R-03 | Brand, logo, name and trademark-use authority | Authorised company/legal owner | Pending |
| R-04 | Complete source-level third-party asset inventory, including copied snippets, standards extracts, protocols, images, icons, fonts and documentation | Engineering + rights reviewer | Pending |
| R-05 | Release-specific complete transitive SBOM, exact licence texts, notices, hashes and provenance | Engineering/security + rights reviewer | Pending |
| R-06 | Documented commercial-use, modification, redistribution and sublicensing compatibility decision for each dependency and asset | Authorised legal/rights reviewer | Pending |
| R-07 | Approved customer-facing licence and marketplace redistribution terms | Authorised legal/business owner | Pending |
| R-08 | Dataset record recheck and attribution/change notices in the actual distribution bundle | Data owner + rights reviewer | Pending |

If any component lacks clear permission for the intended commercial use, exclude it or obtain written permission before distribution. Public availability is not permission.

## 6. Required engineering controls

1. Keep all 16 lifecycle states at `draft`.
2. Keep all 16 commercial-use permissions `false`.
3. Keep package notices that explicitly deny a licence grant until an authorised rights decision is made.
4. Add a manifest validator assertion that checks both supported schema locations and fails closed if the permission is absent, malformed or true without an approved rights record.
5. Add a release pipeline gate requiring a reviewed rights register and complete SBOM/notice bundle.
6. Re-run the rights inventory whenever package source, dependencies, datasets, examples, documentation or assets change.
7. Do not publish a marketplace listing, source archive, binary bundle or paid service based solely on this audit.

## 7. Final disposition

**Repository rights audit status: DOCUMENT CHECK COMPLETED; RIGHTS CLEARANCE NOT COMPLETED.**

The repository has package-level rights notices and explicit disabled commercial-use settings for all 16 Skills. The direct dependency inventory is preliminary and the transitive dependency/licence review remains open. Ownership, contributor, brand and third-party permission evidence remains subject to authorised documentary review.

This addendum is an engineering evidence record, not a legal opinion, licence grant, independent chain-of-title verification or commercial release approval.
