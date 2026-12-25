# AXIS Battery & Energy Skills — Rights and Licence Register

**Date:** 25 December 2026  
**Repository:** `libanegal-ai/AXIS-AI-SKILLS-X`  
**Branch:** `production-readiness/axis-battery-skills-2026-12-25`  
**IP owner:** **AXIS Ledger Lab Ltd (United Kingdom)**  
**Ownership basis:** Company ownership as expressly confirmed by the company representative; documentary chain-of-title review remains a separate release gate.  
**Decision:** **NO EXTERNAL DISTRIBUTION OR COMMERCIAL RELEASE AUTHORISED**

## 1. Executive result

The repository's existing package-by-package rights audit and addendum were reviewed alongside the dataset manifest and evidence-status register.

- 16/16 Skill packages have a package-level `LICENSE` file, but these are rights-status notices, not grants of a commercial or open-source licence.
- 16/16 manifests keep commercial use disabled; all package lifecycles remain draft.
- Three packages use nested `licensing.commercialUseAllowed=false` fields: data ingestion/normalisation, data quality/evidence assessment, and identity/digital passport. Validators must read the nested field and must never interpret a missing top-level field as permission.
- The runtime dependency inventory is explicitly preliminary and direct-dependency focused; it is not a complete transitive SBOM licence clearance.
- Two battery datasets are declared CC BY 4.0 and have staging ingestion QA evidence. Dataset rights do not grant rights to AXIS code or other assets.

**Declared IP owner:** AXIS Ledger Lab Ltd, United Kingdom. The project ownership position is that the company owns the AXIS Battery & Energy Skills and the associated company-created intellectual property. This register records that ownership declaration; it does not purport to be a legal opinion or independently establish the chain of title. Signed contributor assignments/agreements and permissions for any third-party contributions must still be assembled and reviewed before external licensing or distribution.

## 2. Package-by-package rights position

All 16 packages below are blocked for external distribution and commercial use:

| # | Package | Manifest | Package notice | Decision |
|---:|---|---|---|---|
| 1 | `battery-charging-energy-performance` | `commercialUseAllowed=false` | Rights-status notice; no grant | BLOCKED |
| 2 | `battery-compatibility-configuration-assessment` | `commercialUseAllowed=false` | Rights-status notice; no grant | BLOCKED |
| 3 | `battery-compliance-carbon-sustainability-evidence` | `commercialUseAllowed=false` | Rights-status notice; no grant | BLOCKED |
| 4 | `battery-condition-intelligence` | `commercialUseAllowed=false` | Rights-status notice; no grant | BLOCKED |
| 5 | `battery-data-ingestion-normalisation` | `licensing.commercialUseAllowed=false` | Internal draft notice | BLOCKED |
| 6 | `battery-data-quality-evidence-assessment` | `licensing.commercialUseAllowed=false` | Internal draft notice | BLOCKED |
| 7 | `battery-degradation-remaining-life` | `commercialUseAllowed=false` | Rights-status notice; no grant | BLOCKED |
| 8 | `battery-diagnostic-fault-triage` | `commercialUseAllowed=false` | Rights-status notice; no grant | BLOCKED |
| 9 | `battery-identity-digital-passport` | `licensing.commercialUseAllowed=false` | Internal draft notice | BLOCKED |
| 10 | `battery-incident-recall-safety-notice-triage` | `commercialUseAllowed=false` | Rights-status notice; no grant | BLOCKED |
| 11 | `battery-second-life-recycling-pathway-assessment` | `commercialUseAllowed=false` | Rights-status notice; no grant | BLOCKED |
| 12 | `battery-service-lifecycle-record-intelligence` | `commercialUseAllowed=false` | Rights-status notice; no grant | BLOCKED |
| 13 | `battery-testing-workflow-evidence-management` | `commercialUseAllowed=false` | Rights-status notice; no grant | BLOCKED |
| 14 | `battery-thermal-context-risk-escalation` | `commercialUseAllowed=false` | Rights-status notice; no grant | BLOCKED |
| 15 | `battery-valuation-residual-value-analysis` | `commercialUseAllowed=false` | Rights-status notice; no grant | BLOCKED |
| 16 | `battery-warranty-insurance-evidence-preparation` | `commercialUseAllowed=false` | Rights-status notice; no grant | BLOCKED |

Detailed prior audit: [Commercial Rights Audit Addendum](rights/COMMERCIAL-RIGHTS-AUDIT-ADDENDUM-2026-12-25.md) and [Rights and Licensing Register](rights/RIGHTS-AND-LICENSING-REGISTER.md).

## 3. Dataset rights evidence

### NMC 58Ah prismatic cell ageing and characterisation
- DOI: [10.5281/zenodo.22301764](https://doi.org/10.5281/zenodo.22301764)
- Record: https://zenodo.org/records/22301764
- Declared licence in repository manifest: CC BY 4.0.
- Staging QA evidence: selected 3 archives / 45 CSV files; 0 structural malformed rows; 4 numeric parsing flags; 602,963 voltage outliers flagged and retained.
- No model training and no production approval.

### P45B Molicel INR21700 1S4P module measurements
- DOI: [10.5281/zenodo.18405243](https://doi.org/10.5281/zenodo.18405243)
- Record: https://zenodo.org/records/18405243
- Declared licence in repository manifest: CC BY 4.0.
- Staging QA evidence: 14 measurement runs; 22,247 rows; 30 normalised columns.
- One retained protocol exception: Run ID_13 cell-1 TH20 reached 346.192087 K (73.042087 °C), above the source protocol's 70 °C stop condition. It remains flagged for qualified review.
- No model training and no production approval.

CC BY 4.0 reuse requires attribution, a licence link and disclosure of changes. Do not imply dataset-provider endorsement. Confirm the licence against the exact source record/version at release time and preserve required notices. This dataset permission does not extend to AXIS package source, documentation, trademarks, prompts or other third-party assets.

## 4. Dependency and bundled-asset review

The existing repository document `docs/security/THIRD-PARTY-RUNTIME-LICENCES.md` is labelled preliminary and direct-dependency focused. The audit addendum records, among others, pinned `psycopg 3.2.9` and `psycopg-pool 3.2.8` as LGPL-3.0-only, and `gunicorn 23.0.0` and `jsonschema 4.23.0` as MIT. These entries are not a complete transitive dependency or redistribution review.

Before clearance, produce and review:
1. A release-commit SBOM including direct and transitive dependencies and exact versions.
2. Exact upstream licence texts and required copyright/NOTICE files.
3. Compatibility analysis for the actual distribution model (hosted service, source bundle, binary/container, marketplace package, sublicensing).
4. Inventory of copied snippets, standards extracts, images, icons, fonts, prompts, sample files and generated assets.
5. Dataset/source provenance and intended-use permissions for every shipped fixture and sample.

Do not assume an SBOM-generation workflow is equivalent to licence approval. Do not ship a component with unclear rights.

## 5. Release-blocking actions

| Action | Evidence needed to close | Reviewer |
|---|---|---|
| Verify documentary chain of title for all Skills | Company ownership declaration recorded; signed assignments/contracts or documented licences covering every contributor and intended commercial distribution must be assembled and reviewed | AXIS Ledger Lab Ltd / qualified legal reviewer |
| Review third-party code and assets | Complete release SBOM, exact licence texts, notices, compatibility decision and exception log | Software compliance reviewer |
| Approve dataset reuse in shipped product | Source-version record, attribution, CC BY 4.0 link and change disclosure | Data steward |
| Approve customer-facing legal documents | Product licence, terms, privacy notice, acceptable-use, refunds and liability terms | Qualified legal/privacy reviewer |
| Approve data governance | Data map, purposes, lawful basis where applicable, retention/deletion, access controls and processor terms | Privacy/data owner |
| Validate battery-domain claims | Representative held-out tests, acceptance criteria, limitations and signed qualified review | Independent qualified battery-domain reviewer |
| Approve production operations | Deployment record, backup/restore test, monitoring, incident response, rollback and support owner | Production operator |
| Approve commercial operations | Payment/billing, tax, usage metering, refunds and customer support readiness | Commercial/finance owner |
| Record release decision | Named approvers, evidence links and signed go/no-go | Authorised release owner |

## 6. Mandatory release controls

Until the evidence above is reviewed and an authorised release owner records a go decision:

- Keep all 16 package lifecycles at `draft`.
- Keep all 16 commercial-use flags `false`.
- Do not publish paid marketplace listings, distribute source bundles, or announce commercial availability.
- Do not merge the draft PR or deploy to production without explicit approval.
- Keep predictive, safety, compatibility, remaining-life, warranty, insurance, conformity and certification claims within validated evidence and qualified human review.
- Treat green CI as software-test evidence only; it is not independent security assurance, battery safety validation, regulatory approval, or production acceptance.

## 7. Final status

**Commercial clearance: 0/16 Skills.**  
**Rights notices/manifests checked: 16/16.**  
**Dataset staging ingestion QA: passed for 2 identified CC BY 4.0 datasets.**  
**Production approval: NO.**

The repository-side documentation records AXIS Ledger Lab Ltd (United Kingdom) as the declared company IP owner; documentary chain-of-title verification and the other release controls remain open. External legal/rights verification, qualified battery-domain review, privacy approval, production-operator acceptance and authorised release sign-off cannot be truthfully completed or signed on behalf of those reviewers. Update statuses only when the actual evidence is supplied and reviewed.
