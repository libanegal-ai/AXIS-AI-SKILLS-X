# AXIS Global Mobility Data Quality, Lineage, Master Data & Data Lifecycle Architecture

**Document ID:** AXIS-DQML-001  
**Version:** 1.0  
**Status:** Proposed Data Engineering Baseline — Subject to Architecture Review, Rights Review, Implementation and Validation  
**Owner:** Axis Ledger Lab Ltd  
**Repository:** AXIS-AI-SKILLS-X  
**Path:** `docs/data/AXIS-DQML-001-v1.0.md`

---

## 1. Executive purpose

This document defines the proposed data engineering architecture for AXIS Global Mobility Intelligence Infrastructure, with emphasis on data quality, provenance, lineage, master data, reference data, entity resolution, interoperability and end-to-end data lifecycle management.

It complements, rather than replaces:
- AXIS-DG-001 — Data Governance, Privacy and Information Security Policy;
- AXIS-DPRA-001 — Data Privacy, Protection, Consent and Data Subject Rights Architecture;
- AXIS-DATA-SEC-001 — Data Architecture and Database Security;
- AXIS-DX-001 — Global Mobility Data Exchange;
- AXIS-KG-001 — Mobility Knowledge Graph and Ontology;
- AXIS-EV-001 — Evidence and Verification Infrastructure;
- AXIS-DP-001 — Digital Passport and Lifecycle Identity Architecture.

The architecture is designed to support seven mobility domains:
1. Road and electric mobility.
2. Aviation.
3. Maritime.
4. Railway.
5. Heavy equipment.
6. Public transport.
7. Micromobility.

It provides a common data-management foundation while preserving domain-specific semantics, safety boundaries, units, regulatory context and validation requirements.

This is a proposed specification. It is not proof that pipelines, registries, quality controls, master-data services or production data stores have been implemented.

## 2. Design objectives

AXIS data services should:
- establish trusted, traceable and purpose-bound data;
- distinguish source facts, transformations, estimates, predictions and human-approved conclusions;
- measure quality against declared rules and intended use;
- preserve source evidence and transformation lineage;
- resolve duplicate and related entities without unsafe automatic merging;
- maintain canonical identifiers and domain-specific aliases;
- support interoperable data exchange through versioned contracts;
- manage data from intake to archival and deletion;
- protect personal, confidential, commercially sensitive and safety-relevant data;
- support multi-tenant isolation and customer-controlled sharing;
- prevent unlicensed or unauthorised data from entering the platform;
- provide explainable quality status and confidence limitations to downstream AI and users.

## 3. Scope and non-goals

### 3.1 In scope

- Data ingestion from authorised APIs, files, devices, partners and human entry.
- Schema and semantic validation.
- Data profiling, quality rules and issue management.
- Source provenance and record-level lineage.
- Master data and reference data.
- Identity resolution and duplicate detection.
- Canonical data models and domain extensions.
- Units, timestamps, geospatial and localisation normalisation.
- Data contracts, versioning and compatibility.
- Event and batch processing.
- Data observability and quality service-level indicators.
- Data lifecycle, retention, archival and deletion integration.
- Data products, catalogue, access policies and controlled publication.
- AI and analytics data readiness controls.

### 3.2 Non-goals

This architecture does not:
- declare all data from a source accurate or authoritative;
- certify vehicles, batteries, aircraft, vessels, railway systems or equipment;
- replace manufacturer systems, statutory registers, accredited laboratories or safety authorities;
- turn a probabilistic entity match into confirmed identity;
- create legal rights to use third-party datasets;
- imply that public datasets are licensed for commercial use;
- make a prediction equivalent to measured evidence;
- define universal technical thresholds across different chemistries, asset classes or operating environments.

## 4. Core architecture principles

1. **Source preservation:** retain authorised source records and their provenance according to retention and rights constraints.
2. **No silent mutation:** every material transformation must be identifiable and versioned.
3. **Purpose-aware data:** access and processing must remain tied to approved purposes.
4. **Quality is contextual:** fitness for use depends on domain, decision and risk.
5. **Authority is explicit:** source authority is assigned per attribute and context, not assumed globally.
6. **Uncertainty is visible:** missing, conflicting, estimated and stale values remain distinguishable.
7. **Identity is not similarity:** matching candidates do not become confirmed entities without adequate evidence.
8. **Canonical does not mean universal:** canonical models allow controlled domain extensions.
9. **Lineage is end-to-end:** source, processing, storage, model and output relationships are traceable.
10. **Lifecycle is continuous:** data is governed through collection, use, sharing, retention and disposal.
11. **Privacy and security are embedded:** access, minimisation and deletion apply to metadata and derived data too.
12. **Rights precede ingestion:** permission and licence checks occur before data enters operational use.

## 5. Logical architecture

Proposed logical capabilities:

| Capability | Responsibility |
|---|---|
| Source & Connector Registry | approved sources, connectors, owners and permissions |
| Ingestion Gateway | authenticated intake, quotas, malware scanning and schema routing |
| Contract Registry | data contracts, schemas, versions and compatibility |
| Validation Engine | structural, semantic, domain and policy validation |
| Quality Rules Engine | completeness, validity, accuracy proxies, consistency, timeliness and uniqueness |
| Quality Issue Service | quarantine, remediation, waivers and escalation |
| Provenance Registry | source identity, collection context, rights and evidence |
| Lineage Graph | dependencies from source to transformations, datasets, models and outputs |
| Master Data Service | canonical entities, identifiers, aliases and survivorship |
| Reference Data Service | controlled codes, units, taxonomies and jurisdictional lists |
| Entity Resolution Service | candidate matching, confidence and human review |
| Data Catalogue | discovery, ownership, classification, contracts and access conditions |
| Lifecycle Orchestrator | retention, archival, restriction and deletion workflows |
| Data Product Publisher | approved, documented and versioned data products |
| Data Observability | freshness, volume, schema drift, quality and pipeline health |
| Policy Enforcement | tenant, purpose, rights, licence and access enforcement |

These capabilities may be implemented as modular services or cohesive components. The final deployment topology must be determined through architecture review and operational testing.

## 6. Data domains and canonical entity model

AXIS should define canonical entities with stable identifiers and domain-specific extensions.

### 6.1 Core entity families

- Person and Organisation (subject to privacy controls).
- Tenant, Account and Membership.
- Mobility Asset.
- Vehicle and Vehicle Configuration.
- Battery and Battery Pack.
- Component and Subsystem.
- Aircraft and Aircraft Component.
- Vessel and Maritime Equipment.
- Railway Vehicle and Infrastructure Asset.
- Heavy Equipment Asset.
- Public Transport Asset and Service.
- Micromobility Device.
- Sensor, Gateway and Data Source.
- Test, Inspection and Measurement.
- Maintenance Event and Service Record.
- Journey, Operation and Utilisation Event.
- Location and Facility.
- Provider, Workshop, Laboratory and Operator.
- Evidence Item and Verification Claim.
- Product, Part, Material and Compatibility Record.
- Regulatory Obligation and Reference Standard.
- Model, Dataset, Feature Set and AI Output.

Not every entity family is a personal-data category. The privacy status must be assessed from attributes, context and linkability.

### 6.2 Canonical entity envelope

Every managed entity should have:
- `axis_entity_id`: immutable platform identifier;
- `entity_type`: controlled entity type;
- `domain_code`: mobility domain;
- `tenant_scope`: tenant or approved shared scope;
- `source_identifiers`: namespaced source IDs;
- `identity_status`: proposed, provisional, resolved, disputed, retired;
- `record_status`: active, inactive, archived, restricted;
- `created_at` and `updated_at`;
- `valid_time`: when the fact is true in the real world, if known;
- `transaction_time`: when AXIS recorded the fact;
- `schema_version`;
- `provenance_ref`;
- `quality_profile_ref`;
- `rights_and_purpose_ref`;
- `supersedes_ref`, where applicable.

Entity identifiers must not encode personal data, secrets or mutable business attributes.

### 6.3 Domain extensions

Canonical entities must support versioned extensions for domain-specific properties. For example, battery chemistry, aviation component identifiers, vessel registration references, railway asset classes and micromobility device types must not be forced into misleading shared fields.

Domain extensions require:
- a named domain owner;
- definitions and permitted values;
- units and measurement semantics;
- source and validation requirements;
- compatibility and migration rules;
- privacy and rights classification;
- test fixtures using licensed or synthetic data.

## 7. Data quality dimensions

AXIS quality assessments should use context-appropriate dimensions:

| Dimension | Meaning | Example test |
|---|---|---|
| Completeness | required fields are present | mandatory serial reference is populated |
| Validity | values conform to declared format and domain constraints | timestamp parses and unit is supported |
| Accuracy | value corresponds to the real-world fact | verified against an authorised authoritative source |
| Consistency | related records do not contradict defined rules | event chronology and entity references align |
| Timeliness | data is sufficiently current for its purpose | telemetry age within use-case freshness limit |
| Uniqueness | duplicate records are identified | same source event not ingested twice |
| Integrity | record has not been improperly altered | checksum/signature and audit validation |
| Traceability | origin and transformations are known | source-to-output lineage exists |
| Conformity | data follows the applicable contract | schema and semantic rules pass |
| Relevance | data is suitable for the declared use | fields and time window match the analysis |

A score must not hide critical defects. Safety-relevant, legal or financial use cases may require mandatory gates rather than an average score.

## 8. Quality profiles, rules and scoring

### 8.1 Quality profile

Each data product or dataset should define:
- quality_profile_id and version;
- owner and intended use;
- required and optional fields;
- applicable dimensions;
- rule identifiers and severity;
- acceptable freshness and latency;
- source-authority requirements;
- quarantine conditions;
- waiver authority and expiry;
- test data and evidence references.

### 8.2 Rule model

Each rule should contain:
- rule_id;
- dataset/entity/field scope;
- plain-language rationale;
- executable expression or test reference;
- severity: BLOCKER, CRITICAL, MAJOR, MINOR, INFO;
- evaluation frequency;
- expected outcome;
- exception handling;
- owner and version;
- effective date and review date.

### 8.3 Score interpretation

A quality score may be provided only when:
- the dimensions and weights are documented;
- the measured population and denominator are known;
- critical failures are separately surfaced;
- missing observations are not treated as passes;
- the score is labelled as a quality indicator, not truth certification.

Do not use one universal score threshold for all seven domains. Thresholds must be risk-based and approved for the specific data product and use.

## 9. Data quality states and quarantine

Proposed record and dataset states:

- RECEIVED
- SCHEMA_VALID
- SEMANTIC_VALID
- QUALITY_PASSED
- QUALITY_WARNING
- INCOMPLETE
- CONFLICTED
- STALE
- SUSPECTED_DUPLICATE
- QUARANTINED
- REJECTED
- HUMAN_REVIEW_REQUIRED
- APPROVED_FOR_DEFINED_USE
- RESTRICTED
- RETIRED

A record may be valid for one use and unsuitable for another. `APPROVED_FOR_DEFINED_USE` must reference a defined purpose and profile, not a general claim of trustworthiness.

### 9.1 Quarantine controls

Quarantine should:
- isolate affected records from normal downstream use;
- preserve original evidence subject to rights and retention;
- record rule failures and reason codes;
- prevent AI training or inference use unless specifically authorised;
- support controlled remediation and revalidation;
- record reviewer identity, decision and timestamp;
- provide expiry and escalation for unresolved issues.

Do not discard source evidence solely because a transformed record failed validation, unless retention or rights requirements require disposal.

## 10. Provenance and source authority

### 10.1 Provenance record

A provenance record should capture:
- provenance_id;
- source organisation/system and source identifier;
- source type and source location reference;
- collection method and timestamp;
- collector/connector identity;
- source document or evidence reference;
- source licence, permission or contract reference;
- permitted purpose, users, territories and duration where applicable;
- integrity digest or signature metadata where appropriate;
- transformation and validation history;
- confidence and known limitations;
- retention and deletion obligations.

Do not store raw secrets or unnecessary personal data in provenance metadata.

### 10.2 Authority is attribute-specific

A source may be authoritative for one attribute but not another. The source authority register should identify:
- entity and attribute scope;
- authoritative source class;
- jurisdiction and validity period;
- verification method;
- fallback and conflict process;
- review owner.

A manufacturer source, operator record, test laboratory report, public registry, user submission and sensor observation have different evidential roles. No source should be globally labelled authoritative without defined scope.

### 10.3 Evidence distinction

AXIS must distinguish:
- source-reported;
- sensor-observed;
- document-supported;
- independently verified;
- estimated;
- model-predicted;
- human-approved;
- disputed or withdrawn.

A hash proves integrity relative to a captured value; it does not prove the underlying statement is true or the source had authority to make it.

## 11. End-to-end data lineage

Lineage should connect:
1. source and collection event;
2. ingestion connector and configuration;
3. original record or evidence reference;
4. schema and contract version;
5. validation and quality rule outcomes;
6. transformation job and code version;
7. intermediate dataset and storage location;
8. entity resolution and master record decision;
9. feature engineering and AI retrieval/model input;
10. model/provider/version and inference configuration;
11. generated output and confidence/limitations;
12. human review or approval;
13. API, report, workflow or customer-facing destination;
14. retention, restriction and deletion events.

### 11.1 Lineage graph

Represent lineage as directed, versioned relationships between source, dataset, job, model, feature, output and consumer nodes.

Each edge should record:
- upstream and downstream identifiers;
- relationship type;
- execution or effective timestamp;
- job/version reference;
- tenant and purpose scope;
- transformation metadata;
- status and evidence reference.

Lineage metadata must itself be access-controlled and retained only as long as necessary.

### 11.2 Impact analysis

Before changing or retiring a source, schema, rule, transformation or model, perform lineage-based impact analysis. Identify:
- dependent data products;
- APIs and customer integrations;
- AI models, retrieval indexes and features;
- reports and decisions;
- legal or contractual obligations;
- downstream recipients;
- retention and deletion consequences.

## 12. Master data management

### 12.1 Master data scope

Master data should cover stable business entities and identifiers requiring shared definitions, such as mobility assets, organisations, providers, facilities, components, products, units and controlled reference entities.

Master data management must not create a centralised personal-data profile without a separately documented purpose, lawful basis, access model and retention rule.

### 12.2 Golden record and survivorship

A golden record is a governed consolidation of selected attributes, not a claim that every field is objectively correct.

Survivorship rules must be:
- field-specific;
- source-aware;
- time-aware;
- jurisdiction-aware where relevant;
- explainable and versioned;
- reversible with audit history.

Conflicts must remain visible. The platform should retain source assertions and show which rule selected a displayed value.

### 12.3 Identifier strategy

Support:
- immutable AXIS identifiers;
- source-specific external identifiers;
- manufacturer identifiers where licensed/authorised;
- jurisdictional registry references where permitted;
- aliases and historical identifiers;
- identifiers with validity dates;
- revoked, retired and superseded references.

Do not assume serial numbers, registrations or other identifiers are globally unique across all asset types and jurisdictions.

## 13. Entity resolution and duplicate management

Entity resolution should generate candidate matches using approved identifiers and attributes. It must distinguish:
- exact identifier match;
- deterministic multi-field match;
- probabilistic candidate;
- human-confirmed match;
- rejected match;
- unresolved conflict.

### 13.1 Match controls

- No automatic merge based only on fuzzy name similarity.
- Match thresholds must be evaluated per entity type and risk.
- High-impact or safety-relevant merges require human approval.
- Preserve pre-merge identities and reversible mappings.
- Record match features, rule/model version and confidence.
- Avoid exposing sensitive attributes during manual review.
- Support split and unmerge workflows.
- Detect duplicate events and idempotency keys separately from entity matching.

A confidence score is not proof of identity. False merges may create safety, privacy, financial and operational harm.

## 14. Reference data, taxonomies and units

Reference data includes:
- mobility domain and asset classifications;
- component and system taxonomies;
- units of measure and conversion definitions;
- currencies and locale metadata;
- country, jurisdiction and region codes;
- time zones and calendar conventions;
- status and event code lists;
- chemistry and technology classifications;
- regulatory and standards references;
- provider and service categories.

Each reference set must include source, licence/permission, owner, version, effective dates, deprecation policy and compatibility notes.

### 14.1 Units and measurements

Every quantitative field must define:
- numeric value and unit;
- measurement method;
- resolution and precision;
- uncertainty where relevant;
- calibration/equipment reference where relevant;
- measurement timestamp and context;
- conversion rule and version.

Do not convert values without preserving the original value, original unit and conversion provenance. Do not mix nominal, measured, estimated and model-derived values.

### 14.2 Time and geospatial data

Time records should preserve UTC or a clearly defined offset plus source timezone context where needed. Distinguish event time, ingestion time and processing time.

Geospatial records should define coordinate reference system, precision, source and purpose. Location precision must be minimised to what the use case requires and protected as potentially personal or commercially sensitive data.

## 15. Data contracts and schema evolution

Every production-intended data interface should have a versioned contract describing:
- schema and field definitions;
- types, units, constraints and nullability;
- semantic meaning and examples;
- data classification and privacy notes;
- purpose and licence restrictions;
- source and ownership;
- event ordering and idempotency;
- error and rejection semantics;
- versioning and deprecation policy;
- compatibility guarantees and test fixtures.

### 15.1 Change classes

- PATCH: non-breaking correction to documentation or compatible metadata.
- MINOR: backward-compatible additions under contract rules.
- MAJOR: breaking change requiring migration and consumer coordination.

These labels are proposed conventions and must be aligned with the repository's actual API and schema versioning policy.

### 15.2 Compatibility

Before release:
- validate producer and consumer contracts;
- test old and new schema versions;
- document migration and rollback;
- identify downstream lineage dependencies;
- avoid silent semantic changes;
- notify affected consumers where contractually required.

## 16. Ingestion and integration controls

### 16.1 Source onboarding

Before enabling a source:
1. identify source owner and authority;
2. verify licence, contract and permitted use;
3. document purpose and data minimisation;
4. assess privacy, security and safety implications;
5. register schema and data contract;
6. define authentication and secret handling;
7. define rate, volume and failure controls;
8. create validation and quality profiles;
9. define quarantine and incident procedures;
10. approve a limited test before broader ingestion.

### 16.2 Ingestion modes

Support controlled patterns for:
- API pull and push;
- event streaming;
- scheduled batch;
- file upload;
- edge gateway synchronisation;
- human-entered records;
- partner exchange.

Each mode must preserve source identity, idempotency, timestamps, schema version and tenant/purpose scope.

### 16.3 Reliability

Use idempotent processing, bounded retries, dead-letter queues, replay controls and duplicate-event detection. Replays must not bypass rights, deletion, retention, tenant or licence restrictions.

## 17. Data lifecycle management

The lifecycle comprises:
1. proposed source;
2. rights and purpose review;
3. source approval;
4. collection and ingestion;
5. validation and quarantine;
6. classification and registration;
7. transformation and enrichment;
8. publication for defined use;
9. access, sharing and processing;
10. review and correction;
11. retention and archival;
12. restriction or legal hold;
13. deletion or irreversible anonymisation;
14. evidence of disposal and downstream reconciliation.

### 17.1 Lifecycle controls

Each dataset must have:
- accountable owner;
- approved purpose;
- source and rights record;
- classification;
- data contract;
- quality profile;
- lineage reference;
- retention rule;
- access policy;
- deletion method;
- review date.

### 17.2 Legal holds and restrictions

A legal hold must be authorised, scoped, time-reviewed and recorded. It must suspend only the relevant disposal actions and must not grant broad access or authorise unrelated use.

Restriction must propagate to downstream services and AI retrieval/index stores as applicable. Release of a hold or restriction requires authorised review and an auditable event.

### 17.3 Backup and restore

Restoration must reconcile current deletion, restriction, consent withdrawal where relevant, and access revocation state. Restored datasets must not silently reintroduce prohibited records or outdated permissions. Coordinate with privacy and business-continuity architecture.

## 18. Data products and controlled publication

A data product is a documented, owned and supported dataset or API intended for defined consumers and purposes.

Its publication record should include:
- product identifier and owner;
- purpose and eligible consumers;
- schema and semantic version;
- source and lineage;
- quality profile and latest result;
- privacy and classification status;
- rights/licence conditions;
- freshness and support expectations;
- known limitations;
- retention and deletion commitments;
- change and deprecation policy.

Do not publish a data product if ownership, rights, privacy conditions or material quality limitations are unresolved.

## 19. AI and analytics data readiness

Before data is used in model training, fine-tuning, retrieval, evaluation, inference or analytics:
- verify rights and permitted purposes;
- assess personal and confidential data;
- record provenance and transformations;
- assess quality and representativeness;
- document missingness and bias;
- prevent quarantined or restricted records from use;
- define retention and deletion propagation;
- record dataset and feature versions;
- maintain reproducibility evidence where lawful;
- apply human review for high-impact outputs.

Model-generated enrichment must be labelled as derived, not source fact. Training rights must not be inferred from access to a dataset or from its public availability.

## 20. Security, privacy and tenant controls

Apply:
- least-privilege service and user access;
- tenant and purpose-aware authorisation;
- encryption and key management;
- protected secrets and connector credentials;
- field-level controls for sensitive attributes where justified;
- minimised logs and telemetry;
- audit trails for quality overrides and master-data merges;
- secure quarantine;
- privacy-aware lineage and catalogue access;
- controlled exports and downloads;
- deletion and restriction propagation;
- separation of development, test and production data.

Synthetic or properly authorised test data should be preferred. Production personal data must not be copied into development or test environments without documented authority and safeguards.

## 21. Data observability and operational controls

Monitor:
- ingestion volume and freshness;
- schema drift and contract failures;
- validation pass/fail rates;
- quality issues by severity;
- duplicate and entity-match rates;
- lineage coverage;
- unresolved source conflicts;
- master-data change volume;
- pipeline latency and failure;
- quarantined record age;
- deletion and restriction propagation;
- licence and permission review expiry;
- data-product freshness and availability.

Metrics require defined numerator, denominator, time window, owner and exclusion rules. A high pass rate does not prove source accuracy.

## 22. Human review and exception management

Human review is required where:
- entity merges could materially affect safety, legal identity or financial outcomes;
- source conflicts cannot be resolved through approved rules;
- a critical quality rule fails;
- a rights or licence condition is ambiguous;
- a data correction affects a high-impact record;
- a model-derived value is proposed to replace source evidence;
- an exception would permit restricted data use.

Every exception must include scope, reason, risk, compensating control, approver, expiry, review date and affected consumers. Permanent undocumented waivers are prohibited.

## 23. Domain-specific implementation considerations

### 23.1 Road and electric mobility
Support vehicle, battery, component, charging, diagnostic, maintenance and usage records. Chemistry, pack design, BMS interpretation, measurement method and operating context must remain explicit. No universal battery threshold should be inferred.

### 23.2 Aviation
Preserve aircraft/component identity, configuration, maintenance provenance, approved source context and strict distinction between advisory analytics and authorised airworthiness or maintenance determinations.

### 23.3 Maritime
Support vessel, propulsion, machinery, voyage and maintenance records with offline ingestion, time reconciliation, source attribution and controlled jurisdictional references.

### 23.4 Railway
Support rolling stock, component, infrastructure, inspection and maintenance data with configuration control, temporal validity and clear separation from certified signalling or safety systems.

### 23.5 Heavy equipment
Support machine, attachment, operator-context, usage, condition and service data while assessing workforce privacy and sensor calibration.

### 23.6 Public transport
Support fleet, route, service, maintenance and passenger-service data with minimisation of passenger identifiers and clear separation of operational facts from predictions.

### 23.7 Micromobility
Support device, battery, trip, service and charging records with short, purpose-specific retention where appropriate and careful handling of precise location data.

## 24. Proposed APIs and event contracts

Illustrative logical API resources:
- `/data-sources`
- `/data-contracts`
- `/data-quality/profiles`
- `/data-quality/results`
- `/data-quality/issues`
- `/provenance/records`
- `/lineage/graphs`
- `/master-data/entities`
- `/entity-resolution/candidates`
- `/reference-data/sets`
- `/data-products`
- `/data-lifecycle/records`
- `/data-lifecycle/actions`

Illustrative events:
- `data.source.registered.v1`
- `data.ingestion.completed.v1`
- `data.contract.validation_failed.v1`
- `data.quality.issue_opened.v1`
- `data.quality.issue_resolved.v1`
- `data.provenance.recorded.v1`
- `data.lineage.edge_created.v1`
- `data.entity.match_proposed.v1`
- `data.entity.merge_approved.v1`
- `data.lifecycle.restriction_applied.v1`
- `data.lifecycle.deletion_completed.v1`
- `data.product.published.v1`

These names are design examples, not claims of deployed endpoints or event topics. All APIs must use the repository's approved authentication, authorisation, error, pagination, idempotency and versioning standards.

## 25. Testing and validation strategy

Required test categories:
- schema and semantic contract tests;
- unit and property-based validation tests;
- source connector authentication and permission tests;
- duplicate and replay/idempotency tests;
- quality-rule boundary and false-positive tests;
- entity-resolution precision/recall evaluation;
- merge, split and rollback tests;
- lineage completeness and impact-analysis tests;
- retention, restriction and deletion propagation tests;
- tenant isolation and access-control tests;
- schema compatibility and migration tests;
- data observability and alert tests;
- AI dataset permission and quarantine exclusion tests;
- restore reconciliation tests.

Use synthetic, generated or explicitly licensed test data. Do not copy public or third-party datasets into fixtures without confirming rights for the intended test and commercial context.

## 26. Proposed acceptance criteria

The following 40 criteria define future implementation acceptance conditions, not current implementation claims.

1. Every material data source has an accountable owner and approved source record.
2. Source onboarding verifies permission, licence and intended-use restrictions.
3. Every data product has a documented purpose and eligible consumers.
4. Canonical entity types and domain extensions are versioned and owned.
5. Entity identifiers are immutable, non-sensitive and namespaced appropriately.
6. Source identifiers and aliases are preserved with validity context.
7. Every data contract defines schema, semantics, units and version.
8. Structural and semantic validation run before approved publication.
9. Quality profiles define use-specific dimensions and rules.
10. Critical quality failures block affected downstream use.
11. Missing, stale, conflicted and estimated values remain distinguishable.
12. Quality scores disclose dimensions, denominators and limitations.
13. Quarantine isolates records from unauthorised downstream processing.
14. Quality overrides require scoped approval, rationale and expiry.
15. Provenance records identify source, collection method and timestamp.
16. Provenance includes applicable rights and permitted-purpose references.
17. Attribute-level source authority is explicit and reviewable.
18. Transformations record code, schema and configuration versions.
19. End-to-end lineage links source through consumer-facing output.
20. Lineage supports dependency and change-impact analysis.
21. Master-data survivorship rules are field-specific and versioned.
22. Golden records preserve source assertions and conflict history.
23. Entity resolution distinguishes candidates from confirmed matches.
24. High-impact entity merges require appropriate human approval.
25. Merge and split operations are auditable and reversible.
26. Reference data has owners, sources, licence terms and effective dates.
27. Measurement values preserve units, method, timestamp and uncertainty where relevant.
28. Time and geospatial records preserve required context and minimise sensitive precision.
29. Schema changes undergo compatibility, migration and rollback testing.
30. Ingestion is idempotent and supports controlled retry and replay.
31. Data lifecycle rules define retention, archival, restriction and disposal.
32. Legal holds are scoped, authorised, reviewed and auditable.
33. Deletion and restriction propagate to downstream and AI-related stores as applicable.
34. Restore procedures reconcile current deletion and restriction state.
35. Tenant and purpose boundaries apply to datasets, APIs, jobs, search and exports.
36. AI use requires verified rights, purpose, provenance and quality readiness.
37. Data observability metrics have explicit definitions and owners.
38. Domain-specific rules preserve seven mobility domains without unsafe universal assumptions.
39. Test fixtures and incorporated materials have documented permissions for intended use.
40. Independent technical and governance review validates the defined release scope before production reliance.

## 27. Implementation roadmap

### Phase A — Governance and discovery
- appoint data owners and stewards;
- inventory sources, data products and processing purposes;
- establish rights/licence and source authority registers;
- prioritise high-value canonical entities and domains.

### Phase B — Contracts and quality foundation
- publish canonical schemas and domain extensions;
- implement contract registry and validation;
- define quality profiles and issue workflow;
- introduce quarantine and source provenance.

### Phase C — Lineage and master data
- implement lineage capture and impact analysis;
- establish master and reference data services;
- implement candidate matching and human review;
- add merge/split and survivorship audit.

### Phase D — Lifecycle and product controls
- integrate retention, restriction and deletion;
- implement data product catalogue and publication gates;
- add privacy, tenant and purpose enforcement;
- integrate AI dataset eligibility and lineage.

### Phase E — Validation and operationalisation
- execute domain test suites;
- measure data quality and lineage coverage;
- test recovery and deletion reconciliation;
- complete security, privacy, rights and independent review;
- approve only the explicitly validated release scope.

No phase is complete merely because this document has been committed.

## 28. Open decisions and dependencies

Formal decisions remain necessary for:
- canonical entity ownership and stewardship;
- source authority per entity and attribute;
- first-release domains and data products;
- quality thresholds by intended use;
- technology selection for catalogue, lineage and master data;
- event and API contract conventions;
- retention schedules and backup reconciliation;
- entity resolution thresholds and approval matrix;
- reference data sources and licensing;
- operational service levels and support ownership;
- AI dataset approval and deletion propagation;
- data residency and cross-border processing;
- production deployment and independent validation.

Each decision must record owner, rationale, assumptions, affected services, effective date and review trigger.

## 29. Rights, privacy and assurance limitations

Data quality does not establish legal permission. A technically valid, accurate or publicly accessible dataset may still be restricted by copyright, database rights, contract, privacy law, confidentiality, trade secrets, safety restrictions or other applicable terms.

All datasets, code, software, standards material, models, documentation and other third-party content must have documented permissions or licences supporting the intended use, including commercial use where relevant. Preserve attribution, share-alike and other licence obligations. Where rights are unclear, exclude the material pending written permission or a suitable licence.

Personal data must be processed under the applicable legal and privacy framework, with purpose limitation, minimisation, rights handling, retention and security controls. This document does not determine the applicable law or establish compliance.

No claim is made that AXIS currently operates a master-data service, data catalogue, lineage graph, quality engine, data product marketplace or production pipeline. All architecture components, APIs, events, thresholds and roadmap items are proposed until implemented and independently validated.

AXIS intelligence outputs remain advisory unless a defined workflow, authorised evidence and competent human approval establish a different status. AXIS does not replace manufacturer safety systems, accredited testing, statutory registers, certified systems or qualified professional decisions.

## 30. Document control

| Field | Value |
|---|---|
| Document ID | AXIS-DQML-001 |
| Version | 1.0 |
| Status | Proposed Data Engineering Baseline — Subject to Review and Validation |
| Owner | Axis Ledger Lab Ltd |
| Review trigger | New domain, source, schema, data product, AI use, licence, privacy requirement or material architecture change |
| Related document | AXIS-DG-001 — Data Governance, Privacy and Information Security Policy |
| Related document | AXIS-DPRA-001 — Data Privacy, Protection, Consent and Data Subject Rights Architecture |
| Related document | AXIS-DATA-SEC-001 — Data Architecture and Database Security |
| Related document | AXIS-DX-001 — Global Mobility Data Exchange |
| Related document | AXIS-KG-001 — Mobility Knowledge Graph and Ontology |
| Related document | AXIS-EV-001 — Evidence and Verification Infrastructure |
| Related document | AXIS-DP-001 — Digital Passport and Lifecycle Identity Architecture |

**End of document.**
