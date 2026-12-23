# AXIS Seven-Domain Capability & Gap Traceability Matrix
## Universal Mobility Platform — v1.0

**Document ID:** AXIS-SDCTM-001  
**Version:** 1.0  
**Date:** 23 December 2026  
**Owner:** Axis Ledger Lab Ltd.  
**Project:** AXIS AI SKILLS X  
**Status:** Proposed engineering planning baseline — subject to domain-owner review, research, rights review, safety analysis and validation  
**Related architecture:** `docs/engineering/AXIS-MIB-007-v7.0-UNIVERSAL-PLATFORM-DOMAIN-WORKSPACES.md`  
**Related standard:** `standards/domain-package/AXIS-DOMAIN-PACKAGE-STANDARD-v1.0.md`  
**Global gap register:** `docs/strategy/AXIS-GLOBAL-MOBILITY-GAP-REGISTER-v1.0.md`

---

## 1. Purpose and interpretation

This matrix connects the seven AXIS mobility workspaces to:
- domain capability needs and candidate product functions;
- the twenty cross-domain gaps in the AXIS Global Mobility Gap Register (GM-01–GM-20);
- shared platform foundations and candidate domain-specific Skills;
- data and integration dependencies;
- safety, regulatory, rights and human-review boundaries;
- minimum evidence needed to progress from proposal to implementation and validation.

It is a traceability and sequencing document, not a claim that all listed capabilities, Skills, connectors, datasets, models or workspaces have been implemented, tested, validated or deployed.

### 1.1 Status discipline

Unless a repository package, code path, executed test report and review evidence are explicitly referenced, a capability in this matrix is **proposed** or **to be specified**. The existence of this matrix, a manifest, a package directory or a design document does not establish implementation.

Use the lifecycle vocabulary defined by the AXIS Universal Domain Package Standard:
- **proposed** — concept or planned scope;
- **specified** — requirements and contracts documented;
- **implemented** — code/configuration exists;
- **tested** — named tests executed and results recorded;
- **reviewed** — relevant technical, security, rights and domain reviews recorded;
- **validated** — acceptance criteria met against appropriate evidence;
- **deployed** — identified release running in a named environment.

### 1.2 Gap identifiers

GM-01 to GM-20 refer to the Global Mobility Gap Register. A mapping means the gap is relevant to the domain's proposed scope; it does not mean AXIS has solved the gap or that every operator in that domain experiences it.

---

## 2. Shared platform foundation

The following capabilities are designed once as shared platform services where appropriate. Domain workspaces consume them through governed, versioned contracts rather than rebuilding duplicate services.

| Shared foundation | Purpose across workspaces | Primary gap links | Minimum cross-domain proof |
|---|---|---|---|
| Tenant, organisation and user identity | Authenticated access, tenant separation, roles and delegated authority | GM-05, GM-13 | Negative authorisation and cross-tenant isolation tests |
| Universal Asset Identity framework | Domain-aware asset identifiers, aliases, matching confidence and conflict handling | GM-02, GM-12 | Test collisions, duplicate identities, uncertain matches and correction history |
| Data ingestion and quality primitives | Source-aware ingestion, schema validation, units, timestamps and lineage | GM-01, GM-03 | Authorised multi-source fixtures; malformed, stale and conflicting data tests |
| Mobility ontology and semantic mapping | Shared concepts plus explicit domain vocabularies and mappings | GM-03, GM-04, GM-09 | Versioned mapping fixtures, lossiness declarations and domain review |
| Skills registry, manifest and runtime | Discoverable, versioned, permission-bounded Skill packages | GM-06, GM-07, GM-15, GM-20 | Package integrity, permission enforcement, version and execution tests |
| Agent and workflow orchestration | Governed workflows, retries, idempotency and approval separation | GM-09, GM-18 | Failure, duplicate-event, retry and human-approval tests |
| Evidence, provenance and audit | Traceable sources, transformations, reviewers and output states | GM-08, GM-11, GM-14 | Lineage reconstruction, tamper-evidence and audit-export tests |
| Policy, safety and AI governance | Domain-specific restrictions, escalation and blocked states | GM-07, GM-13, GM-14 | Prohibited-action, fail-closed and escalation tests |
| API, event and developer interfaces | Versioned external integration contracts and SDK surfaces | GM-04, GM-10, GM-18 | Contract compatibility, authentication, rate and failure tests |
| Observability and operations | Monitoring, incident response, service health and rollback evidence | GM-07, GM-10, GM-13, GM-17 | Alert, recovery, audit and rollback exercises |
| Commercial, metering and publisher services | Optional marketplace, usage measurement and transaction attribution | GM-19, GM-20 | Metering reconciliation, licence checks and transparent transaction records |

These are logical capabilities, not a commitment to eleven separate microservices. Deployment boundaries must be decided through architecture and operational review.

---

## 3. Seven-domain capability and gap matrix

### 3.1 Summary matrix

| Domain workspace | Initial capability focus (proposed) | Principal gap links | Candidate domain-specific Skills / packages | Battery & Energy relationship |
|---|---|---|---|---|
| Road & Automotive | Vehicle identity, service history, inspection evidence, fleet maintenance intelligence, vehicle/charging context | GM-01–GM-08, GM-11–GM-15, GM-18, GM-19 | Vehicle Identity & Configuration; Vehicle Service Evidence; Fleet Maintenance Intelligence; Inspection Evidence Structuring; Vehicle Recall Triage; Charging Context | Strong potential relevance for supported EV/hybrid and charging use cases; application-specific validation required |
| Aviation | Aircraft/component identity records, maintenance evidence organisation, approved-data interpretation, lifecycle traceability | GM-01–GM-05, GM-07–GM-08, GM-11–GM-15, GM-18 | Aircraft/Component Record Linking; Maintenance Evidence Structuring; Technical Publication Applicability Tracking; Component Lifecycle Traceability | Conditional only where a defined aircraft/ground-support/energy asset use case and authorised data exist; aviation safety review required |
| Maritime | Vessel and marine-equipment records, maintenance/inspection evidence, port and asset lifecycle context | GM-01–GM-08, GM-11–GM-15, GM-18 | Vessel & Equipment Identity; Marine Maintenance Evidence; Survey Record Structuring; Port Asset Context; Marine Component Lifecycle | Conditional for supported vessel, onboard, port or stationary energy assets; no vessel safety-system control |
| Railway | Rolling-stock and rail-asset identity, inspection/maintenance evidence, lifecycle and event analysis | GM-01–GM-08, GM-11–GM-15, GM-18 | Rolling Stock Identity; Rail Asset Lifecycle Evidence; Inspection Record Structuring; Maintenance Event Analysis; Component Traceability | Conditional for defined rolling-stock, depot or stationary energy assets; no signalling/train-protection control |
| Heavy Equipment | Equipment identity, utilisation context, maintenance records, condition intelligence and fleet reporting | GM-01–GM-08, GM-11–GM-15, GM-17–GM-19 | Equipment Identity & Configuration; Utilisation Context; Heavy Equipment Maintenance Intelligence; Component Lifecycle; Fleet Condition Reporting | Relevant where equipment uses supported batteries or energy systems; equipment-class and duty-cycle specific |
| Public Transport | Fleet and service asset records, maintenance evidence, reliability reporting, depot/charging context | GM-01–GM-08, GM-11–GM-15, GM-18–GM-20 | Public Fleet Identity; Service Reliability Evidence; Depot & Charging Context; Fleet Maintenance Workflow; Operator Reporting | Relevant for supported electric buses, depots, charging and stationary storage; operator and vehicle-specific validation |
| Micromobility | Device identity, shared-fleet status, maintenance, battery/charging and lifecycle evidence | GM-01–GM-08, GM-11–GM-15, GM-17–GM-20 | Micromobility Device Identity; Shared Fleet Operations; Device Service Evidence; Charging & Battery Context; End-of-Life Routing | High potential relevance for supported e-bike/e-scooter and shared-light-mobility assets; device-specific limits |

The capability and Skill names above are **candidate definitions**, not approved final Skill IDs or evidence of completed packages. They must be deduplicated, scoped, assigned owners and specified before implementation. No new Skill ID is allocated by this matrix.

### 3.2 Domain-level requirements and acceptance evidence

#### A. Road & Automotive Intelligence Workspace

**Proposed first-use scope**
- Link vehicle, component and service records using authorised identifiers.
- Structure maintenance, inspection, warranty and recall evidence.
- Provide advisory fleet maintenance and condition insights.
- Interpret authorised vehicle and charging data without commanding vehicle systems.

**Data and integration prerequisites**
- Approved OEM, fleet, workshop, inspection or telematics interfaces.
- Explicit vehicle identifier and component identity mapping.
- Documented units, timestamps, source authority, data rights and retention.
- Representative, lawfully usable test fixtures; commercial-use permission required for any third-party data or code.

**Safety and governance boundaries**
- No control of braking, steering, propulsion, airbag, ADAS or other OEM safety functions.
- No replacement of BMS, battery protection electronics, statutory inspections or qualified technicians.
- Recommendations remain advisory; safety-relevant uncertainty triggers escalation.

**Minimum acceptance evidence**
1. Resolve test vehicles across at least two authorised source formats without false identity merges.
2. Preserve original values, source attribution, timestamps and transformation lineage.
3. Demonstrate service/inspection evidence conflict handling and correction history.
4. Verify tenant, workshop, fleet and asset permissions.
5. Test blocked states for unsupported vehicle configurations and missing safety-critical context.

#### B. Aviation Intelligence Workspace

**Proposed first-use scope**
- Organise aircraft and component identity references.
- Structure maintenance and inspection evidence supplied by authorised parties.
- Track technical-document applicability as a human-reviewed information workflow.
- Support lifecycle and configuration traceability.

**Data and integration prerequisites**
- Explicit authorisation from data/system owners and approved interfaces.
- Aircraft/component identifier profiles and configuration applicability rules.
- Controlled technical records with revision, effectivity and source provenance.
- Qualified aviation-domain reviewer for scope, terminology and acceptance scenarios.

**Safety and governance boundaries**
- No replacement or control of certified avionics, flight controls, air traffic systems or aircraft protection systems.
- No autonomous airworthiness, release-to-service or maintenance approval decision.
- Do not infer technical-publication applicability where aircraft configuration/effectivity is unknown.
- Any safety-relevant output must be advisory, traceable and reviewed by an appropriately authorised person.

**Minimum acceptance evidence**
1. Demonstrate correct handling of aircraft/component identity aliases and ambiguous matches.
2. Validate revision/effectivity logic against reviewer-approved fixtures.
3. Preserve the source document reference and reviewer decision trail.
4. Prove the workspace cannot issue or represent an airworthiness/release approval.
5. Complete aviation-specific legal, security, safety and domain review before any operational pilot.

#### C. Maritime Intelligence Workspace

**Proposed first-use scope**
- Link vessel, machinery and marine-component records.
- Organise maintenance, survey and inspection evidence.
- Provide asset lifecycle and port/equipment context.
- Support advisory analysis of authorised operational and maintenance records.

**Data and integration prerequisites**
- Permissioned vessel/operator/port/maintenance records and approved interfaces.
- Vessel, machinery and component identity mappings.
- Clear distinction between observed, reported, estimated and verified information.
- Maritime-domain review of survey, maintenance and operating-context terminology.

**Safety and governance boundaries**
- No replacement or control of navigation, propulsion protection, collision-avoidance or vessel safety systems.
- No statutory survey, class, flag-state or accountable master/operator decision.
- No automated operational command based on inferred or incomplete vessel context.

**Minimum acceptance evidence**
1. Test vessel/component identity matching and conflicting identifiers.
2. Reconstruct a maintenance or inspection evidence chain from source to report.
3. Test stale, missing and contradictory records.
4. Verify prohibited actions and human escalation.
5. Complete maritime-specific safety, legal and domain review before operational use.

#### D. Railway Intelligence Workspace

**Proposed first-use scope**
- Organise rolling-stock, component and selected infrastructure asset records.
- Structure inspection, maintenance and lifecycle evidence.
- Analyse authorised maintenance/event records for advisory planning support.
- Track asset configuration and component history.

**Data and integration prerequisites**
- Authorised operator, maintainer or asset-owner data access.
- Domain-specific rolling-stock/infrastructure identifiers and configuration references.
- Explicit separation between operational technology and read-only evidence/data interfaces.
- Railway safety and assurance review of every proposed integration boundary.

**Safety and governance boundaries**
- No signalling, train protection, interlocking, dispatch or safety-critical railway control.
- No automated movement authority, route setting, safety certification or return-to-service decision.
- Initial integrations remain read-only and evidence-centred unless separately authorised and independently assured.

**Minimum acceptance evidence**
1. Demonstrate read-only interface boundaries and denied write/control attempts.
2. Validate asset/component identity and configuration conflict handling.
3. Trace inspection/maintenance evidence and reviewer actions.
4. Test failure, stale data and workflow escalation.
5. Obtain railway-specific safety, cybersecurity and domain approval before any field pilot.

#### E. Heavy Equipment Intelligence Workspace

**Proposed first-use scope**
- Identify mobile/industrial equipment and major components.
- Structure service, utilisation and inspection records.
- Provide condition and maintenance decision support.
- Compare fleet-level operating and maintenance evidence.

**Data and integration prerequisites**
- Authorised OEM, owner, rental, maintenance or telematics sources.
- Equipment class, configuration, attachment and duty-cycle metadata.
- Units and operating context appropriate to each equipment family.
- Rights-cleared reference data and domain-reviewed synthetic test fixtures.

**Safety and governance boundaries**
- No replacement or control of machine guarding, operator controls, braking, lifting limits or manufacturer safety systems.
- No generic threshold across different machine classes or duty cycles.
- Human operator/maintainer retains operational responsibility.

**Minimum acceptance evidence**
1. Test identity and configuration matching across equipment classes.
2. Validate unit conversions and operating-context requirements.
3. Evaluate advisory maintenance outputs against reviewer-approved cases.
4. Demonstrate unsupported equipment and missing-context blocking.
5. Verify role permissions and evidence lineage.

#### F. Public Transport Intelligence Workspace

**Proposed first-use scope**
- Link vehicles, depots, service assets and operator records.
- Organise fleet maintenance and service reliability evidence.
- Provide depot, charging and fleet reporting context.
- Support advisory analysis of disruptions and asset availability records.

**Data and integration prerequisites**
- Authorised operator, fleet, depot, maintenance and service-management interfaces.
- Clear distinction between vehicle, route, trip, stop, depot and operator identifiers.
- Timezone-aware event and schedule records.
- Data minimisation and role-based access for any personal or passenger-related information.

**Safety and governance boundaries**
- No automated override of vehicle safety controls, dispatch authority or operator accountability.
- No unsupported passenger-level profiling.
- Operational recommendations require accountable operator review.

**Minimum acceptance evidence**
1. Validate vehicle/depot/route identity separation.
2. Test event ordering, timezone handling and stale service records.
3. Demonstrate fleet maintenance and reliability report traceability.
4. Verify privacy, role and tenant access controls.
5. Test human approval and incident escalation for operationally consequential workflows.

#### G. Micromobility Intelligence Workspace

**Proposed first-use scope**
- Identify e-bikes, e-scooters and supported shared-light-mobility devices.
- Organise fleet, service, charging and battery lifecycle evidence.
- Provide advisory device condition and maintenance context.
- Support end-of-life and recycling evidence workflows where authorised.

**Data and integration prerequisites**
- Approved operator/manufacturer/device interfaces and documented permissions.
- Device, battery-pack, charger and fleet identity relationships.
- Chemistry, configuration, firmware and use-context data where required.
- Device-class-specific test fixtures and clear source provenance.

**Safety and governance boundaries**
- No bypass of device, charger or battery protections.
- No universal battery or charging safety thresholds.
- No remote actuation or safety-control changes by an AI Skill.
- Safety incident signals must trigger escalation, not an automated declaration of safety.

**Minimum acceptance evidence**
1. Test device, battery and charger identity relationships and mismatch handling.
2. Validate supported chemistry/configuration context before battery analysis.
3. Test stale telemetry, missing measurements and uncertainty handling.
4. Demonstrate safety escalation and prohibited-action blocking.
5. Verify lifecycle evidence and rights for any third-party content or data.

---

## 4. Battery & Energy cross-domain traceability

Battery & Energy is a cross-domain vertical, not an eighth mobility workspace. The existing proposed 16-Skill catalogue is the candidate reusable capability family:

1. Battery Identity & Digital Passport
2. Battery Data Ingestion & Normalisation
3. Battery Data Quality & Evidence Assessment
4. Battery Condition Intelligence (SOC/SOH/SOP Context)
5. Battery Degradation & Remaining-Life Analysis
6. Battery Diagnostic & Fault-Triage Structuring
7. Battery Thermal Context & Risk Escalation
8. Charging & Energy Performance Intelligence
9. Battery Compatibility & Configuration Assessment
10. Battery Testing Workflow & Evidence Management
11. Battery Service & Lifecycle Record Intelligence
12. Battery Incident, Recall & Safety Notice Triage
13. Battery Warranty & Insurance Evidence Preparation
14. Battery Valuation & Residual-Value Analysis
15. Battery Second-Life & Recycling Pathway Assessment
16. Battery Compliance, Carbon & Sustainability Evidence

The catalogue is a planning baseline. Each Skill's package, implementation, rights, tests and validation status must be checked individually. This matrix does not mark any of the 16 as implemented or production-ready.

| Workspace | Potential use | Applicability gate |
|---|---|---|
| Road & Automotive | EV/hybrid battery identity, condition, charging, service and lifecycle evidence | Supported chemistry/configuration, authorised vehicle/BMS data, OEM and jurisdictional constraints |
| Aviation | Defined aircraft, ground-support or stationary energy asset use cases only | Explicit asset/use-case approval, aviation expert review, authorised data and safety assessment |
| Maritime | Defined vessel, port, onboard or stationary energy asset use cases | Asset-specific marine review, authorised data and no interface to protected vessel controls |
| Railway | Defined rolling-stock, depot or stationary energy asset use cases | Railway-specific safety and cybersecurity review; no signalling/train-control integration |
| Heavy Equipment | Supported mobile/industrial equipment battery and energy use cases | Equipment-class, duty-cycle, chemistry and manufacturer-context validation |
| Public Transport | Electric fleet, depot charging and stationary storage | Operator-authorised data, vehicle/depot identity and operational review |
| Micromobility | Supported light-vehicle battery, charging and lifecycle workflows | Device/pack/charger compatibility, configuration evidence and incident escalation |

**Mandatory Battery & Energy constraints**
- No universal battery safety threshold or chemistry-agnostic safety claim.
- No replacement of BMS, protection electronics, OEM safety controls or accredited testing.
- Distinguish measured, reported, estimated, predicted, verified and human-approved states.
- A hash or digital passport alone does not prove physical identity, measurement accuracy, ownership or regulatory compliance.
- Any data/model use must have documented rights for the intended purpose, including commercial use where relevant.

---

## 5. Gap coverage cross-reference

The following matrix indicates which domains should consider each gap during package design. It is a planning relevance map, not a prevalence study or solution-completion score.

| Gap ID | Gap short name | Road | Aviation | Maritime | Railway | Heavy equipment | Public transport | Micromobility |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| GM-01 | Mobility data fragmentation | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| GM-02 | Asset identity fragmentation | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| GM-03 | Semantic interoperability | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| GM-04 | Cross-domain data exchange | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| GM-05 | Data ownership and access | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| GM-06 | Predictive intelligence fragmentation | ✓ | Contextual | Contextual | Contextual | ✓ | ✓ | ✓ |
| GM-07 | AI model reliability | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| GM-08 | AI explainability | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| GM-09 | Cross-domain reasoning | Contextual | Contextual | Contextual | Contextual | Contextual | Contextual | Contextual |
| GM-10 | Real-time intelligence | Contextual | Contextual | Contextual | Contextual | Contextual | ✓ | Contextual |
| GM-11 | Evidence provenance | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| GM-12 | Lifecycle fragmentation | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| GM-13 | Cybersecurity integration | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| GM-14 | Safety assurance | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| GM-15 | Skills supply-chain trust | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| GM-16 | Digital twin fragmentation | Contextual | Contextual | Contextual | Contextual | Contextual | Contextual | Contextual |
| GM-17 | Edge and offline continuity | Contextual | Contextual | Contextual | Contextual | Contextual | Contextual | Contextual |
| GM-18 | Cross-system workflow fragmentation | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| GM-19 | SME access to intelligence | ✓ | Contextual | Contextual | Contextual | ✓ | Contextual | ✓ |
| GM-20 | Global Skills economy fragmentation | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |

**Legend:** ✓ = normally relevant to the proposed workspace scope; Contextual = depends on the operator, use case, system boundary and available evidence.

---

## 6. Shared Skills versus domain-specific Skills

### 6.1 Shared foundational Skills

The repository's proposed Foundational 10 are intended as reusable platform-level Skills:
- FND-001 Mobility Data Interpretation
- FND-002 Universal Asset Identity
- FND-003 Mobility Context Understanding
- FND-004 Multi-Source Evidence Analysis
- FND-005 Mobility Event Reasoning
- FND-006 Predictive Intelligence
- FND-007 Simulation & Scenario
- FND-008 Human Approval & Escalation
- FND-009 Cross-System Interoperability
- FND-010 Explainable Mobility Decision Support

Their package implementation and test status must be verified independently. A shared Skill is reusable only when its input semantics, permissions, domain assumptions, limitations and acceptance evidence fit the receiving workspace.

### 6.2 Domain-specific Skills

Domain-specific Skills must be created only after:
1. defining a narrow use case and supported asset classes;
2. reviewing existing Skills to avoid duplication;
3. defining a versioned manifest and input/output schemas;
4. identifying authorised data sources and documented rights;
5. specifying permissions, prohibited actions and human review;
6. defining domain acceptance tests and accountable reviewers.

The candidate Skill names in Section 3 are not final catalogue entries. Do not assign IDs, publish marketplace listings or claim execution support until package contracts and implementation evidence exist.

---

## 7. Implementation sequence and decision gates

### Phase 0 — Shared controls and package governance
- Maintain the shared identity, tenant, permission, evidence, audit and Skill package contracts.
- Validate domain manifests and referenced package files.
- Establish rights-review and safety-review records.
- Create domain-specific synthetic fixtures only where AXIS has the right to create and use them.
- Gate: no domain pilot until identity, access, evidence and prohibited-action controls are tested.

### Phase 1 — Road & Automotive reference workspace
- Define one bounded vehicle/fleet use case.
- Specify asset identity, service evidence and one authorised read-only integration.
- Reuse shared platform contracts; avoid creating duplicate services.
- Gate: demonstrate data lineage, identity-conflict handling, tenant isolation and domain-reviewed acceptance tests.

Road & Automotive is recommended as the first reference workspace because it can reuse the Battery & Energy vertical where applicable and provides a practical route to validate common vehicle/fleet patterns. This is a sequencing recommendation, not a claim that it is inherently lower risk in every deployment.

### Phase 2 — Heavy Equipment and Micromobility
- Reuse only validated identity, evidence and Skill contracts.
- Add equipment-class/device-specific schemas, permissions and acceptance fixtures.
- Gate: prove that shared models do not silently generalise across incompatible asset classes.

### Phase 3 — Public Transport
- Add operator, depot, service and fleet semantics.
- Establish privacy, event-time and workflow accountability controls.
- Gate: operator-reviewed operational scenarios and access-control evidence.

### Phase 4 — Maritime
- Add vessel and marine-equipment package definitions.
- Confirm approved data sources and maritime safety boundaries.
- Gate: domain review and read-only integration assurance.

### Phase 5 — Aviation and Railway
- Treat as high-assurance domain programmes, not routine extensions.
- Establish domain owners, specialist reviewers, formal hazard/security assessments and approved interfaces.
- Keep early scope evidence-centred and read-only.
- Gate: no operational deployment until independent, domain-appropriate assurance and all applicable approvals are recorded.

Phases may overlap for research and package specification, but release gates must not be skipped.

---

## 8. Traceability and release evidence requirements

For every domain capability, maintain a traceable record containing:
- domain ID and package version;
- capability/use-case identifier;
- linked GM gap IDs;
- shared services and Skill IDs consumed;
- data sources, owners, permissions and intended-use rights;
- schemas, ontology and mapping versions;
- security and tenant-scope requirements;
- hazards, prohibited actions and human-review gates;
- test case IDs, execution date, result and environment;
- domain reviewer role and review outcome;
- implementation status and evidence references;
- known limitations, unsupported contexts and release decision.

A capability cannot be marked **validated** solely because a test passed on synthetic fixtures. Validation must match the stated use case and include appropriate representative evidence and qualified domain review. A deployment claim must identify the actual environment and release.

---

## 9. Open decisions before implementation

The following decisions remain open and must be resolved through project governance:
1. Accountable domain owner and reviewer roles for each of the seven workspaces.
2. First Road & Automotive pilot use case, asset class and customer/operator profile.
3. Approved source systems and written data/software permissions.
4. Domain-specific ontology and schema ownership/versioning.
5. Which candidate domain Skills are distinct from existing shared or Battery & Energy Skills.
6. Domain-specific regulatory applicability and safety review plan.
7. Required service levels, data residency, retention and operational support.
8. Commercial packaging, pricing and marketplace publication criteria.
9. Independent assurance scope for Aviation and Railway, and any other safety-critical use case.

Unknown decisions must remain marked open; they must not be filled with assumptions.

---

## 10. Limitations and governance statement

This matrix is an internal proposed engineering planning artefact. It is not a legal opinion, regulatory assessment, safety case, certification, independent assurance report, market validation or investment offer. It does not establish that AXIS has access to any external dataset, API, technical publication, operator system or proprietary software.

All third-party material must be excluded unless a licence or documented permission clearly authorises the intended use, including commercial use where relevant. Where rights are unclear, obtain written permission or do not use the material. Preserve applicable attribution and share-alike requirements.

**End of document.**


---

## 4. Road infrastructure operations capabilities (proposed addition)

The Road & Automotive workspace is extended with three related capability groups. These are shared-platform-enabled domain packages, not new standalone platforms.

| Capability group | Primary workspace | Additional relevance | Shared foundations | Principal gap links | Candidate functions |
|---|---|---|---|---|---|
| Authorised camera operations management | Road & Automotive | Public Transport; selected port, rail or airport asset estates only after separate domain review | Asset identity, authorised integration gateway, evidence ledger, privacy/retention policy, RBAC/ABAC, audit, incident workflow | GM-05, GM-08, GM-11, GM-13, GM-14, GM-17, GM-18 | Camera asset inventory, health/connectivity status, feed availability metadata, incident evidence references, maintenance, access/retention audit |
| Road-sign asset management | Road & Automotive | Public Transport corridors and micromobility infrastructure where road-authority scope applies | Geospatial asset registry, ontology, evidence/provenance, maintenance workflow, human review | GM-02, GM-03, GM-08, GM-11, GM-14, GM-18 | Sign inventory/location, condition, damage/obstruction reporting, inspection and maintenance scheduling, repair evidence |
| Parking facility and bay management | Road & Automotive | Public Transport depots/interchanges and authorised shared-mobility facilities | Asset/space identity, event ingestion, occupancy confidence, workflow, commercial/payment integration, audit | GM-01, GM-03, GM-04, GM-05, GM-10, GM-18, GM-19 | Facility/zone/bay registry, occupancy and availability estimates, reservations if authorised, maintenance, payment reconciliation if separately approved |

### 4.1 Mandatory privacy, authority and safety boundaries

- Camera access must have documented lawful authority, a specific purpose, role/case-based access, data minimisation, retention/deletion controls and auditable exports. A privacy impact assessment is required where applicable.
- No facial recognition, biometric identification, persistent person tracking or individual profiling is included in this capability baseline.
- Camera-derived observations are evidence candidates, not automatic legal determinations. Human review is required for incident evidence and any consequential action.
- Road-sign recognition or condition analysis is advisory. Uncertain or safety-critical observations must be escalated to an authorised road authority or qualified reviewer.
- AXIS does not autonomously change traffic signs, control signal phases, direct road users, issue penalties, determine infringements, authorise towing or certify statutory compliance.
- Parking occupancy must expose source, timestamp, confidence and stale-data status. Probabilistic occupancy must not be presented as verified fact.
- Reservations, payments, enforcement or third-party camera/sensor connections require separate written permissions, jurisdiction-specific review and dedicated security/compliance assessment.
- No raw video, personal data, third-party datasets or proprietary software may be included without documented rights and lawful authority covering the intended use, including commercial use where relevant.

### 4.2 Minimum evidence before pilot

1. Written authority and data/API permissions for every camera, sign inventory, sensor, parking operator and payment interface.
2. Privacy and data-protection assessment, purpose/retention schedule, access matrix and incident process.
3. Road-authority and jurisdiction-specific review of sign classifications, location data and safety escalation.
4. Tests for camera access denial, retention/deletion, export audit and no biometric/person-tracking capability.
5. Tests for sign identity/location conflicts, uncertain recognition, damaged/obstructed sign escalation and human confirmation.
6. Tests for parking occupancy staleness, sensor conflicts, accessible-bay restrictions, duplicate events and payment reconciliation boundaries.
7. Demonstration that no autonomous penalty, towing, traffic control or statutory approval action can be triggered.

The detailed package specification is maintained at `domains/road_automotive/capabilities/road-infrastructure-operations.yaml`. The package remains proposed and has no live camera, road-sign, parking, payment or enforcement integration.
