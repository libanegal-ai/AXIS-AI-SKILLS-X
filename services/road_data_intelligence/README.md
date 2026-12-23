# AXIS Road Vehicle Data Intelligence Pipeline

Version 0.1.0 — proposed reference implementation; not approved for production.

A deterministic, read-only intake boundary for caller-supplied road-vehicle observations. It validates source and permission metadata, preserves raw values and timestamps, performs only declared unit conversions, computes a content digest, and reports structural/data-quality findings.

Accepted caller-declared source classes: OEM export, BMS export, workshop record, fleet export and user-supplied record. No live connector, proprietary file parser, CAN parser or vendor protocol is included.

Every submission must include a granted permission record, reference, permitted purpose and explicit permitted fields. This is a metadata gate only; it does not independently prove consent, licence, authority or legal rights. The host must verify underlying permission before calling this service.

The engine is read-only. It does not authenticate sources, prove measurement truth, verify calibration, assess roadworthiness, battery safety, condition, SOC/SOH or compliance, and does not control vehicles. Unsupported units are preserved and flagged, never guessed. No persistence, network access, external services or third-party materials are included.

Host integration requires an authenticated AXIS principal and road.data.ingest permission. Production integration still needs approved tenant-scoped persistence, same-transaction audit, retention controls, encryption, rate limits, privacy review and independent security testing.

Original AXIS-authored reference implementation; commercial release and rights remain subject to Axis Ledger Lab Ltd approval.

Run tests with: python -m unittest discover -s tests -v

Unit tests do not prove live identity integration, database isolation, legal permission, security or production readiness.
