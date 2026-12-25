# AXIS Battery & Energy Skills — Rights and Licence Register

**Date:** 25 December 2026  
**Repository:** `libanegal-ai/AXIS-AI-SKILLS-X`  
**Working branch:** `production-readiness/axis-battery-skills-2026-12-25`  
**Status:** Evidence register prepared; commercial rights approval remains open.

## 1. Purpose and decision rule

This register records the rights evidence currently identified for the AXIS Battery & Energy Skills workstream. It is not a legal opinion, chain-of-title certificate, or permission to publish or sell.

A component may be marked commercially cleared only when the intended use is supported by documented rights, compatible licence terms, and any required approvals. Public availability alone is not permission. If a licence or permission is unclear, the component is **not approved for commercial use** until resolved.

## 2. AXIS package scope

The workstream contains these 16 Skill packages:

1. `battery-charging-energy-performance`
2. `battery-compatibility-configuration-assessment`
3. `battery-compliance-carbon-sustainability-evidence`
4. `battery-condition-intelligence`
5. `battery-data-ingestion-normalisation`
6. `battery-data-quality-evidence-assessment`
7. `battery-degradation-remaining-life`
8. `battery-diagnostic-fault-triage`
9. `battery-identity-digital-passport`
10. `battery-incident-recall-safety-notice-triage`
11. `battery-second-life-recycling-pathway-assessment`
12. `battery-service-lifecycle-record-intelligence`
13. `battery-testing-workflow-evidence-management`
14. `battery-thermal-context-risk-escalation`
15. `battery-valuation-residual-value-analysis`
16. `battery-warranty-insurance-evidence-preparation`

The owner's statement that Axis Ledger Lab Ltd owns the Skills IP and authorises internal engineering is recorded as an owner assertion. It is not independently verified evidence of assignment, contributor consent, or authority to license every code, document, brand asset, and third-party contribution.

## 3. Dataset rights evidence identified

### 3.1 NMC 58Ah prismatic cell ageing and characterisation

- DOI: [10.5281/zenodo.22301764](https://doi.org/10.5281/zenodo.22301764)
- Record: https://zenodo.org/records/22301764
- Declared licence: CC BY 4.0.
- QA evidence: selected subset of 3 archives / 45 CSV files; structural malformed rows: 0; numeric parsing flags: 4; voltage outliers flagged and retained: 602,963.
- Permitted reuse is subject to CC BY 4.0 conditions, including attribution, licence link, and disclosure of changes.
- QA is ingestion/structure evidence only. It is not model validation, safety validation, or production approval.

### 3.2 P45B Molicel INR21700 1S4P module measurements

- DOI: [10.5281/zenodo.18405243](https://doi.org/10.5281/zenodo.18405243)
- Record: https://zenodo.org/records/18405243
- Declared licence: CC BY 4.0.
- QA evidence: 14 measurement runs; 22,247 rows; 30 columns.
- One retained quality flag: Run ID_13 cell-1 TH20 reached 346.192087 K (73.042087 °C), above the source protocol's 70 °C stop condition. It remains flagged for qualified review.
- Evidence scope is one laboratory 1S4P module. Do not infer pack, fleet, or universal battery behaviour from it.
- QA is ingestion/structure evidence only. It is not model validation, safety validation, or production approval.

### Dataset conditions

CC BY 4.0 supports commercial reuse and adaptation subject to its conditions. Preserve attribution, link the licence, and identify modifications. Do not imply dataset-provider endorsement. Dataset rights do not grant rights to AXIS package code, contributor work, trademarks, or other assets.

## 4. Required repository-wide rights inventory

The following checks must be completed against the exact release commit before any commercial clearance:

| Area | Required evidence | Current status |
|---|---|---|
| Skill source code (all 16) | Author/contributor list; signed assignment or licence; third-party code scan | Open |
| Documentation and prompts | Authorship and permission record; third-party text/source attribution | Open |
| Brand, names, logos and artwork | Ownership or written licence; trademark/conflict review | Open |
| Dependencies and SDKs | Complete SBOM; per-dependency licence; notice and attribution obligations | Open |
| Datasets and sample files | Source, exact version, licence, attribution, modifications, permitted use | Partially evidenced for the two datasets above |
| Test fixtures and synthetic examples | Origin, generation method, and confirmation no restricted source material is embedded | Open |
| Marketplace packaging | Confirmation redistribution, sublicensing, hosted use and paid access are permitted | Open |
| Customer-provided data | Contractual permission, purpose limitation, retention/deletion and processor terms | Open |

Do not mark an item clear based only on a package manifest, repository visibility, a successful build, or an SBOM being generated. Review the actual licence text and the actual files included in the release artifact.

## 5. Release-blocking actions and evidence owners

| Action | Evidence required to close | Responsible reviewer |
|---|---|---|
| Confirm chain of title for all 16 Skills | Signed assignment/contract or documented licence covering contributors and intended commercial distribution | IP owner / qualified legal reviewer |
| Complete dependency licence review | SBOM plus licence texts, notices, compatibility decision and exception log | Software compliance reviewer |
| Confirm dataset attribution in shipped artefacts | Dataset citations, CC BY 4.0 link, change notices and source-version record | Data steward |
| Approve customer-facing terms | Product licence, terms of service, privacy notice, acceptable-use, refunds and liability wording | Qualified legal/privacy reviewer |
| Approve data governance | Data map, purposes, lawful basis where applicable, retention/deletion, access controls and processor terms | Privacy/data owner |
| Validate battery-domain claims | Qualified expert review, representative held-out tests, limitations and documented acceptance criteria | Independent qualified battery-domain reviewer |
| Approve production operations | Deployment record, backup/restore test, monitoring, incident response, rollback and support ownership | Production operator |
| Approve commercial operations | Payment/billing, tax handling, usage metering, refunds and customer support readiness | Commercial/finance owner |
| Make release decision | Named approvers, evidence links, signed go/no-go decision | Authorised release owner |

## 6. Current release controls

Until the above evidence is reviewed and the authorised release owner records a go decision:

- Keep all 16 package lifecycle states at `draft`.
- Keep `commercialUseAllowed: false`.
- Do not publish paid marketplace listings or announce commercial availability.
- Do not merge the draft pull request or deploy to production without explicit approval.
- Keep predictive, safety, compatibility, remaining-life, warranty, insurance, conformity and certification claims within validated evidence and qualified human review.
- Do not represent successful CI or dataset QA as independent security assurance, battery safety validation, regulatory approval, or production readiness.

## 7. Current conclusion

The available evidence supports successful software workflow checks and ingestion QA for the two identified CC BY 4.0 datasets. It does **not** yet establish complete commercial rights clearance for all 16 Skills or all bundled assets.

**Commercial release status: NOT CLEARED.**  
**Reason:** chain-of-title, repository-wide third-party licence review, legal/privacy approvals, qualified domain validation, operational readiness and named release sign-off remain outstanding.

This register is designed to make those remaining actions auditable. Update each status only when the cited evidence has actually been reviewed.
