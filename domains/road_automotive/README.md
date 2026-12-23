# Road & Automotive Intelligence Workspace

**Package ID:** `road_automotive`  
**Package version:** `0.1.0`  
**Lifecycle status:** Specified — proposed baseline; not implemented or validated  
**Owner:** AXIS domain product owner and designated automotive engineering reviewer

## Purpose

This package defines the first reference domain workspace on the shared AXIS Universal Mobility Platform. Its scope covers authorised road-vehicle identity, configuration, maintenance, inspection and lifecycle evidence, plus camera-asset operations, road-sign inventory and parking-facility management, with advisory reporting.

It reuses shared AXIS identity, tenant isolation, data-quality, Skills registry/runtime, evidence, policy, audit and workflow contracts. It is not a separate platform.

## Initial scope

- Vehicle and component identity reference linking.
- Authorised service, maintenance and inspection evidence structuring.
- Warranty and recall information triage.
- Advisory fleet maintenance reporting.
- Read-only interpretation of authorised vehicle, telemetry and charging records.
- Roadside camera estate and authorised traffic-observation operations management, subject to privacy and lawful-authority controls.
- Road-sign inventory, location, condition, visibility/obstruction reporting and maintenance workflow management.
- Parking facility, zone, bay, occupancy, availability and maintenance management using authorised data sources.

## Explicit exclusions

AXIS does not control vehicle actuation, braking, steering, propulsion, airbags, ADAS or other OEM safety functions. Camera, road-sign and parking functions are information and workflow systems; they do not autonomously issue penalties, enforce traffic law, change signal phases, certify statutory compliance or direct road users. It does not replace BMS/protection electronics, statutory inspection, qualified technicians or accountable roadworthiness decisions. No output is a safety certificate or return-to-service approval.

## Package map

- `domain.yaml` — machine-readable domain manifest.
- `capabilities/road-infrastructure-operations.yaml` — proposed camera, road-sign and parking capability boundaries and acceptance requirements.
- `ontology/README.md` — initial terms and identity relationships.
- `schemas/vehicle-asset.schema.json` — proposed vehicle asset contract.
- `skills/README.md` — candidate Skills, without invented IDs or implementation claims.
- `workflows/maintenance-evidence-triage.yaml` — human-reviewed workflow.
- `integrations/README.md` — authorised adapter contract; no live connector is claimed.
- `regulatory/applicability.yaml` — jurisdictional review status.
- `safety/hazard-register.yaml` and `safety/prohibited-actions.yaml` — initial hazard and authority boundaries.
- `rights/data-and-software-rights.yaml` — material rights register.
- `tests/acceptance/acceptance-criteria.yaml` — proposed domain acceptance criteria.

## Status and release gates

This package is at **specified** status. No live camera/video feed, traffic-sign registry, parking sensor, payment service, enforcement integration, operational dataset, executable domain Skill, safety review, legal review, test run or deployment is claimed.

Before a pilot: obtain written data/API permissions; select a jurisdiction and bounded use case; complete domain, security, privacy and safety reviews (including a DPIA where required); implement the package; execute the acceptance tests; and record the release decision with evidence.

## Rights rule

Do not include, download, adapt or integrate third-party data, code, technical publications, software or other content unless documented permission clearly allows the intended use, including commercial use where relevant. Public availability is not permission. If rights are unclear, exclude the material pending written permission.

## Related standards

- `standards/domain-package/AXIS-DOMAIN-PACKAGE-STANDARD-v1.0.md`
- `standards/domain-package/domain-manifest.schema.json`
- `standards/skill-implementation/AXIS-USS-001-v1.0.md`
- `docs/engineering/AXIS-MIB-007-v7.0-UNIVERSAL-PLATFORM-DOMAIN-WORKSPACES.md`
