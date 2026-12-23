# AXIS Global Mobility Real-Time Intelligence, Edge AI, IoT & Connected Device Integration Architecture

**Document ID:** AXIS-RTI-001  
**Version:** 1.0  
**Status:** Proposed Engineering Architecture — Subject to Technical, Security, Privacy, Safety and Operational Review  
**Repository:** AXIS-AI-SKILLS-X  
**Platform:** AXIS Universal Global Mobility Intelligence Infrastructure  
**Domains:** Road/electric mobility, aviation, maritime, railway, heavy equipment, public transport and micromobility

## 1. Executive summary

This document defines a proposed architecture for ingesting, processing, governing and using real-time and near-real-time mobility data from connected devices, sensors, Battery Management Systems (BMS), telematics units, vehicle and equipment gateways, IoT platforms and edge computing environments.

AXIS is designed as an intelligence, evidence and workflow layer that integrates with existing systems. It does not replace BMS protection functions, vehicle or equipment controllers, manufacturer safety systems, certified avionics, railway signalling, vessel control, industrial safety systems or accredited testing facilities. The architecture does not authorise AXIS to issue safety-critical actuation commands.

The design supports edge-to-cloud processing, store-and-forward connectivity, device identity, telemetry normalisation, time synchronisation, data quality, policy enforcement, anomaly detection, event streaming, model inference and lifecycle evidence. The deployment pattern must be selected per domain, device class, connectivity profile, data sensitivity and operational risk.

All device integrations require documented interface authority, data rights, security review and domain-specific validation. Publicly accessible protocols, device documentation or datasets are not automatically licensed for commercial use.

## 2. Objectives

- Define a secure edge-to-cloud architecture for mobility telemetry.
- Integrate authorised sensors, BMS, telematics and IoT sources.
- Support real-time and delayed data ingestion under variable connectivity.
- Establish device identity, enrolment, authentication and revocation.
- Normalise units, timestamps, identifiers and domain-specific semantics.
- Provide data quality, provenance, lineage and evidence controls.
- Support edge analytics and approved inference workloads.
- Route events and telemetry to AXIS platform services.
- Monitor device health, connectivity, firmware and integration status.
- Protect customer, passenger, operator and asset data.
- Prevent unapproved control or actuation through AXIS interfaces.
- Provide testable acceptance criteria and phased implementation guidance.

## 3. Scope and non-goals

### In scope
- Device and gateway registry.
- Secure device onboarding and identity.
- Sensor, BMS and telematics data connectors.
- Edge gateway and local processing patterns.
- Telemetry ingestion and event streaming.
- Protocol adapters and canonical data contracts.
- Time synchronisation and measurement metadata.
- Offline buffering and replay.
- Edge AI deployment governance.
- Remote configuration within authorised non-safety scope.
- Device health, firmware and integration observability.
- Security, privacy, data rights and retention.
- Seven-domain integration overlays.

### Out of scope
- Replacing device firmware, BMS, protection electronics or OEM controls.
- Direct safety-critical actuation, vehicle control or machine control.
- Bypassing interlocks, alarms, access controls or manufacturer restrictions.
- Claiming compatibility with a device or protocol without testing and permission.
- Treating telemetry as ground truth without provenance and quality checks.
- Treating an edge prediction as a certified inspection or safety determination.
- Assuming persistent connectivity, precise clocks or complete sensor coverage.
- Claiming that any connector, device fleet or edge deployment is already operational.

## 4. Architecture principles

1. **Read-only by default:** integrations begin with authorised telemetry and status ingestion.
2. **No safety-control substitution:** AXIS does not replace or bypass protective functions.
3. **Identity before trust:** every device and gateway has a managed identity and lifecycle.
4. **Least privilege:** device credentials and connector scopes are narrowly bounded.
5. **Explicit data rights:** device access and data processing require documented authority.
6. **Edge autonomy is bounded:** offline behaviour is pre-approved and cannot expand permissions.
7. **Store-and-forward:** intermittent connectivity must not silently lose or duplicate records.
8. **Time and units are explicit:** measurements include timestamps, units and quality metadata.
9. **Provenance is preserved:** transformations retain source and processing lineage.
10. **Fail safely:** uncertain, stale or invalid data is marked and excluded from unsafe decisions.
11. **Versioned contracts:** device and telemetry schemas are versioned and compatibility-tested.
12. **Human oversight:** consequential operational decisions remain with authorised people.
13. **Security across the lifecycle:** enrolment, operation, update, suspension and retirement are governed.
14. **Evidence-based claims:** integration status and device compatibility are scoped to tested versions.

## 5. Reference architecture

Proposed logical layers:

1. Physical sensors and authorised device interfaces.
2. Device firmware and manufacturer-controlled systems.
3. Edge gateway and protocol adapter.
4. Device identity and secure communications.
5. Local telemetry buffer and time-series cache.
6. Edge rules and approved inference runtime.
7. Secure uplink and message transport.
8. Cloud ingestion and schema validation.
9. Stream processing and event routing.
10. Data quality, provenance and lineage services.
11. Time-series and event storage.
12. AI runtime and approved model services.
13. Digital twin, diagnostics and lifecycle services.
14. Monitoring, audit and incident response.
15. User, enterprise and developer interfaces.

These are logical responsibilities. They may be implemented using shared AXIS services and do not prescribe a specific vendor, hardware platform or deployment topology.

## 6. Device and gateway taxonomy

Device classes may include:
- Battery Management Systems and battery monitoring interfaces.
- Vehicle and fleet telematics units.
- Environmental and condition sensors.
- Charging and energy measurement devices.
- Workshop and inspection equipment.
- Aircraft ground-support and authorised maintenance data interfaces.
- Vessel and maritime monitoring interfaces.
- Railway condition-monitoring sources.
- Heavy-equipment telemetry gateways.
- Public transport fleet and infrastructure sensors.
- Micromobility fleet devices.
- Edge compute gateways and industrial IoT platforms.

Every integration record must identify manufacturer, model, hardware revision, firmware version, interface version, owner, installation context, supported data, limitations and authorisation evidence. A device category does not imply universal compatibility.

## 7. Device identity and lifecycle registry

Each device or gateway should have:
- Stable device_id and device class.
- Manufacturer and model identifiers.
- Hardware and firmware revision.
- Owner/operator and tenant association.
- Provisioning method and identity credential reference.
- Certificate or key status where applicable.
- Approved connector and protocol profile.
- Data categories and permitted purposes.
- Installation and commissioning evidence.
- Last-seen and health state.
- Support and maintenance status.
- Security posture and vulnerability references.
- Decommissioning and credential revocation record.

Suggested lifecycle states:
- DISCOVERED
- ENROLMENT_PENDING
- AUTHORITY_REVIEW
- PROVISIONED
- ACTIVE
- DEGRADED
- QUARANTINED
- SUSPENDED
- RETIRING
- REVOKED
- DECOMMISSIONED

Lifecycle transitions require authorised actors, reason, timestamp and audit evidence. Device identity proves which credential connected; it does not prove sensor accuracy or physical condition.

## 8. Secure device onboarding

Onboarding workflow:
1. Identify device, owner and intended integration.
2. Confirm legal authority to access device and data.
3. Verify manufacturer/interface documentation and licence.
4. Record hardware, firmware and protocol versions.
5. Assign tenant and data-purpose scope.
6. Provision unique device or gateway credentials.
7. Bind credentials to approved device identity.
8. Validate secure transport and message format.
9. Run conformance and data-quality checks.
10. Approve limited deployment scope.
11. Monitor initial telemetry and anomalies.
12. Record commissioning evidence and accountable owner.

Avoid shared fleet-wide secrets. Credentials must be unique where feasible, protected in hardware-backed storage where supported, rotated and revocable. Factory defaults must be changed or disabled before production connection.

## 9. Protocol and connectivity strategy

Potential integration patterns include:
- MQTT over TLS for authorised telemetry messaging.
- HTTPS APIs for device and gateway services.
- AMQP or managed event transport where appropriate.
- OPC UA for authorised industrial data integration.
- CAN-derived data through approved and documented gateways.
- BLE or local wireless interfaces where explicitly authorised.
- Manufacturer-specific telematics APIs.
- File-based or batch exchange for constrained legacy systems.

Protocol selection depends on device capability, threat model, domain constraints and contractual permission. Mention of a protocol does not establish that a specific device supports it or that its data dictionary may be redistributed.

For every adapter, record:
- Protocol and version.
- Transport security.
- Authentication and authorisation.
- Topic/path and message conventions.
- Payload schema and maximum size.
- QoS, ordering and delivery semantics.
- Retry, timeout and reconnect behaviour.
- Rate and resource limits.
- Supported firmware versions.
- Test evidence and known limitations.

## 10. Canonical telemetry data contract

A normalised telemetry envelope should include, as applicable:
- event_id and schema_version.
- device_id and gateway_id.
- tenant and asset reference.
- source system and connector identity.
- event_type and measurement identifier.
- observed_at and received_at timestamps.
- value and explicit unit.
- measurement quality/status.
- sensor and calibration metadata where available.
- sequence number or source offset.
- location with precision and provenance where permitted.
- firmware and protocol version.
- transformation lineage.
- privacy classification and permitted purpose.

Do not force incompatible domain measurements into a misleading common unit or semantic. Canonical models should preserve source values and provide explicit mappings, conversion rules and uncertainty. Unknown units or invalid values must be quarantined or marked, not guessed.

## 11. Time synchronisation and ordering

Real-time systems may contain clock drift, delayed delivery, offline buffering and out-of-order messages.

Requirements:
- Distinguish observed_at from received_at.
- Record clock source and synchronisation status where available.
- Preserve source sequence numbers and offsets.
- Use UTC for platform timestamps.
- Record timezone or local-time context only when needed.
- Define acceptable clock-skew windows per source.
- Detect duplicate, late and out-of-order events.
- Avoid assuming arrival order equals physical event order.
- Preserve original timestamps during correction.
- Record any time-normalisation operation.

If timestamp quality is unknown, label it explicitly. Do not silently rewrite source times.

## 12. Edge gateway architecture

Edge gateways provide a controlled boundary between devices and cloud services.

Responsibilities may include:
- Protocol termination and translation.
- Device authentication and certificate validation.
- Local schema checks and unit validation.
- Buffering and store-and-forward.
- Rate limiting and message filtering.
- Local health monitoring.
- Approved rules and model inference.
- Secure uplink and event batching.
- Credential rotation and configuration management.
- Local audit and tamper-evident event queue where feasible.

Gateways must not become an uncontrolled bridge between networks. Use segmented interfaces, explicit egress allowlists, disabled unused services, secure boot and signed updates where hardware supports them.

## 13. Edge AI and local inference governance

Edge AI may support low-latency classification, anomaly detection, data-quality checks, compression or operational recommendations.

Each edge model deployment records:
- Model identity, exact version and digest.
- Hardware and runtime compatibility.
- Licence and commercial-use rights.
- Approved task and data classes.
- Resource requirements.
- Evaluation evidence and limitations.
- Update and rollback plan.
- Monitoring and expiry/review date.
- Human review requirements.

Model deployment must be signed or otherwise integrity-verified. A model must not self-update, acquire new permissions or download arbitrary executable content. Edge inference outputs remain estimates or recommendations unless separately verified.

## 14. Store-and-forward and offline operation

Connectivity interruptions must not cause silent data loss or uncontrolled replay.

Requirements:
- Durable local queue with bounded capacity.
- Encrypted storage where supported.
- Event identifiers and sequence tracking.
- Defined retention and deletion policy.
- Backpressure and priority rules.
- Duplicate detection and idempotent ingestion.
- Reconnect with bounded exponential backoff and jitter.
- Replay rate limits to avoid cloud overload.
- Queue saturation alerts.
- Explicit loss/gap markers when data cannot be retained.
- Safe behaviour when credentials expire or are revoked.

Offline operation must not expand the device's authority. Local processing may continue only within a pre-approved policy and resource budget.

## 15. Streaming ingestion and event processing

Cloud ingestion pipeline:
1. Authenticate device/gateway.
2. Enforce tenant and connector scope.
3. Validate transport and message size.
4. Validate schema and required metadata.
5. Apply deduplication and sequence checks.
6. Apply data classification and policy.
7. Enrich with approved registry references.
8. Route to stream processing and storage.
9. Emit governed domain events.
10. Record lineage, quality and processing outcome.

Use partition keys that preserve required asset/device ordering without creating unbounded hot partitions. Define retention, replay and dead-letter policies. Poison messages must be isolated and investigated rather than retried indefinitely.

## 16. Data quality and sensor trust

Quality checks may include:
- Missing and null values.
- Invalid type or range based on source specification.
- Unit mismatch.
- Stale or delayed measurements.
- Impossible timestamp sequences.
- Duplicate sequence or event IDs.
- Sensor flatline and sudden discontinuity.
- Cross-sensor consistency where justified.
- Calibration expiry or unknown status.
- Firmware/protocol mismatch.
- Implausible location or movement patterns.

Thresholds must be source-, device-, chemistry-, application- and domain-specific. Do not create universal battery, vehicle, aircraft, vessel, rail or machine safety thresholds. Quality flags must distinguish invalid, missing, stale, estimated, outlier and unverified data.

## 17. Security architecture

Threats include device spoofing, credential theft, insecure firmware, malicious gateway, physical tampering, replay, message injection, broker compromise, lateral movement, supply-chain compromise, data exfiltration and denial of service.

Controls:
- Unique device identities.
- Mutual authentication where supported.
- TLS and secure key management.
- Hardware-backed key protection where available.
- Secure boot and signed firmware where supported.
- Firmware inventory and vulnerability tracking.
- Network segmentation and egress allowlists.
- Message integrity and replay protection.
- Rate and resource limits.
- Secure configuration and secrets management.
- Tamper and abnormal-connection alerts.
- Credential revocation and quarantine.
- Independent penetration and device security testing.

If a device cannot support a required control, record the residual risk and isolate it behind a hardened gateway. Do not describe compensating controls as equivalent to native device security without evidence.

## 18. Firmware and configuration management

Firmware and gateway configuration changes are high-risk lifecycle events.

Requirements:
- Approved source and signed artefacts where supported.
- Version inventory and compatibility matrix.
- Change approval and maintenance window.
- Staged rollout and canary deployment.
- Integrity verification before installation.
- Power-loss and interrupted-update handling.
- Rollback or recovery strategy.
- Post-update health and conformance checks.
- Audit record of actor, artefact and outcome.
- Emergency patch process and customer notification.

AXIS must not push firmware changes to manufacturer-controlled safety systems unless a separate, authorised integration and assurance process explicitly permits it. The default integration is read-only.

## 19. Privacy and location-data governance

Connected mobility data can reveal movement, work patterns, passenger activity, operational schedules and sensitive asset information.

Controls:
- Purpose limitation and data minimisation.
- Explicit access authority and customer configuration.
- Location precision reduction where possible.
- Role- and tenant-scoped access.
- Encryption in transit and at rest.
- Retention and deletion schedules.
- Data subject rights workflows where applicable.
- Processor/subprocessor transparency.
- Cross-border transfer review.
- No secondary use or model training without documented permission.
- Access audit and incident response.

Do not collect continuous precise location by default where a coarser or event-based signal meets the purpose.

## 20. Data rights and connector licensing

Every connector and data source requires a rights record covering:
- Device/API owner and source.
- Access authorisation and credentials ownership.
- API terms and protocol documentation licence.
- Commercial-use permission.
- Redistribution and derived-data restrictions.
- Rate limits and contractual obligations.
- Data subject and customer permissions where applicable.
- Retention, deletion and termination conditions.
- Attribution requirements.
- Evidence of written permission where needed.

Publicly accessible endpoints, open documentation or downloadable datasets do not automatically permit commercial integration, redistribution or model training. If rights are unclear, do not connect or ingest the material until written permission is obtained.

## 21. Observability and device operations

Monitor:
- Device and gateway last-seen time.
- Connection success and failure.
- Message rate and queue depth.
- Data freshness and delay.
- Invalid schema and quality flags.
- Clock drift and sequence gaps.
- CPU, memory, storage and temperature of gateways.
- Firmware and connector versions.
- Certificate expiry and authentication failures.
- Edge model health and inference latency.
- Cloud ingestion lag and dead-letter volume.

Operational dashboards must distinguish device offline, data unavailable, connector failure and sensor fault. A missing signal is not evidence that an asset is safe or inactive.

## 22. Reliability and resilience

Design for:
- Intermittent networks and variable bandwidth.
- Regional service disruption.
- Gateway restart and power interruption.
- Broker and provider failure.
- Backpressure and burst traffic.
- Duplicate and delayed events.
- Storage exhaustion.
- Credential expiry and revocation.
- Partial deployment and mixed firmware versions.

Define recovery objectives and capacity only after workload measurements and service ownership are established. Do not promise real-time latency or continuous availability without tested service evidence.

## 23. Domain-specific integration overlays

### Road and electric mobility
Integrate only through authorised BMS, vehicle and telematics interfaces. Preserve manufacturer semantics, chemistry/application context and data quality. AXIS must not alter BMS limits, contactor behaviour, charging protection or vehicle control.

### Aviation
Use authorised ground, maintenance and monitoring data interfaces. Do not connect AXIS as an unauthorised flight-control or avionics command path. Respect approved maintenance data, airworthiness and operator processes.

### Maritime
Use authorised vessel, equipment and monitoring feeds. Do not interfere with navigation, propulsion, vessel control or statutory safety systems.

### Railway
Use approved condition-monitoring and operational data interfaces. Keep AXIS outside signalling, interlocking and train-control command paths.

### Heavy equipment
Use authorised OEM or fleet telemetry interfaces. Do not bypass machine guarding, emergency stops, interlocks or safety controllers.

### Public transport
Protect passenger and staff information and integrate with authorised fleet and infrastructure data feeds. Do not issue autonomous safety-critical dispatch or control commands.

### Micromobility
Protect rider and precise location data. Integrate through authorised fleet and device interfaces without bypassing battery, motor or vehicle protections.

## 24. Integration testing and conformance

Test plans should cover:
- Device identity and enrolment.
- Authentication, revocation and credential rotation.
- Protocol and schema compatibility.
- Unit and timestamp correctness.
- Data quality and stale-signal detection.
- Offline buffering and replay.
- Duplicate and out-of-order events.
- Queue saturation and backpressure.
- Network loss and recovery.
- Malformed and malicious payloads.
- Tenant isolation and access controls.
- Firmware compatibility and update recovery where authorised.
- Edge model integrity and rollback.
- Privacy and retention controls.
- Domain-specific safety boundary tests.

Use simulators, hardware-in-the-loop or test devices only where lawful, authorised and appropriate. Production devices must not be used for destructive testing without explicit approval and safe test arrangements.

## 25. API and event integration

Illustrative API resources:
- /v1/devices
- /v1/gateways
- /v1/device-enrolments
- /v1/telemetry/ingest
- /v1/telemetry/quality
- /v1/connectors
- /v1/edge-deployments
- /v1/device-health

Illustrative events:
- device.enrolled
- device.credential.rotated
- device.quarantined
- device.last_seen
- telemetry.received
- telemetry.rejected
- telemetry.quality.flagged
- gateway.offline
- gateway.queue.threshold_exceeded
- edge.model.deployed
- edge.model.rollback
- connector.version.changed

These names are conceptual and must be reconciled with the authoritative AXIS API and event contracts before implementation. All endpoints require authentication, tenant scoping, rate limits, idempotency where applicable and audit.

## 26. Deployment topology

Possible deployment patterns:
- Device-to-cloud direct connection for capable, authorised devices.
- Site gateway for local aggregation and protocol isolation.
- Vehicle/fleet gateway for telematics collection.
- Regional edge cluster for latency, bandwidth or residency needs.
- Cloud central services for cross-tenant governance and analytics.

Choose topology based on threat model, connectivity, data sovereignty, workload, physical environment and operational support. Avoid unnecessary local persistence of sensitive data. Edge nodes require secure provisioning, physical access controls, inventory, monitoring and end-of-life sanitisation.

## 27. Capacity and performance engineering

Capacity planning must measure:
- Number of devices and active connections.
- Message frequency and burst profile.
- Payload size and compression ratio.
- Offline buffer duration.
- Expected replay volume.
- Retention and query patterns.
- Edge compute and storage limits.
- Regional network quality.
- Model inference workload.
- Peak and failure-mode traffic.

Use load, soak, failover and recovery tests with representative, rights-cleared synthetic or authorised data. Do not state numeric throughput or latency targets until requirements and measured baselines are approved.

## 28. Governance and accountability

Suggested roles:
- Device integration owner.
- Device identity and provisioning administrator.
- Connector/API owner.
- Edge platform operator.
- Data owner and privacy lead.
- Security and vulnerability manager.
- Domain technical authority.
- AI model owner for edge inference.
- Site/fleet operator.
- Incident commander.
- Independent reviewer where risk requires.

Changes to device scope, data purpose, firmware, protocol, model or network access require change control. High-risk integrations need separation of duties and named approval.

## 29. Implementation roadmap

### Phase 0 — Inventory and authority
Inventory target device classes, owners, interfaces, protocols, data rights, domain restrictions and operational stakeholders. Select a narrow pilot with written integration permission.

### Phase 1 — Device registry and secure gateway
Implement device/gateway identity, enrolment, credential lifecycle, secure transport, connector inventory and basic health monitoring. Start with read-only telemetry.

### Phase 2 — Telemetry contracts and ingestion
Define canonical envelopes, schema registry, time/unit metadata, validation, deduplication, store-and-forward and event routing. Validate with simulators or authorised test devices.

### Phase 3 — Edge processing
Add local rules, approved inference, signed deployment artefacts, offline policies and rollback. Keep outputs advisory and non-actuating.

### Phase 4 — Multi-domain adapters
Expand only after domain-specific interface permissions, semantics, security review and conformance evidence are established.

### Phase 5 — Operational scale
Add capacity automation, resilience, fleet operations, advanced observability and independent assurance appropriate to risk.

No delivery date, device count, vendor commitment, performance guarantee or production launch is asserted.

## 30. Proposed acceptance criteria

These 40 criteria define a future acceptance baseline; they are not proof of implementation or successful testing.

1. Every connected device has a stable registry identity.
2. Every gateway has a named owner and lifecycle record.
3. Device onboarding records authority to access the interface and data.
4. Protocol and firmware compatibility are documented.
5. Device credentials are unique or risk-justified and securely managed.
6. Credential rotation and revocation are tested.
7. Unauthorised devices are rejected or quarantined.
8. Telemetry messages include schema version and source identity.
9. Measurement units are explicit and validated.
10. Observed and received timestamps are distinct.
11. Clock quality and sequence gaps are represented.
12. Duplicate messages are detected without double-processing.
13. Out-of-order and delayed data are handled explicitly.
14. Offline buffering has bounded capacity and retention.
15. Reconnect replay is rate-limited and idempotent.
16. Queue saturation and data loss are observable.
17. Edge gateways enforce network segmentation and egress policy.
18. Unused services and default credentials are disabled.
19. Edge software and models have integrity/provenance records.
20. Edge model permissions and tasks are explicitly bounded.
21. Edge updates have staged rollout and recovery controls.
22. Cloud ingestion validates identity, tenant and schema.
23. Invalid or unknown-unit data is quarantined or flagged.
24. Data transformations preserve provenance and source values.
25. Device health and connector health are distinguishable.
26. Telemetry access is purpose-bound and tenant-scoped.
27. Location data is minimised to the required precision.
28. Retention and deletion policies cover edge and cloud copies.
29. Connector and protocol licences permit intended use.
30. Public availability is not treated as commercial permission.
31. Security tests include replay, spoofing and malformed payloads.
32. Firmware and vulnerability status are tracked.
33. AXIS has no unauthorised safety-critical actuation path.
34. BMS and manufacturer protections remain authoritative.
35. Domain-specific interface and safety reviews are recorded.
36. Monitoring covers freshness, lag, errors and queue depth.
37. Incident response supports quarantine and credential revocation.
38. Load and recovery tests use representative authorised data.
39. Production deployment has named operational support and runbooks.
40. Launch requires technical, security, privacy, rights and domain sign-off.

## 31. Principal risks and mitigations

| Risk | Potential impact | Proposed mitigation |
|---|---|---|
| Device spoofing | False or malicious telemetry | Unique identity and mutual authentication |
| Credential compromise | Unauthorised access | Rotation, revocation and secure storage |
| Firmware vulnerability | Device compromise | Inventory, signed updates and isolation |
| Data rights uncertainty | Legal and contractual exposure | Written authority and licence review |
| Sensor drift or bad units | Incorrect intelligence | Quality flags and calibration metadata |
| Clock drift | Incorrect event ordering | Time-quality metadata and sequence tracking |
| Network interruption | Missing or delayed data | Bounded store-and-forward |
| Replay or duplicate messages | Incorrect records | Event IDs, sequence checks and idempotency |
| Gateway compromise | Lateral movement | Segmentation, hardening and monitoring |
| Edge model regression | Misleading outputs | Version pinning, evaluation and rollback |
| Privacy leakage | Exposure of location or personal data | Minimisation and tenant-scoped access |
| Unsafe actuation | Physical harm | Read-only default and explicit safety boundary |

## 32. Evidence and claims discipline

This document defines a proposed architecture. It does not prove that any device is connected, any protocol adapter is implemented, any sensor is calibrated, any model is validated at the edge, or any telemetry stream is real-time, complete or accurate.

Compatibility claims must identify device model, hardware and firmware revision, connector version, tested functions, test conditions and limitations. Performance claims require measured workload and test evidence. Security claims require scoped independent assessment. Safety claims require the appropriate domain authority and assurance process.

## 33. Review gates and conclusion

Before production integration, obtain:
- Written interface and data-access authority.
- Licence and commercial-use rights review.
- Device and gateway threat assessment.
- Privacy and data-retention review.
- Protocol and schema conformance results.
- Domain-specific safety boundary approval.
- Edge update, rollback and incident runbooks.
- Operational support and capacity evidence.
- Independent security review proportionate to risk.

The recommended first implementation is a small, authorised, read-only telemetry pilot using a documented device interface, unique device identity, a hardened gateway, versioned telemetry contract, bounded offline queue and end-to-end audit. Edge AI and multi-domain expansion should follow only after the data pipeline and governance controls are proven.

This document is not a device certification, safety case, security audit, regulatory approval or proof of production readiness.

---
**End of document — AXIS-RTI-001 v1.0 — Proposed Engineering Architecture**
