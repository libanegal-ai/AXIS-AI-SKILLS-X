# AXIS Universal Domain Package Standard (UDPS)
## AXIS-UDPS-001 v1.0

**Owner:** Axis Ledger Lab Ltd.  
**Project:** AXIS AI SKILLS X  
**Status:** Proposed engineering standard — subject to review and domain validation  
**Applies to:** Road & Automotive, Aviation, Maritime, Railway, Heavy Equipment, Public Transport and Micromobility  
**Related architecture:** `docs/engineering/AXIS-MIB-007-v7.0-UNIVERSAL-PLATFORM-DOMAIN-WORKSPACES.md`  
**Manifest schema:** `standards/domain-package/domain-manifest.schema.json`

---

## 1. Purpose

This standard defines a repeatable, reviewable package contract for each AXIS mobility domain. A domain package describes its scope, terminology, asset classes, data contracts, Skills, workflows, integrations, regulatory applicability, safety boundaries, data rights and acceptance evidence.

A domain package plugs into the shared AXIS Universal Mobility Platform. It is not a separate platform and does not automatically require separate infrastructure or deployment.

## 2. Seven canonical domain identifiers

| Domain ID | Display name | Workspace |
|---|---|---|
| `road_automotive` | Road & Automotive | Road & Automotive Intelligence Workspace |
| `aviation` | Aviation | Aviation Intelligence Workspace |
| `maritime` | Maritime | Maritime Intelligence Workspace |
| `railway` | Railway | Railway Intelligence Workspace |
| `heavy_equipment` | Heavy Equipment | Heavy Equipment Intelligence Workspace |
| `public_transport` | Public Transport | Public Transport Intelligence Workspace |
| `micromobility` | Micromobility | Micromobility Intelligence Workspace |

Battery & Energy is not a domain ID in this list. It is a cross-domain vertical with its own catalogue and applicability rules. A domain package may declare a relationship to Battery & Energy capabilities where applicable.

## 3. Required package structure

Each domain package should follow this logical structure:

```text
domains/<domain-id>/
  domain.yaml
  README.md
  ontology/
    README.md
  schemas/
    README.md
  skills/
    README.md
  workflows/
    README.md
  integrations/
    README.md
  regulatory/
    applicability.yaml
    README.md
  safety/
    hazard-register.yaml
    prohibited-actions.yaml
    README.md
  rights/
    data-and-software-rights.yaml
    README.md
  tests/
    fixtures/
    conformance/
    acceptance/
  reports/
    implementation-status.md
```

This is a logical package contract. Files may be added as the domain matures. Do not create empty placeholder files simply to make the tree appear complete. Create a file only when it contains useful, owned content. Existing packages must not be moved or duplicated without a reviewed migration.

## 4. Manifest requirements

Every domain package must contain a `domain.yaml` manifest conforming to the accompanying JSON Schema after conversion to JSON for validation. The manifest must identify:

- stable domain ID, name, version and package status;
- accountable owner and contact role (not necessarily personal contact details);
- purpose, supported scope and explicit exclusions;
- asset classes and identifier profiles;
- references to versioned ontology and data schemas;
- domain Skill IDs and their package references;
- workflow definitions and human approval gates;
- authorised integration contracts and source permissions;
- regulatory jurisdictions, applicability status and review evidence;
- safety boundaries, hazards, prohibited actions and escalation policy;
- data/software rights status and permission evidence;
- acceptance criteria, test references and validation state.

Unknown or unreviewed fields must be represented as unknown, pending or not assessed. Do not infer a legal obligation, source permission, certification or safety approval.

## 5. Status vocabulary

Use these package lifecycle states consistently:

- `proposed`: concept or planned scope; not implemented.
- `specified`: package contracts and requirements are documented.
- `implemented`: code/configuration exists in the repository.
- `tested`: named tests have been executed and results recorded.
- `reviewed`: relevant technical, security, rights and domain reviews are recorded.
- `validated`: defined acceptance criteria have been met against appropriate evidence.
- `deployed`: the identified release is running in a named environment.

A status must not be advanced solely because a directory, manifest, mock-up or documentation file exists. Record the evidence reference and reviewer/approver role for each material transition.

## 6. Domain data and interoperability rules

1. Use stable, versioned schemas and explicit domain identifiers.
2. Preserve original source values and units; normalise only through documented, deterministic mappings.
3. Retain source reference, observed time, ingestion time, timezone and transformation lineage where available.
4. Distinguish missing, unknown, stale, conflicting, estimated and verified data states.
5. Do not claim source authenticity or physical measurement validity from a hash or transport signature alone.
6. Use a shared AXIS envelope only for common metadata; domain-specific payloads remain typed and versioned.
7. Cross-domain translation requires explicit mapping, version, lossiness declaration and tests.
8. Never silently convert an unknown unit, asset identity or regulatory applicability into a guessed value.

## 7. Skills and workflow rules

- Every Skill must have a unique Skill ID, version, manifest, input/output schema, declared permissions and limitations.
- Domain Skills must declare the domain(s) they support and asset classes they expect.
- A Skill may consume a cross-domain Skill only through a versioned contract and authorised execution context.
- Execution must be tenant-, actor-, asset- and domain-scoped.
- AI-generated output cannot assert human approval, regulatory approval, certification or safety release.
- Consequential actions require a separate trusted human approval process.
- A Skill must fail closed when required context, permission, evidence or validation is missing.
- Do not execute arbitrary downloaded code or unreviewed Skill packages.

## 8. Integrations and data rights

Every external integration must document the system owner, approved interface, authentication model, scopes, data fields, rate limits, retention, error handling, monitoring and permission evidence.

Do not scrape, download, include, adapt or integrate third-party datasets, code, software, standards text or other content unless a licence or documented permission clearly allows the intended use, including commercial use where relevant. Public availability is not permission. If rights are unclear, exclude the material pending written permission. Preserve attribution and share-alike obligations.

A connector contract is not proof that a live connector exists. Record implementation and test evidence separately.

## 9. Regulatory and safety governance

Each domain must maintain jurisdiction-specific applicability records with source, title, version, relevant dates, scope, applicability rationale, accountable reviewer and review status. A reference register is not legal advice or a compliance certificate.

Each domain must maintain a hazard register and explicit prohibited-action list. The domain safety owner must define escalation and human accountability. No AXIS domain may override a regulated or safety-critical control system by default.

Additional boundaries:
- Aviation: no replacement of certified avionics, air traffic systems, approved maintenance or airworthiness decisions.
- Maritime: no replacement of navigation, vessel safety, statutory survey or accountable operational decisions.
- Railway: no control of signalling, train protection or safety-critical railway control without separate authorisation and independent assurance.
- Road & Automotive: no replacement of OEM safety controls, BMS, vehicle protection systems or statutory inspection.
- Heavy Equipment: no replacement of machine guarding, operator controls or manufacturer safety systems.
- Public Transport: no automated override of vehicle safety, dispatch accountability or statutory operator obligations.
- Micromobility: no bypass of device protections, battery safeguards or applicable vehicle/operator requirements.

## 10. Required conformance tests

Before a package can be marked `tested`, execute and record applicable tests for:

- manifest schema validity and unique domain ID;
- package path and referenced-file integrity;
- supported asset classes and explicit exclusions;
- schema compatibility and version handling;
- unknown/missing/conflicting data handling;
- permission and tenant isolation;
- Skill permission declarations and output-state restrictions;
- human approval separation;
- prohibited actions and safety escalation;
- rights/permission status for every bundled external material;
- regulatory record review state and date handling;
- audit and evidence lineage;
- integration failure, timeout and retry behaviour.

Domain acceptance tests must be designed with appropriately qualified domain reviewers. Unit tests alone do not establish domain validation.

## 11. Cross-domain and Battery & Energy applicability

Cross-domain reuse must be explicit. A Skill or workflow may be shared only when its input semantics, safety assumptions, permissions and acceptance evidence are suitable for the receiving domain.

Battery & Energy Skills are invoked only when the asset and use case are applicable and supported. Chemistry, configuration, application, source provenance, measurement uncertainty and caller/authority-supplied criteria must be explicit. No universal battery safety thresholds are permitted. The Battery & Energy vertical does not grant permission to interact with aircraft, vessels, trains or other regulated systems.

## 12. Release gates

A domain workspace release requires:

1. Owner and scope approval.
2. Manifest, schemas and package references validated.
3. Data and software rights reviewed.
4. Domain safety boundaries and prohibited actions reviewed.
5. Applicable regulatory records reviewed by qualified personnel.
6. Security, tenant isolation and permission tests passed.
7. Domain acceptance scenarios executed with recorded results.
8. Operational monitoring, incident and rollback arrangements documented.
9. Known limitations and unsupported use cases visible to users.
10. Release decision recorded with version, commit and evidence references.

## 13. Reference implementation principle

The first package should be narrow and evidence-led. Reuse shared AXIS infrastructure; do not duplicate identity, evidence, registry, runtime or audit services inside each domain. Keep domain-specific logic and review responsibilities inside the domain package.

**End of standard.**
