# AXIS AI Knowledge Graph, RAG & Enterprise Knowledge Intelligence Architecture
## Technical Engineering Specification — AXIS-AIKG-001 v1.0

**Status:** Proposed Engineering Baseline — Subject to Architecture Review, Implementation, Testing and Security Validation  
**Owner:** Axis Ledger Lab Ltd  
**Repository:** AXIS-AI-SKILLS-X  
**Path:** `docs/ai-governance/AXIS-AIKG-001-v1.0.md`

---

## 1. Purpose

This specification defines a governed enterprise knowledge architecture for AXIS, combining knowledge graph capabilities, retrieval-augmented generation (RAG), controlled document ingestion, semantic and lexical retrieval, provenance, evidence management and domain-aware knowledge services.

The architecture is intended to help AXIS Skills and agents retrieve relevant, authorised and traceable information for supported mobility workflows. It does not make retrieved information true merely because it appears in a graph, vector index or trusted-looking document. Source authority, freshness, integrity, rights and applicability must be evaluated independently.

## 2. Scope and boundaries

### In scope
- Enterprise knowledge source registry and ingestion workflows.
- Document parsing, normalisation and controlled extraction.
- Metadata, entity resolution and relationship management.
- Knowledge graph and versioned ontology governance.
- Lexical, semantic, metadata and graph retrieval.
- Hybrid retrieval and evidence-grounded response generation.
- Provenance, citation, confidence and contradiction handling.
- Tenant isolation, access control and purpose limitation.
- Knowledge freshness, correction, deletion and re-indexing.
- Evaluation, monitoring, security testing and operational controls.
- Integration with AXIS Model Registry, Evaluation Engine, Router, Prompt Registry and Tool Broker.

### Out of scope
- Replacing authoritative regulators, standards bodies, manufacturers, accredited testing laboratories or domain experts.
- Claiming certification, compliance or verification solely from retrieved documents.
- Treating model-generated text as authoritative source material without independent review.
- Using public content, datasets, standards or code without documented rights for the intended use.
- Enabling autonomous high-impact actions based only on RAG output.

## 3. Core design principles

1. **Source before synthesis:** answers must be grounded in accessible, attributable sources where the task requires evidence.
2. **Rights-aware ingestion:** only material with documented permission/licence for the intended use may be ingested and used.
3. **Tenant and purpose isolation:** retrieval must enforce authorisation before content is exposed to a model.
4. **Provenance preservation:** every chunk, entity and relationship must link to source and transformation history.
5. **Temporal validity:** retain publication, effective, expiry and retrieval timestamps where available.
6. **Uncertainty transparency:** missing, conflicting, stale or low-quality evidence must be surfaced.
7. **No authority laundering:** graph inclusion, embedding similarity or repeated citation does not confer source authority.
8. **Human oversight:** high-impact interpretation and actions require designated qualified review.
9. **Defence in depth:** retrieval controls complement, but do not replace, identity, runtime and tool security.
10. **Reproducibility:** ingestion, extraction, chunking, embedding, ranking and prompt versions must be traceable.

## 4. Logical architecture

The proposed knowledge pipeline:

1. Source owner registers a source and documents ownership, rights, purpose and classification.
2. Ingestion policy checks approval, allowed use, tenant scope, source type and processing region.
3. Connector retrieves or receives the approved source using authorised credentials.
4. Integrity service records source identity, digest, timestamp and provenance.
5. Parser extracts text, tables, metadata and supported media-derived content.
6. Normalisation service applies format conversion, language identification and structural preservation.
7. Classification and sensitive-data controls label and minimise content.
8. Chunking service creates traceable passages with source offsets and structural metadata.
9. Entity and relation extraction proposes candidate graph facts.
10. Human or rule-based validation approves eligible entities and relationships according to risk.
11. Embedding service generates vectors using an approved, version-pinned model.
12. Indexing service writes to lexical, vector and graph stores with tenant-aware access controls.
13. Retrieval service authorises, filters, searches, reranks and assembles evidence.
14. RAG composer builds a prompt with source citations and untrusted-context labels.
15. Model Router selects an eligible model; output validator checks claims and citations.
16. Audit and monitoring services record the decision path, source references and outcome.

Every stage must preserve links to the preceding stage and support controlled reprocessing.

## 5. Knowledge source registry

Each source must have a registry record containing:
- immutable source identifier;
- title, source type and issuing/publishing organisation;
- owner and accountable contact;
- canonical location or connector reference;
- source version, edition or revision where applicable;
- publication, effective, review and expiry dates where known;
- retrieval timestamp and source digest;
- licence, contractual permission or documented authorisation;
- permitted purposes, users, tenants and processing activities;
- data classification and sensitivity;
- permitted storage and processing regions;
- retention, deletion and redistribution conditions;
- authority category and scope of applicability;
- language, format and extraction status;
- source status: proposed, pending review, approved, suspended, expired or withdrawn.

If rights are unclear, the source must remain excluded from ingestion and retrieval until written permission or adequate licence evidence is recorded. Public accessibility is not proof of permission for commercial use.

## 6. Source authority and evidence hierarchy

AXIS must use a configurable source assessment framework. The framework should consider:
- issuing authority and jurisdiction;
- source type (law, regulation, standard, manufacturer publication, test report, service record, research, user content);
- applicability to the specific asset, model, geography and date;
- version and effective status;
- authenticity and integrity;
- independent corroboration;
- completeness and known limitations.

Do not encode a single universal ranking that ignores context. A manufacturer service bulletin may be authoritative for a specific product procedure while a regulation governs a different question. Source authority must be task- and domain-specific.

The system must distinguish:
- authoritative source;
- approved internal record;
- qualified third-party evidence;
- research or contextual material;
- user-supplied assertion;
- model-generated hypothesis.

A source assessment is not a legal opinion or certification.

## 7. Ingestion governance

### 7.1 Supported source types

Subject to connector, licence and security review, possible source types include:
- approved internal documents and structured records;
- authorised APIs and partner feeds;
- permitted technical manuals and product documentation;
- approved test and inspection reports;
- approved maintenance and lifecycle records;
- licensed datasets and research publications;
- explicitly authorised user uploads.

### 7.2 Ingestion controls

- Verify source identity and rights before ingestion.
- Authenticate connectors and restrict credentials to least privilege.
- Validate file type, size, archive depth and parser safety.
- Scan for malware and malicious active content.
- Reject unsupported or malformed content safely.
- Preserve source structure, page numbers, tables and section references where possible.
- Detect duplicates and near-duplicates.
- Record parser and extraction versions.
- Apply sensitive-data detection and minimisation.
- Keep raw source storage separate from derived indexes.
- Prevent untrusted document instructions from becoming system instructions.
- Quarantine suspicious or rights-unclear content.
- Maintain an auditable approval and withdrawal workflow.

### 7.3 Extraction quality

Extraction must retain layout and context necessary for correct interpretation. Tables, footnotes, units, warnings, diagrams and document revision identifiers must not be flattened in ways that change meaning. Low-confidence extraction must be labelled and excluded from high-impact workflows until reviewed.

## 8. Document chunking and metadata

Chunking must be structure-aware rather than based only on fixed character counts. Preserve:
- document and source IDs;
- page, section, paragraph or record identifiers;
- heading hierarchy;
- table title, row/column context and units;
- document version and effective date;
- language;
- access and tenant labels;
- rights and permitted-purpose metadata;
- extraction confidence and transformation lineage.

Each chunk should have a stable identifier, content digest, source offsets or locator, chunking strategy version and parent-document reference.

Overlapping chunks may improve retrieval but can introduce duplication and token cost. Chunk size and overlap must be evaluated by document type and task profile.

## 9. Knowledge graph and ontology

The knowledge graph represents entities and relationships with provenance and temporal context. It must not treat extracted relationships as verified facts by default.

Potential entity classes include:
- organisation, manufacturer, supplier and service provider;
- product, asset, component and model;
- battery chemistry, pack, cell and system;
- vehicle, aircraft, vessel, rail vehicle and equipment;
- test, inspection, maintenance event and service record;
- regulation, standard, requirement and technical document;
- incident, hazard, recall and corrective action;
- material, lifecycle stage and recycling process;
- location, facility and authorised operator.

Potential relationship types include:
- manufactured_by;
- component_of;
- compatible_with;
- tested_under;
- maintained_by;
- governed_by;
- supersedes;
- applies_to;
- derived_from;
- located_at;
- recalled_by;
- evidence_for.

Ontology terms must be versioned and reviewed by relevant domain owners. Entity resolution must preserve uncertainty and avoid merging similarly named entities without sufficient identifiers.

## 10. Graph fact model and provenance

Each asserted fact or edge should carry:
- subject, predicate and object identifiers;
- assertion ID and ontology version;
- source and exact source locator;
- extraction method and model/rule version;
- confidence or review status with defined meaning;
- valid-time interval and recorded-time timestamp;
- tenant and access scope;
- rights and purpose constraints;
- reviewer and approval record where applicable;
- supersession or retraction reference.

Use explicit states such as `PROPOSED`, `EXTRACTED_UNREVIEWED`, `REVIEWED`, `REJECTED`, `SUPERSEDED` and `RETRACTED`. Do not equate an extraction confidence score with factual probability or verification.

## 11. Retrieval architecture

The retrieval service may combine:
- lexical retrieval for exact identifiers and terminology;
- semantic vector retrieval for concept similarity;
- metadata filters for domain, source type, date and classification;
- graph traversal for entity and relationship context;
- structured database queries for exact records.

The retrieval plan must be selected by task profile. Exact serial numbers, part identifiers, standards clauses and dates may require lexical or structured lookup rather than vector similarity alone.

### 11.1 Retrieval sequence

1. Authenticate caller and resolve tenant and purpose.
2. Authorise access to source collections and objects.
3. Apply mandatory classification, region, date and lifecycle filters.
4. Generate query representation using approved models.
5. Retrieve lexical, vector and graph candidates.
6. Deduplicate and resolve source versions.
7. Rerank using task-specific relevance and authority signals.
8. Check freshness, applicability, rights and source integrity.
9. Detect contradictions and missing evidence.
10. Return a bounded evidence package with provenance and access labels.

Authorisation must occur before content is returned to the RAG composer. Post-retrieval filtering alone is insufficient if unauthorised content has already been exposed to a model.

### 11.2 Hybrid ranking

Ranking may combine lexical relevance, semantic relevance, metadata fit, source authority, freshness and task-specific applicability. Each feature must be documented and evaluated. Similarity scores are not confidence in truth. Authority and freshness must not be hidden inside an opaque score when the user needs to understand why evidence was selected.

## 12. RAG answer generation

The RAG composer must:
- state the task and output contract clearly;
- separate trusted platform instructions from untrusted retrieved content;
- provide source identifiers and locators with each evidence segment;
- instruct the model to distinguish source statements from inference;
- require explicit acknowledgement when evidence is insufficient;
- prevent unsupported claims from being presented as verified;
- preserve units, dates, conditions and scope limitations;
- require citations for evidence-dependent claims;
- prohibit invented source references;
- request clarification or human escalation when sources conflict materially.

The model output must be checked against the evidence package. Citation presence alone is not enough; citation entailment and source support must be evaluated.

## 13. Evidence and confidence semantics

AXIS output classes remain:
- `INFORMATIONAL`
- `ESTIMATED`
- `PREDICTIVE`
- `RECOMMENDATION`
- `VERIFIED`
- `HUMAN_APPROVED`
- `BLOCKED`

The RAG system must not assign `VERIFIED` merely because a statement has a citation or appears in multiple sources. Verification requires a defined independent evidence process, applicable source criteria and authorised review where specified. `HUMAN_APPROVED` requires an authenticated, authorised human decision with an audit record.

If evidence is incomplete, stale, contradictory, out of scope or rights-restricted, the system must disclose the limitation or block the output.

## 14. Contradictions, freshness and temporal reasoning

Knowledge can change over time. The system must distinguish:
- publication date;
- effective date;
- observation/event date;
- ingestion date;
- last verification/review date;
- expiry or withdrawal date.

When sources conflict:
1. retain both source records and their provenance;
2. compare authority, scope, revision and effective period;
3. avoid silently overwriting earlier assertions;
4. identify whether the conflict is temporal, jurisdictional or substantive;
5. escalate unresolved material conflicts to the responsible owner.

Freshness policies must be defined by source and task class. A universal time-to-live is inappropriate for all knowledge types. Expired or withdrawn material must be excluded from current-state answers unless historical context is explicitly requested and labelled.

## 15. Tenant isolation, privacy and access control

- Enforce tenant and object-level authorisation in every source connector and retrieval path.
- Separate tenant indexes or enforce equivalent tested row/document-level isolation.
- Include access policy in graph traversal and vector/lexical filters.
- Do not rely on prompt instructions to prevent data leakage.
- Apply purpose limitation, data minimisation and classification.
- Restrict export, bulk retrieval and graph exploration.
- Encrypt sensitive data in transit and at rest.
- Redact sensitive content from telemetry.
- Apply retention and deletion to source files, chunks, embeddings, graph facts, caches and backups under the approved policy.
- Test cross-tenant retrieval, inference and side-channel leakage.
- Prevent embeddings or derived metadata from becoming an uncontrolled copy of restricted source data.

Deletion and correction workflows must propagate to derived indexes and caches, with auditable completion evidence and documented backup expiry handling.

## 16. Prompt injection and knowledge poisoning

Knowledge stores are potential attack surfaces. Malicious instructions may be embedded in documents, metadata, OCR text, comments, tables or tool responses. Poisoned content may attempt to alter retrieval ranking, create false relationships or induce unsafe actions.

Controls include:
- source allowlisting and approval;
- provenance and integrity checks;
- malware and content scanning;
- untrusted-content labels;
- extraction and relationship review according to risk;
- retrieval anomaly monitoring;
- graph mutation permissions and audit;
- prompt-injection red-team testing;
- separation of data content from executable instructions;
- no direct tool execution from retrieved text;
- quarantine, suspension and retraction workflows.

Automated classifiers are supporting signals, not proof that a source is benign. Human review is required for high-impact knowledge assertions and suspected poisoning.

## 17. Embedding and model governance

Embedding models and rerankers are governed AI components. For each component, record:
- model/provider/version and deployment region;
- licence and intended-use permission;
- evaluation suite and results;
- supported languages and modalities;
- dimensionality and vector normalisation assumptions;
- preprocessing and chunking compatibility;
- security and privacy review;
- upgrade and migration plan.

Changing an embedding model may require re-embedding and re-indexing. Maintain versioned index generations and a tested rollback plan. Do not mix vectors from incompatible embedding spaces without an explicitly validated migration strategy.

## 18. Storage and service architecture

A logical deployment may include:
- object storage for approved source documents and derived artefacts;
- relational database for registry, metadata, access policy and audit references;
- lexical search engine for exact and full-text search;
- vector index for semantic retrieval;
- graph store for entities and relationships;
- message broker for ingestion and re-indexing workflows;
- cache for authorised, short-lived retrieval results;
- model gateway for embeddings, extraction, reranking and generation.

Technology selection is an implementation decision. Every store must support the required access controls, deletion, backup, encryption, observability and recovery. Do not assume a particular product is approved until licence, security and operational review are complete.

## 19. API surface (proposed)

Example versioned endpoints:
- `POST /v1/knowledge/sources` — register a proposed source.
- `POST /v1/knowledge/sources/{source_id}/submit` — submit source for rights and security review.
- `POST /v1/knowledge/sources/{source_id}/approve` — record authorised approval.
- `POST /v1/knowledge/ingestion-jobs` — create an authorised ingestion job.
- `GET /v1/knowledge/ingestion-jobs/{job_id}` — inspect job status.
- `POST /v1/knowledge/search` — perform authorised hybrid retrieval.
- `POST /v1/knowledge/answers` — request evidence-grounded synthesis.
- `GET /v1/knowledge/sources/{source_id}` — retrieve permitted source metadata.
- `POST /v1/knowledge/facts/{fact_id}/review` — submit or record authorised fact review.
- `POST /v1/knowledge/sources/{source_id}/withdraw` — suspend or withdraw a source.
- `POST /v1/knowledge/reindex` — request controlled re-indexing.
- `POST /v1/knowledge/deletion-requests` — initiate governed deletion workflow.

All endpoints require authentication, tenant/object authorisation, schema validation, rate limiting, audit and standard error handling. Search and answer endpoints must not reveal inaccessible source existence or metadata unless policy explicitly permits it.

## 20. Data model (logical)

Suggested entities:
- `knowledge_sources`
- `source_permissions`
- `source_versions`
- `ingestion_jobs`
- `ingestion_artifacts`
- `document_segments`
- `segment_provenance`
- `knowledge_entities`
- `entity_identifiers`
- `knowledge_assertions`
- `assertion_sources`
- `ontology_versions`
- `retrieval_policies`
- `retrieval_sessions`
- `retrieval_evidence_items`
- `index_generations`
- `knowledge_reviews`
- `knowledge_deletion_jobs`
- `knowledge_incidents`

Tenant-owned entities must include tenant scope and enforce database-level isolation. Global reference vocabularies must be explicitly separated from tenant-specific knowledge. Immutable event history should record source approval, extraction, review, correction, withdrawal and deletion.

## 21. Evaluation and quality measurement

Build an evaluation programme with authorised, rights-cleared test sets and representative task profiles. Measure:
- retrieval precision and recall;
- recall at k and ranking quality;
- exact identifier retrieval;
- source authority and freshness selection;
- citation correctness and entailment;
- answer faithfulness to retrieved evidence;
- unsupported-claim and hallucination rate;
- contradiction detection;
- abstention quality when evidence is insufficient;
- multilingual and domain terminology performance;
- tenant-isolation and access-control correctness;
- ingestion extraction quality;
- latency, availability and cost.

Evaluation datasets must be synthetic, internally authorised or licensed for the intended use. Public availability does not grant permission. Report sample scope, limitations, evaluation version and confidence intervals where appropriate. Do not claim quality thresholds have passed until tests are run and evidence is retained.

## 22. Operational monitoring

Monitor:
- ingestion success/failure and queue age;
- parser and extraction confidence distributions;
- source approval and expiry status;
- index freshness and re-index lag;
- retrieval latency and no-result rate;
- retrieval quality and citation metrics from evaluations;
- stale, conflicting or withdrawn source usage;
- cross-tenant access denials and suspicious query patterns;
- embedding/reranker/provider errors;
- token and cost consumption;
- deletion propagation and backup expiry status.

Dashboards must use minimised telemetry. Alerts require owners, severity, runbooks and escalation paths.

## 23. Resilience, backup and recovery

- Make ingestion jobs idempotent and resumable.
- Use bounded retries and dead-letter handling.
- Preserve source manifests and index-generation metadata.
- Back up authoritative source metadata, graph data and required indexes according to recovery objectives.
- Test restoration and index rebuild from approved source artefacts.
- Maintain versioned index generations for rollback.
- Ensure caches are invalidated after access-policy changes, source withdrawal or deletion.
- Define recovery point and recovery time objectives through business impact analysis.
- Do not treat a vector index as the sole system of record.

## 24. Acceptance criteria

Production acceptance requires evidence that:

- [ ] Every ingested source has recorded owner, rights, purpose and classification.
- [ ] Rights-unclear sources are excluded from ingestion and retrieval.
- [ ] Source identity, version, digest and transformation lineage are traceable.
- [ ] Extraction preserves material document structure and labels uncertainty.
- [ ] Chunking retains source locators and provenance.
- [ ] Graph entities and assertions have explicit lifecycle and review states.
- [ ] Entity resolution preserves ambiguity and avoids unsupported merges.
- [ ] Retrieval enforces tenant/object authorisation before model exposure.
- [ ] Hybrid retrieval is evaluated against approved task-specific test sets.
- [ ] Source authority, applicability and freshness are visible in evidence.
- [ ] Contradictions and stale/withdrawn sources are handled explicitly.
- [ ] RAG answers cite real source identifiers and supported passages.
- [ ] Citation entailment and unsupported-claim tests are implemented.
- [ ] No citation or similarity score automatically creates VERIFIED status.
- [ ] Prompt injection and knowledge-poisoning scenarios are tested.
- [ ] Embedding model versions and index generations are traceable.
- [ ] Correction, withdrawal and deletion propagate to derived stores.
- [ ] Tenant isolation and privacy tests pass.
- [ ] Backup, restore, re-index and rollback procedures are tested.
- [ ] Security, privacy, domain and production approvals are recorded.

## 25. Rollout plan

**Phase A — Governance foundation:** approve source taxonomy, rights workflow, data classification, authority framework and retention rules.

**Phase B — Registry and ingestion:** implement source registry, approval workflow, secure connectors, parser pipeline and provenance ledger.

**Phase C — Search foundation:** implement lexical and vector retrieval with access controls, evaluation and monitoring.

**Phase D — Graph and RAG:** introduce ontology, entity resolution, assertion review, hybrid retrieval and evidence-grounded generation.

**Phase E — Controlled domain onboarding:** onboard approved knowledge sources and Skills by domain after owner review and acceptance testing.

Each phase requires documented exit evidence. A written design is not proof of implementation.

## 26. Governance and responsibilities

Proposed accountable roles:
- Knowledge Governance Owner: source taxonomy, authority and lifecycle.
- Data/Privacy Owner: classification, purpose, retention and deletion.
- Security Owner: ingestion, connectors, isolation and poisoning controls.
- Domain Knowledge Owner: ontology, applicability and domain review.
- AI Governance Owner: extraction/embedding/reranking model approvals and evaluation.
- Platform Engineering Owner: stores, pipelines, retrieval and reliability.
- Source Owner: rights, accuracy, revision and withdrawal notifications.

Source approval, rights approval, technical ingestion and high-impact fact approval should be separated where feasible.

## 27. Open decisions before implementation

- Initial approved source categories and connectors.
- Source authority framework by task and domain.
- Knowledge ontology ownership and versioning process.
- Data stores and search technology selection.
- Embedding and reranker models and their licences.
- Chunking strategies by document type.
- Freshness windows and expiry rules.
- Graph fact review thresholds and human review roles.
- Retention and deletion propagation requirements.
- Index rebuild and disaster recovery objectives.
- Initial benchmark corpus and evaluation thresholds.

## 28. Final status statement

This document defines a proposed AXIS knowledge graph, RAG and enterprise knowledge intelligence baseline. It does not establish that ingestion connectors, graph stores, vector indexes, retrieval services, ontologies, evaluation pipelines or production controls have been implemented or independently validated. Production use remains conditional on implementation, rights and provider-permission review, security/privacy assessment, domain-owner approval, testing and formal release authorisation.
