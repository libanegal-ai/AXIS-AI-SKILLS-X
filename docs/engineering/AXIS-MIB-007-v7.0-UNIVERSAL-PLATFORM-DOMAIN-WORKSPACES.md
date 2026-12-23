# AXIS Universal Platform & Domain Workspace Architecture
## Master Implementation Blueprint v7.0

**Document ID:** AXIS-MIB-007  
**Version:** 7.0  
**Date:** 23 December 2026  
**Owner:** Axis Ledger Lab Ltd.  
**Project:** AXIS AI SKILLS X  
**Status:** Proposed architecture baseline — subject to engineering review, owner approval, domain validation, security review and implementation evidence  
**Supersedes planning baseline:** AXIS-MIB-006 v6.0, while retaining its 30-module inventory, 15 logical layers, 20 global gaps and release gates unless explicitly amended  
**Repository:** `libanegal-ai/AXIS-AI-SKILLS-X`

---

## 1. Executive decision

AXIS will be designed as **one Universal Global Mobility Intelligence Platform**, not as seven disconnected platforms.

The platform will expose **seven domain-specific workspaces** on top of shared AXIS infrastructure:

1. Road & Automotive Intelligence Workspace
2. Aviation Intelligence Workspace
3. Maritime Intelligence Workspace
4. Railway Intelligence Workspace
5. Heavy Equipment Intelligence Workspace
6. Public Transport Intelligence Workspace
7. Micromobility Intelligence Workspace

**Battery & Energy Intelligence is a cross-domain vertical**, not an eighth core mobility domain. It provides battery and energy capabilities to whichever domains and use cases have applicable battery/energy assets.

Each workspace may have its own user experience, domain Skills, workflows, data contracts, integrations, regulatory profiles and acceptance tests. They share the same governed platform foundations: identity, tenant isolation, asset identity, Skills registry/runtime, evidence, policy, audit, API gateway, observability and (where enabled) commercial services.

A shared platform does not mean every domain is implemented, integrated, validated or available at launch.

## 2. Architecture at a glance

```text
                 AXIS UNIVERSAL MOBILITY PLATFORM
  Identity | Tenants | API | Skills Registry & Runtime | Evidence
  Trust & Policy | Audit | Workflow | Data Interoperability
  Security | Observability | Developer Platform | Marketplace
                              |
       +----------+-----------+----------+-----------+
       |          |           |          |           |
     ROAD      AVIATION    MARITIME   RAILWAY    HEAVY EQUIP.
       |          |           |          |           |
   Domain UX   Domain UX   Domain UX  Domain UX   Domain UX
   Skills      Skills      Skills     Skills      Skills
   Workflows   Workflows   Workflows  Workflows   Workflows
   Data rules  Data rules  Data rules Data rules  Data rules
       |
  PUBLIC TRANSPORT WORKSPACE       MICROMOBILITY WORKSPACE
       |                                   |
       +-------------------+---------------+
                           |
             BATTERY & ENERGY VERTICAL
     Shared capabilities, invoked only where applicable
```

The diagram is conceptual. It does not prescribe separate deployment units or claim that every integration exists.

## 3. What is shared and what is domain-specific?

### 3.1 Shared AXIS platform services

These are implemented once where technically appropriate and consumed by all enabled workspaces:

- Organisation, user, tenant and service identity; authentication and authorisation.
- Universal asset identity framework with domain-specific identifier profiles.
- Skills manifest, registry, versioning, permissions, runtime and execution audit.
- Evidence metadata, provenance, access control and verification-state handling.
- API gateway, SDK, event envelope and integration governance.
- Workflow orchestration, human review and approval separation.
- Policy, safety governance, compliance traceability and change control.
- Data quality primitives, timestamps, units, lineage and schema validation.
- Security controls, secrets integration, monitoring, logging and incident response.
- Shared developer experience and, when commercially approved, marketplace, metering and finance services.

A shared service must support domain-specific policy and schemas. Shared identity must not collapse different asset identity systems into one unqualified identifier.

### 3.2 Domain-specific workspace components

Each workspace owns its domain-specific:

- Ontology, terminology, asset classes and identifier mappings.
- Data schemas, units, event types and quality rules.
- Domain Skills and agent workflows.
- External-system adapters and approved source catalogue.
- Applicable standards and regulatory applicability profiles.
- Hazard analysis, prohibited actions and escalation rules.
- Domain-specific test fixtures, expert review and acceptance criteria.
- Dashboard views, role permissions and operational reports.

Domain workspaces may be delivered as separate frontend applications or as modules within one application. This is a deployment and product decision, not a requirement to duplicate the backend platform.

## 4. Seven domain workspaces

| Workspace | Main asset/context scope | Illustrative capability areas (proposed) |
|---|---|---|
| Road & Automotive | Cars, vans, trucks, motorcycles, EVs and fleets; road context | Asset passport, maintenance evidence, diagnostics structuring, fleet intelligence, charging context |
| Aviation | Aircraft, components, maintenance and aviation operations | Maintenance evidence, component lifecycle, technical-record traceability, operational data interpretation |
| Maritime | Vessels, marine equipment, ports and maritime operations | Vessel/equipment records, maintenance evidence, voyage/port context, lifecycle traceability |
| Railway | Rolling stock, rail assets, infrastructure and rail operations | Asset lifecycle, inspection evidence, maintenance planning support, operational event analysis |
| Heavy Equipment | Construction, mining, agricultural and industrial mobile equipment | Equipment identity, utilisation, maintenance evidence, condition context, fleet reporting |
| Public Transport | Bus, coach and other public transport fleets and services | Fleet operations, service reliability, maintenance evidence, charging/fuelling context |
| Micromobility | E-bikes, e-scooters and shared/light mobility assets | Device identity, battery context, fleet status, charging and lifecycle evidence |

These capability areas are planning examples, not claims of completed Skills, validated performance or authorised integrations.

### 4.1 Road & Automotive workspace
A domain workspace for road vehicles and fleet use cases. It may consume Battery & Energy Skills for supported EV/hybrid or stationary charging contexts. It must not control or replace OEM/BMS protection functions.

### 4.2 Aviation workspace
A specialised workspace for aviation asset records, technical evidence and approved operational data interpretation. It must not replace certified avionics, air traffic systems, approved maintenance organisations, airworthiness decisions or safety-critical controls. Any aviation workflow requires aviation-specific expert, legal and safety review.

### 4.3 Maritime workspace
A specialised workspace for vessels, marine equipment and port-related records. It must not replace navigation, propulsion protection, vessel safety systems, statutory survey or accountable maritime decisions.

### 4.4 Railway workspace
A specialised workspace for rolling stock, infrastructure and maintenance evidence. It must not connect to or control signalling, train protection or safety-critical railway control unless separately authorised, independently assured and explicitly scoped. Initial AXIS use should remain advisory and evidence-centred.

### 4.5 Heavy Equipment workspace
A specialised workspace for mobile and industrial equipment. Asset identity, operating context, maintenance records and energy/battery information require equipment-class-specific data models and review.

### 4.6 Public Transport workspace
A specialised workspace for public transport operators and fleets. It may reuse road/fleet capabilities while maintaining service, route, depot, operator and passenger-service context as distinct domain records.

### 4.7 Micromobility workspace
A specialised workspace for light electric and shared mobility assets. Device identity, battery configuration, charging, service and fleet lifecycle rules must be validated for each supported class and manufacturer context.

## 5. Battery & Energy as a cross-domain vertical

Battery & Energy is a shared capability family, not an independent core domain in the seven-domain count.

The existing proposed 16-skill Battery & Energy catalogue remains a specialised vertical:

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

The catalogue is proposed domain scope; each Skill's implementation and validation status must be read from its own package and test evidence. It must not be assumed that all 16 are production-ready or commercially cleared.

Battery & Energy may be consumed by Road & Automotive, Heavy Equipment, Public Transport, Micromobility, and stationary/critical-power contexts where applicable. Aviation, Maritime and Railway use is conditional on asset applicability, approved data access and domain-specific safety/regulatory review. No blanket assumption of cross-domain battery applicability is permitted.

No universal battery safety thresholds. Chemistry, pack configuration, operating application, source provenance, measurement uncertainty and approved limits must be explicit. AXIS remains read-only/advisory and does not replace BMS, protection electronics, OEM controls or accredited testing.

## 6. Domain package and workspace contract

Every domain workspace must provide a reviewed domain package with at least:

- `domain.yaml`: domain ID, owner, version, supported scope and status.
- `ontology/`: terms, asset types, relationships and identifier profiles.
- `schemas/`: input/output/event contracts with versioning.
- `skills/`: domain Skills and their manifests.
- `workflows/`: governed workflow definitions and human-review points.
- `integrations/`: authorised adapter contracts; no undocumented scraping or access.
- `regulatory/`: jurisdictional applicability register and change-control metadata.
- `safety/`: hazards, prohibited actions, escalation and human accountability.
- `tests/`: synthetic fixtures, conformance tests and domain acceptance scenarios.
- `docs/`: operating model, limitations, data rights and implementation report.

This is a proposed package convention. Create actual package directories only after checking repository paths and assigning ownership. A manifest or folder is not proof of a live integration or validated capability.

### 6.1 Minimum domain metadata

Each domain package must declare:

- stable domain identifier and semantic version;
- accountable technical/domain owner;
- supported asset classes and explicit exclusions;
- source systems and evidence of access permission;
- data classifications, rights and retention requirements;
- jurisdiction and standards applicability status;
- Skill IDs, dependency versions and permissions;
- human review requirements and prohibited automated actions;
- acceptance criteria and latest executed test references;
- implementation state: proposed, specified, implemented, tested, reviewed, validated or deployed.

Unknown values remain unknown; they must not be inferred or silently defaulted.

## 7. Multi-tenant and data isolation model

The platform may share infrastructure while preserving strict tenant, organisation, asset and domain boundaries:

- Tenant identity is derived from trusted authenticated host context, never trusted from an unverified request body.
- Domain context is an authorised scope, not a substitute for tenant authorisation.
- Every data access and Skill execution must check tenant, actor, asset and domain permissions.
- Cross-domain access is denied by default and granted only through explicit policy and audit.
- Shared Skills receive only the minimum authorised data required for their declared purpose.
- Evidence references must be checked for tenant and asset scope before and after execution.
- Domain-specific retention, residency and regulatory constraints must be enforced.
- Human approval is a separate trusted workflow; an AI Skill cannot assert that a human approved an action.

## 8. Product experience and commercial model

### 8.1 User experience

AXIS may provide one global console with domain-specific workspaces and role-based navigation. A user may be granted access to one or several workspaces. The experience should avoid forcing users to navigate irrelevant domains.

Each workspace may have:
- domain dashboard and operational views;
- domain Skills catalogue and execution history;
- asset and lifecycle records;
- evidence and human-review queue;
- domain reports and integration status.

### 8.2 Commercial separation

The shared platform may support common account, billing and metering infrastructure. Product packaging, pricing, subscriptions and enterprise contracts may differ by workspace and customer type. Domain pricing is not yet validated.

A domain-specific commercial offer does not require a separate technical platform. Financial reporting must preserve product, tenant, publisher and transaction attribution without weakening tenant isolation.

## 9. Delivery sequence

Do not attempt to build and launch all seven domains simultaneously.

| Stage | Proposed focus | Required exit evidence |
|---|---|---|
| 0. Shared foundation | Identity, tenant boundaries, Skills contracts/runtime, evidence, audit, security | Architecture review, automated tests, rights register and security acceptance |
| 1. First controlled vertical | Battery & Energy plus bounded Road & Automotive use case | Domain expert review, data rights, representative data validation and pilot acceptance |
| 2. Reusable workspace pattern | Public Transport and Heavy Equipment, subject to customer/data access | Domain package conformance, authorised integration and acceptance tests |
| 3. Additional specialist domains | Micromobility and Maritime | Specialist domain review, safety boundaries, data permissions and pilot evidence |
| 4. High-assurance domains | Aviation and Railway | Independent domain safety/security review, approved interfaces and explicit assurance gates |
| 5. Federation and scale | Cross-domain exchange, additional jurisdictions and partners | Interoperability conformance, operational resilience, legal review and controlled release |

This order is a planning proposal, not a fixed commitment. Customer demand, access to domain experts, regulatory obligations and integration readiness may change the sequence. Aviation and Railway are not to be treated as routine extensions of road-vehicle software.

## 10. Relationship to the existing AXIS architecture

This v7.0 workspace model refines, rather than replaces, the v6.0 architecture:

- The 15 logical architecture layers remain shared platform responsibilities.
- The 30 AX-M01 to AX-M30 modules remain the proposed logical module inventory.
- The 10 strategic capability groups remain cross-cutting capability groupings, not extra modules.
- The 7 core domains become separately governed workspace packages.
- Battery & Energy remains a cross-domain vertical.
- The 16 target product interfaces in v6.0 remain a long-term interface inventory; domain workspaces can be implemented as views within those interfaces rather than requiring one standalone app per domain.

No new module count is introduced by this document. Domain packages are product/domain boundaries, not automatically new deployable microservices.

## 11. Repository implementation plan

Proposed repository structure (subject to path audit before creation):

```text
domains/
  road-automotive/
  aviation/
  maritime/
  railway/
  heavy-equipment/
  public-transport/
  micromobility/
verticals/
  battery-energy/
standards/
  domain-package/
  domain-data-contracts/
  cross-domain-interoperability/
docs/
  engineering/
  domains/
```

The existing Battery & Energy Skill packages remain under their current paths unless a separately reviewed migration is approved. Do not move or duplicate packages merely to make the tree look symmetrical.

Recommended next engineering deliverables:
1. Domain Package Standard v1.0 and domain manifest schema.
2. Seven-domain capability and gap traceability matrix.
3. Domain-by-domain safety, data-rights and regulatory applicability registers.
4. First Road & Automotive domain package, reusing existing validated-to-date foundations without overstating them.
5. Battery & Energy cross-domain interface contract and per-domain applicability matrix.
6. Workspace/API authorization model and domain acceptance test harness.

## 12. Evidence and release discipline

For every domain and workspace, distinguish:

- **Proposed:** scope or design intent only.
- **Specified:** reviewed contract or design exists.
- **Implemented:** code exists in the repository.
- **Tested:** named tests were executed and results recorded.
- **Reviewed:** relevant technical/security/domain review evidence exists.
- **Validated:** defined acceptance criteria were met against appropriate evidence.
- **Deployed:** an identified environment is running the release.

A successful unit test does not establish domain validation, regulatory compliance, safety assurance or production readiness. A GitHub directory, dashboard mock-up or API contract does not establish a live product.

All third-party datasets, code, software, standards content and other materials must have a licence or documented permission covering intended use, including commercial use where relevant. If rights are unclear, exclude the material pending written permission.

## 13. Approval status

**Status:** Proposed architecture baseline v7.0. This document records the approved-in-chat direction to use one shared AXIS platform with seven domain-specific workspaces and Battery & Energy as a cross-domain vertical. It is not, by itself, production approval, domain certification, funding approval or evidence that the seven workspaces have been implemented.

**End of document.**
