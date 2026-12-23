# Road & Automotive Domain Ontology — Initial Vocabulary

**Version:** 0.1.0  
**Status:** Proposed terminology baseline; not an adopted industry standard or validated ontology.

## Core concepts

| Concept | Meaning | Identity / relationship notes |
|---|---|---|
| Vehicle | A road-going vehicle asset record | May have manufacturer, operator and jurisdiction-specific identifiers; do not assume identifiers are globally unique |
| Vehicle configuration | Described configuration at a stated time | Must include source, effective period and uncertainty where known |
| Component | A tracked part or assembly associated with a vehicle | Serial/part references may be missing, duplicated or changed |
| Installation event | Evidence that a component was installed, removed or replaced | Preserve author/source, observed time and review status |
| Operator asset | An asset record maintained by a fleet/operator | Must remain distinct from manufacturer identity |
| Service event | A reported or documented maintenance activity | Distinguish self-reported, workshop-entered and independently verified records |
| Inspection record | Evidence from an inspection activity | AXIS structures evidence; it does not certify the inspection |
| Warranty record | A record of stated warranty terms or claim events | Do not infer entitlement from incomplete terms |
| Recall notice | A source-attributed notice about a potentially affected product/vehicle | Applicability requires configuration/effectivity review |
| Telemetry observation | A time-stamped value from an authorised source | Preserve units, source, time, quality and transformation history |
| Charging session | A record of an energy transfer event | Keep charger, vehicle, connector and measurement source distinct |
| Battery pack | A battery asset/component associated with a vehicle | Use Battery & Energy vertical only when chemistry/configuration and permissions are known |
| Evidence item | A document, event, measurement or assertion supporting a record | Track source, provenance, rights, review state and integrity metadata |

## Relationship rules

- A vehicle may have many components, service events, inspection records and evidence items over time.
- A component may be installed in different vehicles over its lifecycle; installation history must be time-bounded.
- Manufacturer identity, registration reference and operator asset ID are separate identifier namespaces.
- A match between records must carry a method and confidence/uncertainty state; ambiguous records must not be merged automatically.
- A reported event is not automatically a verified event.
- Battery identity is related to, but not interchangeable with, vehicle identity.
- All timestamps must preserve timezone/offset where available; unknown timezone must remain unknown.

## Open ontology work

Domain experts must review vocabulary, asset classes, component taxonomy, identifier profiles, event semantics and mappings to any externally governed vocabulary before adoption. No third-party standard text or dataset is bundled in this package.
