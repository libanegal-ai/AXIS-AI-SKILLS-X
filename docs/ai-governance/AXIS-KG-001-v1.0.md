# AXIS Global Mobility Knowledge Graph & Universal Mobility Ontology
**Document ID:** AXIS-KG-001  
**Version:** 1.0  
**Status:** Proposed Engineering Baseline — Subject to Technical Review and Validation  
**Repository:** AXIS-AI-SKILLS-X  
**Path:** docs/ai-governance/AXIS-KG-001-v1.0.md

---

## 1. Executive Summary

This document specifies a proposed global mobility knowledge layer for AXIS. The Knowledge Graph and Universal Mobility Ontology provide a governed semantic model for representing entities, relationships, events, evidence, capabilities and domain-specific concepts across seven mobility domains:

1. Road and electric mobility
2. Aviation
3. Maritime
4. Railway
5. Heavy equipment
6. Public transport
7. Micromobility

The graph is an intelligence, discovery, context and evidence-linking layer. It is not a safety-control system, authoritative engineering record by default, certification authority or substitute for qualified human judgement.

## 2. Objectives and Non-Goals

### Objectives
- Define reusable global concepts and domain extensions.
- Connect asset, component, organisation, operational, maintenance and lifecycle information.
- Preserve source, permission, provenance, confidence and temporal validity.
- Support search, analytics, explainable AI, RAG and workflow orchestration.
- Enable cross-domain discovery without erasing domain-specific semantics.
- Provide tenant isolation, access control and controlled data sharing.
- Make conflicting, incomplete or uncertain assertions explicit.

### Non-goals
- Replacing manufacturer records, BMS, protection electronics or operational control systems.
- Automatically declaring an asset safe, airworthy, seaworthy, railworthy or compliant.
- Treating inferred relationships as verified facts.
- Bypassing licensed standards, data restrictions or third-party terms.
- Claiming that a graph database, ontology or connector is already deployed.

## 3. Semantic Architecture

The proposed semantic stack contains:
1. Global Core Ontology: common concepts shared across mobility.
2. Domain Ontologies: controlled extensions for each of the seven domains.
3. AXIS Product Ontology: Skills, Agents, Engines, interfaces and workflows.
4. Evidence Ontology: documents, measurements, tests, assertions and approvals.
5. Operational Event Ontology: time-bounded events and state transitions.
6. Governance Ontology: identity, tenant, permission, licensing and policy.
7. Mapping Layer: mappings to approved external schemas and vocabularies.

Core concepts must remain stable where possible. Domain extensions must not force false equivalence between concepts that only appear similar.

## 4. Canonical Entity Model

| Entity | Description | Example attributes |
|---|---|---|
| MobilityAsset | Physical asset or vehicle | asset_id, domain, manufacturer, model |
| Component | Installed or associated component | component_id, type, serial_ref |
| BatterySystem | Battery pack or energy storage system | chemistry, configuration, rated_capacity |
| Organisation | Manufacturer, operator, maintainer or supplier | organisation_id, role |
| PersonOrRole | Governed actor or accountable role | actor_id, role_ref |
| Location | Physical or logical location | location_id, geometry_ref |
| Operation | A bounded use or service activity | operation_id, purpose |
| MaintenanceActivity | Maintenance or repair activity | activity_id, work_type |
| Inspection | Inspection event and outcome | inspection_id, scope |
| Test | Test procedure and result | test_id, method_ref |
| Measurement | Observed value with units and method | value, unit, observed_at |
| StandardOrRequirement | Requirement or standard reference | reference_id, version |
| EvidenceArtifact | Document, image, dataset or record | artifact_id, media_type |
| Assertion | A claim made by a source or process | predicate, value, confidence |
| Event | Time-stamped occurrence | event_id, event_type |
| ModelOrSkill | AXIS or external analytical capability | capability_id, version |
| Decision | Human or governed system decision | decision_id, decision_class |

Identifiers must be namespaced. A manufacturer serial number alone must not be assumed globally unique.

## 5. Relationship Vocabulary

Initial relationship predicates:
- HAS_COMPONENT
- INSTALLED_ON
- MANUFACTURED_BY
- OPERATED_BY
- MAINTAINED_BY
- LOCATED_AT
- PARTICIPATED_IN
- HAS_MEASUREMENT
- HAS_INSPECTION
- HAS_TEST_RESULT
- SUPPORTED_BY_EVIDENCE
- SUBJECT_TO_REQUIREMENT
- DERIVED_FROM
- SUPERSEDES
- CONFLICTS_WITH
- ASSOCIATED_WITH
- APPROVED_BY
- VALID_DURING

Every relationship must have defined subject and object types, predicate semantics, cardinality where applicable, provenance requirements and temporal rules. Avoid ambiguous generic edges when a typed predicate is available.

## 6. Seven Domain Ontology Extensions

### 6.1 Road and Electric Mobility
Vehicle, chassis, drivetrain, traction battery, BMS interface, charging event, workshop job, fleet duty cycle and roadworthiness evidence.

### 6.2 Aviation
Aircraft, airframe, engine, avionics, component, flight, maintenance programme and airworthiness-related records. AXIS must not issue airworthiness approvals.

### 6.3 Maritime
Vessel, hull, propulsion, onboard energy system, voyage, port call, maintenance and survey evidence. AXIS must not issue seaworthiness approvals.

### 6.4 Railway
Train, carriage, locomotive, subsystem, track context, service movement, inspection and maintenance evidence. AXIS must not replace railway signalling or safety systems.

### 6.5 Heavy Equipment
Machine, attachment, hydraulic system, powertrain, operating cycle, worksite and service record.

### 6.6 Public Transport
Vehicle, route, stop, timetable, trip, passenger-service event, depot and fleet operator.

### 6.7 Micromobility
Light electric vehicle, battery, controller, charging or swapping event, shared-use session and service event.

Domain profiles must define their own constraints and terms. Shared concepts may be reused only where the semantics genuinely match.

## 7. Assertion, Evidence and Provenance Model

A graph fact must be represented as an attributable assertion rather than an unqualified truth whenever its origin or reliability matters.

Minimum assertion envelope:
- assertion_id
- subject_id, predicate, object or value
- source_id and source_type
- source_artifact_ref, where applicable
- observed_at and recorded_at
- valid_from and valid_to, where known
- method or transformation version
- confidence or quality indicator, when justified
- verification_status
- licence_or_permission_ref
- tenant_id and access classification
- supersedes or conflicts_with references, where applicable

Verification states should include UNASSESSED, SOURCE_REPORTED, MACHINE_CHECKED, HUMAN_REVIEWED, INDEPENDENTLY_VERIFIED, REJECTED and EXPIRED. These labels describe evidence workflow states, not universal guarantees of truth.

Do not upgrade a source-reported claim to independently verified without a defined verification process and recorded evidence.

## 8. Temporal and Version Semantics

The model must distinguish:
- Event time: when something happened.
- Observation time: when it was observed.
- Ingestion time: when AXIS received it.
- Valid time: when the assertion applies.
- Transaction time: when the graph stored or changed it.

Use append-oriented history for material evidence and decisions. Corrections should create traceable superseding assertions rather than silently overwriting historical records. Time zones, clock uncertainty and timestamp precision must be retained where supplied.

Ontology versions, mapping versions, source schema versions and model versions must be independently identifiable.

## 9. Identity Resolution and Entity Linking

Entity resolution may combine names, serial references, manufacturer identifiers, registry references and contextual evidence. It must:
1. Preserve original identifiers and source namespaces.
2. Generate candidate matches with explainable reasons.
3. Record match confidence and supporting evidence.
4. Separate deterministic matches from probabilistic suggestions.
5. Require human review for high-impact merges or ambiguous identity.
6. Support reversible merge/split operations with audit history.
7. Prevent cross-tenant identity leakage.

No fuzzy match alone may establish ownership, legal identity, safety status or compliance.

## 10. Graph Storage and Query Architecture

The logical design is storage-agnostic. A graph database may be evaluated alongside relational, search, object and time-series stores.

Proposed components:
- Ontology and vocabulary registry.
- Entity and relationship service.
- Assertion and provenance service.
- Graph persistence and indexing.
- Search and query API.
- Mapping and ingestion pipeline.
- Policy-aware graph access layer.
- Event and change-data publication.
- Analytics and graph feature service.
- Audit and lineage service.

Technology selection must follow workload benchmarks, operational skills, licence review, security assessment, portability and total-cost analysis. No specific graph vendor is mandatory.

## 11. AI, RAG and Agent Integration

AI systems may use graph context to retrieve related entities, evidence and event histories. The retrieval layer must:
- Enforce tenant and object-level authorization before context reaches a model.
- Return source references and evidence status with retrieved facts.
- Distinguish observations, estimates, predictions and recommendations.
- Preserve uncertainty and conflicting evidence.
- Defend against prompt injection in documents and graph-sourced text.
- Minimise personal and confidential data in model context.
- Log model, prompt policy, retrieval references and output classification.
- Prevent generated content from becoming trusted graph fact without a governed ingestion step.

Graph-based recommendations are advisory unless a separately approved workflow defines otherwise. High-impact actions require explicit authorization and human approval.

## 12. Data Exchange and External Vocabulary Mapping

Mappings to external standards, registries, manufacturer schemas or public vocabularies require:
- documented source and version;
- permission and licence review;
- mapping owner and review date;
- semantic equivalence classification;
- transformation tests;
- attribution and share-alike compliance where required;
- change and deprecation policy.

Mapping classes:
- EXACT_EQUIVALENCE
- CLOSE_MATCH
- BROADER_THAN
- NARROWER_THAN
- RELATED_TO
- NO_SAFE_MAPPING

Never label a close match as exact equivalence. Public accessibility does not establish permission for commercial reuse. Exclude any source whose rights do not clearly permit the intended use until written permission is obtained.

## 13. Security, Privacy and Tenant Isolation

Controls must include:
- authenticated service identities and least-privilege authorization;
- tenant-scoped entity, edge, assertion, index and cache access;
- row or graph-level policy enforcement;
- encryption in transit and at rest;
- secrets management and rotation;
- audit logging for reads of sensitive evidence and all material writes;
- data minimisation, retention and deletion workflows;
- classification-aware export controls;
- rate limits and abuse detection;
- backup, restore and disaster recovery testing.

Shared or global knowledge must be explicitly classified and reviewed. Tenant-specific facts must not become globally discoverable through graph traversal, embeddings, caches, analytics or model context.

## 14. Safety and Decision Boundaries

AXIS is not a substitute for:
- BMS and battery protection electronics;
- vehicle, aircraft, vessel, railway or machinery safety controls;
- manufacturer procedures and safety notices;
- accredited testing and inspection bodies;
- licensed operators or qualified engineering professionals;
- competent regulatory or certification authorities.

The graph may link relevant records and flag missing or conflicting evidence. It must not infer that an asset is safe or fit for service solely from graph completeness, AI output or absence of recorded faults. Domain-specific thresholds and rules require validated sources and qualified review.

## 15. Quality, Validation and Governance

Quality dimensions:
- identity uniqueness and resolution quality;
- schema and ontology conformance;
- relationship integrity;
- provenance completeness;
- temporal consistency;
- source freshness;
- unit and measurement validity;
- contradiction detection;
- permission and licence completeness;
- access-policy correctness.

Governance roles should include ontology owner, domain steward, data steward, security owner, privacy reviewer and change approver. Changes require versioned proposals, impact analysis, migration plans, backward-compatibility assessment and recorded approval.

## 16. API and Event Contract Requirements

The implementation should expose versioned operations for:
- entity lookup and registration;
- relationship creation and retrieval;
- assertion submission and review;
- evidence linking;
- graph traversal and bounded query;
- ontology and mapping discovery;
- change subscriptions;
- export under policy controls.

Every write operation must define authentication, authorization, validation, idempotency, audit event, error semantics and concurrency behaviour. Query APIs must enforce traversal depth, result limits, timeouts and cost budgets.

Events should carry event ID, schema version, tenant scope, entity references, event time, producer identity and trace correlation. Consumers must handle duplicates and out-of-order delivery safely.

## 17. Testing and Acceptance Criteria

Before implementation is accepted:
1. Ontology terms have definitions, owners and stable identifiers.
2. Each domain profile has reviewed entity and relationship constraints.
3. Schema validation rejects malformed records.
4. Provenance and licence metadata are mandatory where required.
5. Temporal history and supersession are reproducible.
6. Entity merge/split operations are auditable and reversible.
7. Tenant isolation tests cover traversal, search, cache and export.
8. Authorization tests verify denied access cannot leak graph context to AI.
9. Contradictory assertions remain visible and are not silently collapsed.
10. Mapping tests distinguish exact equivalence from approximate matches.
11. Load, latency, backup and recovery targets are measured and approved.
12. Safety-boundary tests prevent unsupported safety or certification claims.
13. Software and data dependencies pass licence and provenance review.
14. Security review and privacy assessment are completed before production use.

No test is considered passed merely because this specification describes it.

## 18. Phased Implementation Roadmap

**Phase A — Semantic foundation:** domain workshops, glossary, core ontology, ownership and version policy.

**Phase B — Evidence and identity:** namespaced identifiers, assertion envelope, provenance, temporal model and entity resolution.

**Phase C — Graph services:** persistence evaluation, APIs, policy enforcement, ingestion and audit.

**Phase D — Domain pilots:** select limited, permission-cleared use cases from representative mobility domains; validate mappings and data quality.

**Phase E — AI integration:** controlled graph retrieval, RAG evaluation, explainability and human-review workflows.

**Phase F — Scale and operations:** performance, resilience, governance automation, domain expansion and independent security review.

Each phase requires exit criteria, accountable owners, documented risks and evidence of completion.

## 19. Key Architecture Decisions Requiring Approval

- Graph database and storage topology.
- Canonical identifier strategy and namespace governance.
- Ontology language and validation tooling.
- Global versus tenant-specific graph partitioning.
- Data retention and deletion rules by jurisdiction and contract.
- Approved external vocabularies and licensing posture.
- Entity resolution thresholds and human-review policy.
- Production SLOs, recovery objectives and cost ceilings.

These decisions remain open until evaluated and formally recorded.

## 20. Risks and Mitigations

| Risk | Mitigation |
|---|---|
| False semantic equivalence | Explicit mapping classes and domain review |
| Incorrect entity merges | Confidence thresholds, human review, reversible history |
| Unlicensed source material | Rights register, exclusion pending permission |
| Stale or conflicting evidence | Temporal metadata, freshness rules, conflict visibility |
| Cross-tenant leakage | Policy enforcement at every retrieval and storage layer |
| AI hallucination or overclaim | Evidence-linked outputs, uncertainty, approval gates |
| Graph performance degradation | Bounded traversals, workload benchmarks, indexing |
| Ontology drift | Versioning, stewards, compatibility and migration governance |

## 21. Definition of Done

The framework is ready for an implementation pilot only when:
- the core ontology and selected domain profile are approved;
- data sources and intended uses have documented permission;
- architecture and technology choices are recorded;
- threat modelling and privacy review are complete;
- test datasets are lawful, representative and appropriately minimised;
- acceptance tests and operational ownership are agreed.

Production readiness requires separate implementation evidence, test results, security review, operational validation and release approval.

## 22. Status and Disclaimer

This document is a proposed engineering specification. It does not establish that the AXIS Knowledge Graph, ontology, APIs, connectors, integrations or domain profiles have been implemented, tested, independently reviewed, certified or deployed. All external datasets, schemas, code and content remain subject to documented rights and permission for the intended use.