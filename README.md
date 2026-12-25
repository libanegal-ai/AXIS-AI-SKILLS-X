# AXIS AI SKILLS X
### Universal Mobility AI Skills Infrastructure

**Intelligence. Interoperability. Orchestration. Trust.**

AXIS AI SKILLS X is a proposed universal infrastructure for discovering, licensing, integrating, orchestrating, executing and governing AI Skills across the global mobility ecosystem.

It is designed to connect developers, AI agents, technology providers and organisations through standardised Skill interfaces, secure execution infrastructure, interoperable workflows and evidence-based governance.

---

## Company Ownership — AXIS Battery & Energy Skills

**Declared IP owner:** AXIS Ledger Lab Ltd, United Kingdom. The company is identified as the owner of the AXIS Battery & Energy Skills project and its company-created intellectual property. This ownership statement does not automatically transfer or clear third-party code, datasets, dependencies, trademarks or other externally licensed materials.

- [AXIS Battery & Energy Skills Rights and Licence Register](skills/battery-energy/RIGHTS-AND-LICENCE-REGISTER-2026-12-25.md)
- [Commercial Release Gate Tracker](skills/battery-energy/RELEASE-GATE-TRACKER-2026-12-25.md)

**Release status:** 16 Skills remain draft; commercial distribution and production release remain on HOLD until the applicable rights, technical, safety, privacy, security and operational gates are evidenced and approved.

## 1. Vision

To establish a universal infrastructure layer through which mobility intelligence, AI capabilities and specialised Skills can be accessed, composed and governed across different industries, platforms and operational environments.

AXIS aims to make mobility-related AI capabilities more interoperable, reusable, discoverable and commercially accessible.

## 2. The Seven Mobility Domains

AXIS is designed around seven connected mobility domains:

| Domain | Scope |
|---|---|
| Road & Electric Mobility | Vehicles, EVs, batteries, charging and mobility intelligence |
| Aviation | Aircraft operations, aviation intelligence and maintenance workflows |
| Maritime | Ships, ports, marine systems and maritime operations |
| Railway | Rail infrastructure, rolling stock and railway operations |
| Heavy Equipment | Industrial machinery, construction and specialist equipment |
| Public Transport | Buses, transit networks and passenger mobility |
| Micromobility | E-bikes, e-scooters and lightweight mobility systems |

Domain-specific Skills and integrations will be developed and validated independently. Inclusion in the strategic scope does not imply that every domain is already implemented.

### Cross-domain Safety & Security Intelligence

AXIS also includes a separate cross-domain Safety & Security Intelligence vertical for people, facilities, physical assets and critical infrastructure. It is not an eighth mobility domain. Its initial 12 Skills cover human hazard triage, evacuation readiness, crowd safety, lone-worker check-ins, structural condition, fire/life-safety readiness, utility resilience, access-control review, incident evidence, contractor work permits, environmental exposure and business continuity. These are evidence-based, read-only decision-support Skills with mandatory human review; they do not operate alarms, access systems, suppression equipment, machinery or emergency dispatch.

## 3. Core Infrastructure

The proposed platform is organised into:

- **15 Architecture Layers** — the structural foundation of the platform.
- **30 AI Engines** — 30 deterministic, evidence-bounded baseline algorithms are implemented and tested; they are not calibrated domain prediction or safety models.
- **16 AI Agents** — 16 read-only workflow templates are implemented with per-call tool authorisation, exact-input human approval, idempotency and audit; no autonomous agent deployment is claimed.
- **12 Product Surfaces** — twelve tenant/actor/permission-gated backend adapter contracts and authenticated HTTP routes are implemented; test adapters pass CI, but all twelve production backends are not yet deployed.
- **Universal Mobility Protocol (UMP)** — canonical envelopes, capability negotiation, approved invocation, async job state, cancellation and event persistence contracts are implemented; no live broker or external interoperability certification is claimed.

The implementation status is bounded by the exact CI evidence and remaining external release gates in the [Master Project Completion Register](docs/operations/AXIS-MASTER-PROJECT-COMPLETION-REGISTER-v1.0.md). UMP remains an AXIS protocol proposal until independently interoperable implementations are demonstrated.

## 4. Core Capabilities

### Skills Registry
A central registry for discovering, registering, categorising and managing AI Skills.

### Universal Skill Manifest
A structured definition for Skill identity, version, capabilities, permissions, dependencies, licensing and execution requirements.

### Skills Execution Engine
A controlled execution environment for running approved Skills with defined resource and permission boundaries.

### AI Agent Orchestration
Coordination of multiple Skills and AI agents through structured workflows and dependency management.

### Universal API Infrastructure
Consistent interfaces for developers, enterprise systems, AI applications and external integrations.

### Security & Trust Infrastructure
Identity, access control, tenant isolation, package integrity, dependency security and execution governance.

### Evidence & Verification
Structured records for provenance, testing, execution history and verification outcomes.

### Skills Marketplace
A proposed commercial ecosystem for Skill discovery, licensing, distribution, billing and publisher compensation.

### Mobility Intelligence Integration
Domain-specific adapters and integration interfaces for the seven mobility sectors.

### Global Interoperability
A proposed framework for federation, portability and cross-platform communication.

## 4.0 Interactive Product Prototype

**Open the AXIS interactive prototype:** [Universal Mobility Intelligence Workspace](apps/axis-universal-mobility-prototype/index.html)

The prototype provides a unified walkthrough of the seven mobility domains, asset registry, representative Skills catalogue, evidence metadata, governed execution simulation, GCTI/trust controls, marketplace preview, finance concepts and developer API model. Its product screens use synthetic sample data. An optional authenticated API panel can call the existing same-origin infrastructure endpoints when a trusted host injects short-lived OIDC access-token and active-tenant providers. The other demo screens remain synthetic; no AI Skills are executed.

- [Prototype guide and demonstration journeys](docs/product/AXIS-INTERACTIVE-PROTOTYPE-GUIDE-v0.1.0.md)
- [Prototype conformance workflow](.github/workflows/axis-prototype-conformance.yml)

**Status:** Interactive front-end prototype with an optional authenticated infrastructure API bridge. Not a deployed backend, production service, safety system, payment system or compliance certification.

## 4A. Functional MVP Asset and Skills Catalogue APIs

The first tenant-scoped product catalogue APIs are implemented as read-only backend services: `GET /v1/assets`, `GET /v1/skills` and `GET /v1/evidence`. They use the shared authenticated principal, signed PostgreSQL tenant context, forced RLS and bounded pagination. The Asset Registry schema is in `services/asset_registry/migrations/001_universal_assets.sql`; the Skill catalogue reader uses the immutable Skill registry; the Evidence Vault reads the append-only execution evidence ledger. The prototype Asset, Skills and Evidence pages can request their tenant-scoped catalogues when a trusted authenticated host is configured; otherwise they explicitly use synthetic demo records. Marketplace, finance and execution studio remain demonstration-only. See the [Functional MVP integration boundary](docs/engineering/AXIS-FUNCTIONAL-MVP-INTEGRATION-BOUNDARY-v0.1.md) and [release gates](docs/operations/AXIS-FUNCTIONAL-MVP-RELEASE-GATES-v1.0.md).

## 4A. World-Class Infrastructure Blueprint

The 30-engine and 16-agent specification catalogues are in [AI Engine Registry](services/ai_engine_registry/README.md) and [Agent Registry](services/agent_registry/README.md). They are tested catalogue definitions, not deployed engines or autonomous agents. The engineering north star, capability groups, assurance model, security baseline, delivery roadmap and release gates are maintained in the [AXIS World-Class Universal Skills Infrastructure Blueprint v1.0](docs/engineering/AXIS-WORLD-CLASS-UNIVERSAL-SKILLS-INFRASTRUCTURE-BLUEPRINT-v1.0.md). It is a strategic target; implementation status is tracked separately in the completion register and CI evidence.

## 4B. Universal Infrastructure, Human & Asset Safety-Security

The cross-domain Safety & Security Intelligence vertical is governed by the [AXIS Universal Infrastructure, Human & Asset Safety-Security Architecture v1.0](docs/engineering/AXIS-UNIVERSAL-INFRASTRUCTURE-HUMAN-ASSET-SAFETY-SECURITY-v1.0.md). The initial catalogue contains 12 draft, read-only, evidence-based Skills. They require qualified human review and do not operate physical security, alarms, suppression systems, machinery or emergency dispatch. Its defensive threat scenarios and verification requirements are defined in the [AXIS Safety & Security Threat Model v1.0](docs/security/AXIS-SAFETY-SECURITY-THREAT-MODEL-v1.0.md).


## 4C. Completion Release Engineering

The repository now includes:
- Thirty baseline AI-engine algorithms with per-engine test fixtures.
- Sixteen read-only agent workflow templates with mandatory tool-scope checks, exact-input human approval and idempotent audit-backed execution.
- Twelve tenant-aware product-surface adapter contracts and authenticated HTTP routes.
- Marketplace usage-to-finance journal bridge, signed provider webhook processing, payout receipt verification boundary and provider-statement reconciliation contracts.
- UMP capability negotiation, asynchronous invocation/job state and cancellation contracts.
- Strict HTTPS/RS256 OIDC configuration validation, KMS/HSM adapter interfaces, fail-closed readiness checks, Prometheus HTTP metrics, Kubernetes deployment templates and evidence-bound production release gates.

The consolidated [Completion Release Conformance run](https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51624047953) passed on its recorded commit. The [Mobility & Safety conformance run](https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51623933537) passed all 23 jobs, and the [Foundational 10 conformance run](https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51624064681) passed all 21 jobs. These are exact-commit test results, not production deployment or independent assurance.

**Release status: not production-approved.** The Kubernetes files are templates with deliberate image/domain/secret-store placeholders. No live cluster, immutable production image, real OIDC tenant, cloud KMS/HSM, payment provider/bank account, backup/restore rehearsal, full monitoring/alert routing or independent security review is evidenced. See the [Production Deployment Runbook](docs/operations/AXIS-PRODUCTION-DEPLOYMENT-RUNBOOK-v1.0.md) and [Master Completion Register](docs/operations/AXIS-MASTER-PROJECT-COMPLETION-REGISTER-v1.0.md).

## 5. Architecture Overview

The engineering architecture is designed around 15 logical layers:

1. User Experience & Access
2. Identity & Organisation Management
3. Developer & API Access
4. Skills Registry & Discovery
5. Universal Skill Standards
6. Security & Trust
7. Licensing & Permissions
8. Execution Runtime
9. AI Agent Orchestration
10. Integration & Connectivity
11. Data & Knowledge Infrastructure
12. Evidence & Verification
13. Marketplace & Commercial Services
14. Mobility Domain Intelligence
15. Global Infrastructure & Operations

The layers are intended to operate as a modular, API-first, cloud-native and event-driven architecture.

## 6. Execution Lifecycle

A proposed standard Skill lifecycle:

`DISCOVER → REGISTER → VALIDATE → LICENSE → AUTHORISE → EXECUTE → VERIFY → MONITOR → PUBLISH`

Each stage has defined governance requirements. A Skill must not execute merely because it is publicly discoverable or registered.

## 7. Security Architecture

Security is a foundational engineering requirement.

The proposed controls include:

- Authentication and authorisation.
- Role-based and attribute-based access control.
- Tenant isolation.
- Permission-scoped execution.
- CPU, memory, time and storage limits.
- Deny-by-default filesystem and network access.
- Scoped secret management.
- Signed Skill packages.
- Dependency scanning and Software Bill of Materials (SBOM).
- Execution logging and audit trails.
- Revocation and incident response mechanisms.
- Secure API and service-to-service communication.

Security controls require implementation, testing and independent review before production authorisation.

## 8. Evidence & Governance

AXIS distinguishes between different levels of output:

| Classification | Meaning |
|---|---|
| INFORMATIONAL | General information |
| ESTIMATED | Calculated or inferred estimate |
| PREDICTIVE | Model-generated prediction |
| RECOMMENDATION | Suggested action |
| VERIFIED | Supported by a defined verification method and competent evidence |
| HUMAN_APPROVED | Explicitly approved by an authorised person |
| BLOCKED | Restricted, rejected or prevented from execution |

Human approval does not automatically constitute technical verification.

## 9. Commercial Infrastructure

The proposed commercial layer is designed to support:

- Free and paid Skills.
- Publisher-defined licensing.
- Enterprise subscriptions.
- API-based usage billing.
- Usage-based pricing.
- Marketplace commissions.
- Publisher payouts.
- Transaction records and reconciliation.
- Refund and chargeback workflows.

Commercial reporting will distinguish gross merchandise value (GMV), platform revenue, publisher liabilities, recognised revenue, cash receipts, refunds, taxes and operating costs.

## 10. Engineering Roadmap

Development follows nine milestone-based engineering stages. Progress is determined by deliverables and acceptance tests, not assumed calendar completion.

| Milestone | Engineering Focus |
|---|---|
| M1 | Core Foundation |
| M2 | Universal Skills Standard |
| M3 | Security & Trust |
| M4 | Execution Infrastructure |
| M5 | AI Orchestration |
| M6 | Evidence & Governance |
| M7 | Mobility Ecosystem |
| M8 | Commercial Infrastructure |
| M9 | Global Infrastructure & Interoperability |

Each milestone requires demonstrable implementation and passing acceptance tests.

Production authorisation additionally requires independent security review, privacy and legal review, operational readiness and explicit approval.

## 11. Technology Principles

AXIS is designed to follow these engineering principles:

- API-first architecture.
- Modular and extensible services.
- Cloud-native deployment.
- Event-driven communication.
- Secure-by-design development.
- Multi-tenant architecture.
- Versioned interfaces and schemas.
- Observability and auditability.
- Interoperability and portability.
- Evidence-based governance.

Technology selections and implementation details remain subject to engineering validation.

## 12. Intellectual Property & Third-Party Licensing

All incorporated software, datasets, models, documentation and other materials must have documented rights permitting their intended use.

Commercial use requires an appropriate licence or written permission. Public availability alone does not establish permission.

Attribution, share-alike and other licence obligations must be respected. Materials with unclear rights are excluded until permission is established.

## 13. Repository Structure

The intended repository structure is:

```text
AXIS-AI-SKILLS-X/
│
├── README.md
├── LICENSE
├── SECURITY.md
├── CONTRIBUTING.md
├── CHANGELOG.md
│
├── docs/
│   ├── architecture/
│   ├── engineering/
│   ├── security/
│   ├── governance/
│   ├── universal-mobility-protocol/
│   └── roadmap/
│
├── standards/
│   ├── skill-manifest/
│   ├── api-contracts/
│   └── schemas/
│
├── services/
│   ├── identity/
│   ├── registry/
│   ├── execution/
│   ├── orchestration/
│   ├── evidence/
│   └── marketplace/
│
├── integrations/
│   ├── road-mobility/
│   ├── aviation/
│   ├── maritime/
│   ├── railway/
│   ├── heavy-equipment/
│   ├── public-transport/
│   └── micromobility/
│
├── tests/
├── examples/
└── .github/
    └── workflows/
```

This is a proposed repository layout; directory presence does not imply that the associated services have been implemented.

## 14. Current Project Status

**Engineering status:** Proposed implementation-ready architecture baseline.

**Master specification:** `AXIS-AISX-MTEB-005`

**Version:** 4.1

**Development approach:** Milestone-based engineering with acceptance criteria.

The architecture defines the intended system and implementation direction. It is not a claim of a completed, independently audited or production-authorised platform.

## 15. Project Ownership

**Project:** AXIS AI SKILLS X  
**Organisation:** Axis Ledger Lab Ltd  
**Category:** AI Infrastructure · Mobility Intelligence · Developer Infrastructure · AI Skills Ecosystem  
**Positioning:** Universal Mobility AI Skills Infrastructure

## 16. Long-Term Objective

AXIS aims to provide a shared infrastructure through which specialised mobility AI capabilities can be discovered, connected, orchestrated, governed and commercially distributed.

Its long-term ambition is to become an interoperable intelligence infrastructure connecting mobility technologies, developers, AI agents and enterprise ecosystems.

---

**AXIS AI SKILLS X**

*One Infrastructure. Seven Mobility Domains. An Interoperable AI Skills Ecosystem.*

### Cyber Resilience & Critical Infrastructure Protection

Six additional defensive, read-only Skills extend the cross-domain Safety & Security vertical: Cyber Asset Inventory Intelligence; Vulnerability Exposure Prioritisation; Secure Configuration Posture Review; Backup & Recovery Resilience Assurance; Identity & Access Governance Review; and Security Event Evidence Correlation. They analyse authorised, pre-collected evidence only. They do not scan target systems, exploit vulnerabilities, collect credentials, execute malware, change accounts, remediate systems or contain incidents. All outputs require qualified human review. These remain draft Skills without production approval or commercial permission.


## Smart Infrastructure & Digital Twin

AXIS now includes six draft cross-domain infrastructure Skills: asset identity registry; spatial/topology mapping; telemetry data quality; digital-twin state reconciliation; maintenance lifecycle intelligence; and utility dependency impact. A separate read-only reference core validates tenant-scoped asset snapshots, evidence-linked relationships, deterministic hashes and snapshot differences.

Architecture: [AXIS Smart Infrastructure & Digital Twin v1.0](docs/engineering/AXIS-SMART-INFRASTRUCTURE-DIGITAL-TWIN-ARCHITECTURE-v1.0.md). The current implementation validates synthetic or customer-supplied records only. It is not a live digital twin and has no BMS, SCADA, IoT, GIS or CMMS connector, no operational write path and no actuator capability.


## Live Infrastructure Integration Framework

A transport-neutral, read-only connector contract now defines tenant/source grants, asset and event allowlists, injected source-signature verification, canonical payload digests and idempotent persistence boundaries. Connector families are specified for BMS, CMMS/EAM, IoT gateways and GIS.

- [Connector framework](services/infrastructure-connectors/README.md)
- [Live integration contract and deployment plan](docs/engineering/AXIS-LIVE-INFRASTRUCTURE-INTEGRATION-CONNECTOR-CONTRACT-v1.0.md)

This is an offline reference gateway only. It contains no vendor-specific adapter, live network client, production key management, database implementation, write scope or actuator/control-plane interface. Test signatures are fixtures, not cryptographic proof.


## Infrastructure Resilience API & Dashboard

A read-only, tenant-scoped reference API and static dashboard are available under `services/infrastructure-resilience-api/` and `services/infrastructure-resilience-dashboard/`. The API requires an injected trusted principal resolver, tenant-bound graph store and `infrastructure:read` scope. The dashboard expects authenticated same-origin GET endpoints. Neither component is a production deployment or resilience certification.


## Infrastructure PostgreSQL Persistence

Tenant-scoped PostgreSQL migration and injected persistence adapters are available under `services/infrastructure-persistence/`. They cover immutable-by-application graph snapshot history and authorised source-event idempotency with forced RLS. Production tenant context, role grants, database credentials and live PostgreSQL integration remain deployment gates.
