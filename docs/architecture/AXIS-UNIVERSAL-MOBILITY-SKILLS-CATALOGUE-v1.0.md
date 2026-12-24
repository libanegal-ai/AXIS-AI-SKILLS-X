# AXIS Universal Mobility AI Skills Catalogue v1.0

- Date: 24 December 2026
- Repository: `libanegal-ai/AXIS-AI-SKILLS-X`
- Status: Proposed domain catalogue and implementation baseline; individual Skills are not implemented or validated merely by appearing here.
- Scope: Six additional mobility domains, complementing the existing Road & Automotive and Battery & Energy catalogues.

## 1. Catalogue principles

1. Each Skill is a first-party, clean-room implementation with its own specification, source, fixtures, unit tests, integration tests, and CI evidence.
2. Use only datasets, standards text, APIs, SDKs, code, and documentation whose licence or written permission clearly permits the intended use, including commercial use. Public availability is not permission.
3. Integrate with authorised operator/OEM systems; do not replace certified control, signalling, navigation, dispatch, safety, or protection systems.
4. Never issue statutory clearance, airworthiness/seaworthiness/railworthiness certification, or safety certification. Outputs are decision support unless the competent authority and evidence workflow explicitly establish otherwise.
5. Safety-critical recommendations require qualified human review, traceable evidence, conservative uncertainty handling, and escalation. No autonomous control of aircraft, vessels, trains, heavy machinery, or public transport.
6. Every Skill must declare domain, purpose, permitted inputs, prohibited inputs/actions, output schema, evidence requirements, uncertainty, human approval gates, data retention, and audit events.
7. Tests use synthetic fixtures unless the data owner has approved the data and its intended use in writing.

## 2. Shared package contract

Recommended package layout:

```text
skills/<domain>/<skill-slug>/
  README.md
  SKILL.md
  src/
  schemas/
  tests/
    fixtures/
    test_skill.py
  pyproject.toml
  LICENSE
```

Required conformance checks:
- Input schema and validation, including malformed and missing fields.
- Domain-specific units, timestamps, identifiers, and provenance.
- Data-quality and uncertainty handling; no fabricated values.
- Evidence lineage and reproducible decision rationale.
- Human approval and escalation paths for safety-sensitive outputs.
- Access control, privacy, retention, and audit events where applicable.
- Negative tests for prohibited actions and unsupported claims.
- Unit, integration, regression, and security tests, with CI logs retained.

## 3. Aviation Skills — proposed catalogue (10)

| ID | Skill | Intended function | Safety boundary |
|---|---|---|---|
| AV-01 | Aircraft Identity & Configuration Intelligence | Link aircraft, component, fleet and configuration records. | No airworthiness determination. |
| AV-02 | Aircraft Maintenance Evidence Structuring | Organise authorised maintenance records and evidence. | Does not sign or approve maintenance releases. |
| AV-03 | Continuing Airworthiness Task Tracking | Track due tasks, intervals, deferrals and evidence status. | No approval of extensions or deferrals. |
| AV-04 | Aircraft Component Traceability | Link component identity, serials, installation and removal history. | No authenticity claim without authoritative evidence. |
| AV-05 | Aviation Defect & Occurrence Triage | Classify reports and route them for qualified review. | No flight-safety clearance or operational dispatch decision. |
| AV-06 | Aircraft Reliability Trend Analysis | Summarise fleet reliability patterns and anomalies. | Analytical output only; no maintenance instruction. |
| AV-07 | Aviation Parts Compatibility Assessment | Compare approved configuration and parts data. | Must defer to approved technical publications and authorised personnel. |
| AV-08 | Aviation Ground Operations Coordination | Coordinate non-control ground-service tasks and evidence. | No air traffic control or aircraft movement control. |
| AV-09 | Aviation Compliance Evidence Workspace | Organise obligations, evidence, gaps and review status. | No regulator endorsement or compliance certification. |
| AV-10 | Aviation Fleet Lifecycle & Cost Intelligence | Analyse utilisation, lifecycle and cost records. | Estimates must be labelled and source-linked. |

## 4. Maritime Skills — proposed catalogue (10)

| ID | Skill | Intended function | Safety boundary |
|---|---|---|---|
| MA-01 | Vessel Identity & Configuration Intelligence | Link vessel, machinery, equipment and configuration records. | No seaworthiness determination. |
| MA-02 | Vessel Maintenance Evidence Management | Structure authorised maintenance and repair evidence. | No statutory survey or release approval. |
| MA-03 | Maritime Machinery Condition Intelligence | Analyse permitted machinery telemetry and maintenance history. | No replacement for onboard alarms or protection systems. |
| MA-04 | Maritime Defect & Incident Triage | Classify defects/incidents and route evidence for review. | No navigational or emergency command. |
| MA-05 | Vessel Component Traceability | Link component identifiers, certificates and service events. | Certificate validity requires authoritative verification. |
| MA-06 | Port Call & Turnaround Coordination | Coordinate port-call milestones, service tasks and status. | No vessel traffic service or port-authority control. |
| MA-07 | Maritime Fuel & Energy Performance Analysis | Analyse fuel, energy and efficiency records. | Estimates must expose assumptions and data quality. |
| MA-08 | Maritime Environmental Evidence Management | Organise emissions, waste and environmental evidence. | No statutory environmental certification. |
| MA-09 | Maritime Compliance Obligation Tracker | Track applicable requirements, evidence and review tasks. | Applicability requires competent human/legal review. |
| MA-10 | Vessel Lifecycle & Residual Value Intelligence | Analyse maintenance, utilisation and lifecycle economics. | Valuations are estimates, not formal appraisals. |

## 5. Railway Skills — proposed catalogue (10)

| ID | Skill | Intended function | Safety boundary |
|---|---|---|---|
| RW-01 | Rolling Stock Identity & Configuration | Link trainsets, vehicles, subsystems and configurations. | No safety-critical configuration authority. |
| RW-02 | Rolling Stock Maintenance Evidence | Structure inspection, maintenance and repair records. | No maintenance release or statutory approval. |
| RW-03 | Railway Asset Condition Intelligence | Analyse authorised condition data for trackside and depot assets. | No signalling or interlocking control. |
| RW-04 | Railway Defect & Incident Triage | Classify defects and route evidence to responsible teams. | No movement authority or emergency command. |
| RW-05 | Railway Component Traceability | Track component identity, installation and service history. | No unsupported authenticity or safety claim. |
| RW-06 | Timetable & Service Disruption Intelligence | Summarise delays, dependencies and disruption scenarios. | Advisory only; dispatch authority remains with operator. |
| RW-07 | Railway Worksite & Possession Coordination | Track approved worksite windows, permits and dependencies. | Does not grant possessions or protect worksites. |
| RW-08 | Railway Energy & Regenerative Performance | Analyse traction energy and efficiency records. | No traction control. |
| RW-09 | Railway Compliance Evidence Workspace | Organise assurance evidence, actions and review status. | No safety-case acceptance or regulator approval. |
| RW-10 | Railway Fleet Lifecycle Intelligence | Analyse availability, utilisation, maintenance and lifecycle costs. | Forecasts are not operational instructions. |

## 6. Heavy Equipment Skills — proposed catalogue (10)

| ID | Skill | Intended function | Safety boundary |
|---|---|---|---|
| HE-01 | Heavy Equipment Identity & Configuration | Link machine, attachments, configuration and ownership records. | No operator authorisation. |
| HE-02 | Heavy Equipment Maintenance Intelligence | Structure service schedules, work orders and maintenance evidence. | No maintenance release. |
| HE-03 | Heavy Equipment Condition & Fault Triage | Analyse authorised diagnostic codes and condition data. | Never bypass OEM warnings or protective interlocks. |
| HE-04 | Equipment Component & Attachment Compatibility | Compare machine and attachment specifications. | Requires OEM/competent-person confirmation. |
| HE-05 | Equipment Utilisation & Productivity Analysis | Analyse duty cycles, idle time and utilisation. | No autonomous machine control. |
| HE-06 | Equipment Site & Work Order Coordination | Coordinate approved jobs, resources and task status. | No control of exclusion zones or site safety systems. |
| HE-07 | Equipment Fuel & Energy Intelligence | Analyse consumption, refuelling and energy performance. | Estimates disclose assumptions. |
| HE-08 | Equipment Incident & Damage Evidence | Structure incident, damage and repair evidence. | No liability determination. |
| HE-09 | Equipment Inspection & Defect Follow-up | Track inspection findings, actions and closure evidence. | Does not certify machine safety. |
| HE-10 | Equipment Lifecycle & Residual Value | Analyse ownership, maintenance and lifecycle economics. | Valuation is indicative only. |

## 7. Public Transport Skills — proposed catalogue (10)

| ID | Skill | Intended function | Safety boundary |
|---|---|---|---|
| PT-01 | Public Transport Fleet Identity & Configuration | Link buses, coaches, fleet assets and configuration records. | No vehicle control. |
| PT-02 | Public Transport Service Reliability Intelligence | Analyse punctuality, cancellations and service reliability. | Advisory; operator retains dispatch authority. |
| PT-03 | Passenger Demand & Capacity Forecasting | Forecast aggregate demand and capacity needs. | Privacy-preserving; no unnecessary personal profiling. |
| PT-04 | Route & Network Performance Analysis | Analyse route coverage, connectivity and performance. | Does not approve statutory route changes. |
| PT-05 | Depot & Fleet Maintenance Coordination | Coordinate maintenance status and fleet availability evidence. | No maintenance release. |
| PT-06 | Accessibility & Passenger Service Evidence | Track accessibility assets, reported issues and service actions. | No sensitive profiling; human review for complaints. |
| PT-07 | Fare & Ticketing Reconciliation Intelligence | Reconcile authorised aggregate fare and transaction records. | No payment authorisation or access to raw payment credentials. |
| PT-08 | Service Disruption & Passenger Information Drafting | Draft verified disruption updates from approved operator data. | Human approval before publication. |
| PT-09 | Public Transport Safety Incident Evidence | Structure incident records and action tracking. | No enforcement, blame or legal conclusions. |
| PT-10 | Public Transport Emissions & Energy Analysis | Analyse fleet energy and emissions evidence. | Estimates must identify methodology and boundaries. |

## 8. Micromobility Skills — proposed catalogue (10)

| ID | Skill | Intended function | Safety boundary |
|---|---|---|---|
| MM-01 | Micromobility Vehicle Identity & Asset Registry | Link e-bikes, e-scooters and fleet asset records. | No identity claim beyond source evidence. |
| MM-02 | Micromobility Battery & Charging Intelligence | Analyse battery identity, charging and condition evidence. | Chemistry-specific; never overrides BMS protections. |
| MM-03 | Micromobility Fleet Availability & Rebalancing | Forecast fleet availability and recommend rebalancing. | Recommendations only; operator approves movements. |
| MM-04 | Micromobility Parking & Geofence Compliance Evidence | Analyse authorised parking-zone and asset-location events. | No autonomous penalties or enforcement. |
| MM-05 | Micromobility Ride & Usage Analytics | Analyse aggregated trips, utilisation and demand. | Data minimisation and privacy protection required. |
| MM-06 | Micromobility Maintenance & Repair Triage | Classify service issues and coordinate repair workflows. | No safety release without qualified inspection. |
| MM-07 | Micromobility Incident & Damage Evidence | Structure incident and damage reports. | No liability determination or identity inference. |
| MM-08 | Micromobility Theft & Recovery Case Coordination | Link authorised asset reports and recovery case status. | No surveillance or coercive action; lawful access only. |
| MM-09 | Micromobility Charging Infrastructure Intelligence | Track charger availability, faults and service evidence. | No electrical protection control. |
| MM-10 | Micromobility Lifecycle & Circularity | Analyse refurbishment, reuse and end-of-life pathways. | No hazardous handling instructions beyond approved procedures. |

## 9. Delivery sequence

1. **Foundation & contracts:** confirm shared schemas, package template, test harness, provenance and policy gates.
2. **Aviation and Maritime:** build identity, maintenance evidence, defect triage and compliance evidence first.
3. **Railway:** prioritise rolling-stock identity, maintenance evidence, asset condition and disruption intelligence.
4. **Heavy Equipment:** prioritise identity, maintenance, condition triage and compatibility.
5. **Public Transport:** prioritise fleet, reliability, demand, disruption and passenger-service evidence.
6. **Micromobility:** prioritise asset registry, battery/charging, parking evidence, maintenance and fleet analytics.
7. **Integration:** register each approved Skill in AXIS Skills Registry/Runtime; test policy enforcement, evidence lineage, orchestration, permissions and audit.
8. **Release gates:** no Skill is marked complete until source, schemas, tests, CI logs, security review and integration evidence are available.

## 10. Status and counting

- Proposed new domain Skills in this document: **60** (10 per domain).
- This is a catalogue target, not a count of implemented, tested, certified or production-ready Skills.
- Existing Road & Automotive and Battery & Energy packages retain their separate inventory and rights status.
- Do not add catalogue targets to implemented totals until repository files and CI evidence are verified.
