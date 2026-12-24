# AXIS Infrastructure Digital Twin Core

A deterministic, read-only validation and snapshot-comparison core for customer-authorised infrastructure asset evidence.

## Scope
- Tenant-scoped asset records and site references.
- Evidence-linked asset relationships and bounded attributes.
- Deterministic, canonical snapshot hashes.
- Snapshot-to-snapshot change summaries for additions, removals and changed attributes/relationships.
- Explicit human review and no-actuation outputs.

## Non-goals
This is not a live digital twin deployment, SCADA/BMS/IoT connector, historian, GIS engine, CMMS, control plane or safety system. It does not ingest telemetry, write to operational systems, issue alarms, switch utilities, control machinery, create work orders or make statutory/safety determinations.

## Run tests
`python -m unittest discover -s services/infrastructure-digital-twin/tests -v`

## Production gates
Require authenticated OIDC tenant context, signed source identity, source-specific connector permissions, encryption and retention controls, append-only evidence, time synchronisation, schema/version governance, replay protection, independent cyber review, site-owner acceptance and domain-specific validation. Do not treat a digest as proof that a source is authentic.
