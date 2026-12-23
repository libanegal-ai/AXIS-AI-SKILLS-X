# AXIS Battery & Energy Regulatory Master Framework
Document ID: AXIS-BERF-001  
Version: 1.0  
Date: 23 December 2026  
Status: Proposed engineering and governance baseline — legal applicability and regulatory content require qualified review.

## 1. Purpose
This framework unifies the 16 AXIS Battery & Energy Skills through a jurisdiction-aware regulatory register, common evidence model, traceability, controlled legal-content updates and human review. It is a compliance-support information architecture, not legal advice, conformity assessment, certification, regulatory filing or market-access approval.

## 2. Regulatory geography and territorial separation

### 2.1 United Kingdom — Great Britain
Great Britain (England, Scotland and Wales) continues to operate its own battery placing-on-market and waste-battery framework. Core references include:
- Batteries and Accumulators (Placing on the Market) Regulations 2008, as amended.
- Waste Batteries and Accumulators Regulations 2009, as amended.
- Current GOV.UK / Environment Agency / OPSS producer-responsibility and product guidance.

The producer-responsibility regime includes registration, reporting battery chemistry and tonnage, collection/take-back and routing waste batteries to approved treatment/export operators where applicable. Obligations vary by battery category and producer role.

### 2.2 United Kingdom — Northern Ireland
Northern Ireland is a distinct legal territory. Regulation (EU) 2023/1542 applies there under the Windsor Framework. The Batteries (Placing on the Market) (Northern Ireland) Regulations 2026 (S.I. 2026/1053) provide NI-specific implementation, enforcement and amendments. The 2008 GB placing-on-market regulations were revoked in relation to NI, subject to transitional provisions. Waste-related NI provisions and implementation must be tracked separately; do not assume every GB rule or EU chapter is identically implemented.

### 2.3 European Union
Regulation (EU) 2023/1542 is the core EU battery framework, as amended, including by Regulation (EU) 2025/1561. Requirements depend on battery category, capacity, market role, product configuration, exemptions, implementing/delegated acts and effective dates. The framework covers sustainability, safety, performance, labelling, information, conformity assessment, due diligence, producer responsibility, waste management, collection, recycling, repurposing and battery passports.

Key planning markers (not a universal checklist):
- 18 February 2027: battery passport for each LMT battery, each industrial battery above 2 kWh and each EV battery placed on the market or put into service.
- Due-diligence date in Article 48 was amended by Regulation (EU) 2025/1561 from 18 August 2025 to 18 August 2027. Confirm operator scope, thresholds and current consolidated text.
- Carbon-footprint declarations, performance classes and maximum life-cycle footprint thresholds have category-specific schedules and dependencies on delegated/implementing acts. For example, the consolidated Article 7 has distinct dates for EV, rechargeable industrial, LMT and externally stored industrial batteries. Do not collapse these into a single date.
- The Commission's battery-passport data-point guidance is versioned and clarifies which data points are mandatory, optional, conditional or not yet applicable at the passport start date. Passport launch does not mean every future carbon, recycled-content or due-diligence field is immediately mandatory.

### 2.4 International references and other markets
ISO 14040/14044, ISO 14067, GHG Protocol Product Life Cycle Accounting and Reporting Standard, and OECD minerals due-diligence guidance are technical/reference frameworks. They are not automatically legislation in every country. Record whether a standard is legally incorporated, contractually required, voluntarily adopted or merely informative. Every additional destination country needs a country-specific register based on official sources.

## 3. AXIS regulatory operating model
The system uses a five-stage controlled workflow:
1. **Scope context:** identify territory, destination market, battery category, chemistry declaration, capacity, market role, supply-chain role and relevant dates.
2. **Obligation selection:** legal owner maintains versioned obligations and applicability rationale. Automated matching may filter register records but may not decide legal applicability.
3. **Evidence mapping:** map records to obligation-specific evidence requirements, provenance, owner, status, validity and access permissions.
4. **Gap and change assessment:** flag missing, expired, unverified, contradictory or superseded evidence; identify legal changes requiring impact analysis.
5. **Human disposition:** qualified compliance/legal owner reviews and records accept, reject, not applicable, remediation required or escalate. AXIS never self-certifies.

## 4. Shared legal-register data contract
Every obligation record must contain:
- obligation_id; jurisdiction; legal_instrument; article_or_section; official_source_uri; source_publication_date; source_version_or_consolidation_date;
- obligation_title; requirement_summary_written_in_original_words; battery_categories; market_roles; applicability_conditions; exemptions_and_thresholds;
- effective_from; effective_to (nullable); transition_rule; dependency_on_delegated_or_implementing_act;
- evidence_types_required; evidence_access_class; responsible_role; review_owner; review_status;
- last_checked_at; next_review_due; supersedes; change_reason; approval_reference.

Every source change must be preserved as a new version. Never silently overwrite prior legal content. Store source identifiers and concise summaries, not copied copyrighted standards or guidance.

## 5. Common evidence model
Evidence objects should include:
- evidence_id, tenant_id, asset_ref, obligation_id, evidence_type, document_or_record_ref;
- issuer_or_originator_declared, source_uri_or_source_ref, created_at, received_at, valid_from, valid_to;
- jurisdiction, language, confidentiality_class, licence_or_permission_ref;
- integrity_hash (when computed by the trusted host), verification_state, verification_method, verifier, verified_at;
- lifecycle_status: missing, supplied, under_review, accepted, rejected, expired, superseded, restricted;
- access_policy, retention_policy, audit_event_ref.

An evidence reference is not proof of authenticity. Verification requires a separately defined trusted process and authorised reviewer. Do not store personal or commercially confidential evidence without an approved lawful basis, access controls and retention policy.

## 6. Skill-to-control mapping
- AX-BAT-01 Identity & Passport: asset identity fields, passport references and provenance; never assert title/ownership.
- AX-BAT-02 Ingestion & Normalisation: retain raw values, units, source and transformation history.
- AX-BAT-03 Data Quality & Evidence: provenance/completeness/consistency flags; no source authenticity claim.
- AX-BAT-04 Condition Intelligence: condition context only; chemistry/application model and validated evidence required.
- AX-BAT-05 Degradation & Remaining Life: estimates remain qualified and separate from statutory limits.
- AX-BAT-06 Diagnostics & Fault Triage: structure supplied fault records; no safety clearance.
- AX-BAT-07 Thermal Context & Risk Escalation: escalate declared hazards; no thermal safety certification.
- AX-BAT-08 Charging & Energy Performance: preserve measurement boundaries and meter evidence.
- AX-BAT-09 Compatibility & Configuration: map declared specifications; no installation authorisation.
- AX-BAT-10 Testing Workflow & Evidence: test procedure, equipment, calibration and operator evidence references; no lab accreditation.
- AX-BAT-11 Service & Lifecycle: maintenance, repair, repurposing and chain-of-custody records.
- AX-BAT-12 Incident, Recall & Safety Notice: source and notice traceability; no risk determination.
- AX-BAT-13 Warranty & Insurance: claim evidence only; no coverage or entitlement decision.
- AX-BAT-14 Valuation & Residual Value: transparent comparables and assumptions; no regulated appraisal.
- AX-BAT-15 Second-Life & Recycling: pathway screening against caller criteria; no reuse, transport or recycling authorisation.
- AX-BAT-16 Compliance, Carbon & Sustainability: obligation-to-evidence mapping, carbon methodology completeness and human review; no certification.

## 7. Shared output and decision states
Use explicit states: INFORMATIONAL, ESTIMATED, PREDICTIVE, RECOMMENDATION, EVIDENCE_REFERENCED, HUMAN_REVIEW_REQUIRED, HUMAN_APPROVED, BLOCKED. HUMAN_APPROVED is a recorded human disposition, never an AI-generated status. Legal compliance conclusions, product release, safety decisions and regulatory submissions are outside autonomous Skill authority.

## 8. Regulatory change management
1. Monitor official legislation, regulator and Commission sources on a scheduled basis.
2. Record a change notice with source URI, date, affected instrument/article and change type.
3. Legal/compliance owner assesses territorial scope, battery categories, market roles, thresholds, exemptions, dependencies and effective dates.
4. Create a proposed register version and impact report mapping changed obligations to affected Skills, schemas, evidence requirements and customers.
5. Require two-person review for material legal-register changes.
6. Run schema, regression and traceability tests.
7. Publish the approved version with effective date and changelog; retain prior version.
8. Notify affected tenants/users; never silently reinterpret historical records.
9. If source is ambiguous or stale, mark LEGAL_REVIEW_REQUIRED and block definitive status.

## 9. Security, privacy and trust
Tenant isolation; least-privilege RBAC/ABAC; data minimisation; encryption in transit/at rest through host platform; immutable audit events; evidence access logging; retention/deletion schedules; incident response; supplier and software supply-chain controls; secure versioning and signed release artefacts. These are design requirements, not evidence of deployed controls.

## 10. Acceptance gates
- Legal register source and effective-date review signed by qualified legal/compliance owner.
- UK-GB, UK-NI and EU territory tests separated.
- Battery category, capacity and role conditions tested.
- Passport fields versioned by Commission guidance and date.
- Carbon-footprint dates dependency-aware, not hard-coded as universal.
- Evidence provenance, permission and expiry checks tested.
- No automated legal, safety, conformity or certification conclusion.
- Rights review completed for all datasets, standards, source materials and integrations.
- Independent security/privacy review and production integration validation completed before production use.

## 11. Official source set
- UK batteries guidance: https://www.gov.uk/guidance/batteries
- UK waste-battery producer responsibility: https://www.gov.uk/guidance/waste-batteries-producer-responsibility
- UK NI EU Batteries Regulation guidance: https://www.gov.uk/guidance/eu-batteries-regulations-in-northern-ireland
- NI Regulations 2026, S.I. 2026/1053: https://www.legislation.gov.uk/uksi/2026/1053/made
- EU Regulation 2023/1542 consolidated text: https://eur-lex.europa.eu/eli/reg/2023/1542/oj
- EU Regulation 2025/1561 amendment: https://eur-lex.europa.eu/eli/reg/2025/1561/oj
- EU battery passport guidance and timeline: https://single-market-economy.ec.europa.eu/single-market/digital-product-passport/batteries_en
- EU battery passport FAQ: https://single-market-economy.ec.europa.eu/single-market/digital-product-passport/eu-digital-product-passport-faq-batteries_en
- ISO 14067: https://www.iso.org/standard/71206.html
- GHG Protocol Product Standard: https://ghgprotocol.org/product-standard
- OECD Minerals Due Diligence: https://www.oecd.org/en/publications/oecd-due-diligence-guidance-for-responsible-supply-chains-of-minerals-from-conflict-affected-and-high-risk-areas_9789264252479-en.html

## 12. Status
This is a proposed master engineering and governance baseline. It is not a legal opinion, regulatory compliance certificate, accredited assessment or production-readiness approval. The legal register must be maintained and signed off by qualified owners before customer-facing compliance conclusions are offered.
