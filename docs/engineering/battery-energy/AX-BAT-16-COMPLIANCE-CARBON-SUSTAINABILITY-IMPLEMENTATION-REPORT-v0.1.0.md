# AX-BAT-16 — Battery Compliance, Carbon & Sustainability Evidence
Implementation report v0.1.0  
Date: 23 December 2026  
Status: Draft reference implementation; GitHub Actions conformance passed.

## Regulatory and standards alignment framework

This implementation organises evidence against a maintained, versioned obligation register. It does not independently decide whether a law applies or certify compliance.

### United Kingdom
- Great Britain: Batteries and Accumulators (Placing on the Market) Regulations 2008, as amended; Waste Batteries and Accumulators Regulations 2009, as amended; current producer-responsibility and market-placement guidance.
- Northern Ireland: assess the EU Batteries Regulation and applicable NI implementing rules separately from Great Britain.
- Official guidance: https://www.gov.uk/guidance/batteries
- Producer responsibility: https://www.gov.uk/guidance/waste-batteries-producer-responsibility

### European Union
- Regulation (EU) 2023/1542 concerning batteries and waste batteries, with category-specific requirements and phased dates.
- The Battery Regulation covers battery sustainability, safety, labelling, information, due diligence, producer responsibility, waste collection and treatment. Battery-passport information begins from February 2027, but not all carbon-footprint, recycled-content and due-diligence fields become mandatory at that date; each obligation has its own application timeline.
- Recycled-content documentation provisions are scheduled from 18 August 2028 or 24 months after the relevant delegated act enters into force, whichever is later, for specified battery categories/materials.
- Due-diligence obligations are scheduled from 18 August 2027 under the consolidated regulation; confirm amendments and applicable scope before relying on this date.
- Official consolidated text: https://eur-lex.europa.eu/eli/reg/2023/1542/oj
- Commission battery passport FAQ: https://single-market-economy.ec.europa.eu/single-market/digital-product-passport/eu-digital-product-passport-faq-batteries_en

### International measurement and due-diligence references
- ISO 14040 and ISO 14044 — life-cycle assessment framework and requirements.
- ISO 14067 — product carbon footprint quantification and reporting.
- GHG Protocol Product Life Cycle Accounting and Reporting Standard.
- OECD Due Diligence Guidance for Responsible Supply Chains of Minerals from Conflict-Affected and High-Risk Areas.
- ISO 14067 reference: https://www.iso.org/standard/71206.html
- GHG Protocol Product Standard: https://ghgprotocol.org/product-standard
- OECD Minerals Due Diligence Guidance: https://www.oecd.org/en/publications/oecd-due-diligence-guidance-for-responsible-supply-chains-of-minerals-from-conflict-affected-and-high-risk-areas_9789264252479-en.html

There is no single global battery law. Other destination markets require their own legal register, official source, territory, battery category and effective dates. Standards are references, not automatically mandatory legislation; legal incorporation and contract requirements must be checked.

## Implemented capabilities
- Jurisdiction-aware screening for UK-GB, UK-NI, EU and OTHER.
- Caller-supplied dated and versioned legal obligation register.
- Evidence reference/source/status checks.
- Effective-date and applicability-owner review flags.
- Evidence gap reporting.
- Carbon methodology completeness flags for functional unit, system boundary, methodology, emission-factor sources and reporting period.
- Mandatory human review and explicit non-certification output.

## Validation
Workflow: `.github/workflows/battery-compliance-sustainability-conformance.yml`. [GitHub Actions run 51252218487](https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51252218487) completed successfully; JSON validation passed and all 16 unit tests passed (16/16).

## Limitations and controls
No legal advice, regulatory filing, conformity assessment, carbon calculation, independent verification, certification or market-access approval. A present evidence reference does not prove the evidence is authentic or that the battery complies. Register updates, applicability, transition dates, exemptions and delegated acts must be reviewed by qualified legal/compliance owners. ISO standards text is not copied into the repository.

## Rights
Synthetic examples only. All third-party datasets and documents require documented rights for the intended use. No commercial-use permission is granted.
