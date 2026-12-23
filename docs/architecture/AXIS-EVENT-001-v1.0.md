# AXIS Event-Driven Architecture & Messaging Security Specification

**Document ID:** AXIS-EVENT-001  
**Version:** 1.0  
**Status:** Proposed Engineering Baseline — Subject to Architecture Review, Implementation and Validation  
**Scope:** AXIS Universal Global Mobility Intelligence Infrastructure and AXIS Skills ecosystem  
**Owner:** Axis Ledger Lab Ltd  
**Last updated:** 23 December 2026

---

## 1. Purpose

This specification defines a technology-neutral event-driven architecture and messaging-security baseline for AXIS. It establishes how independently deployable services, domain capabilities, integrations and approved Skills may publish, consume and process events without creating uncontrolled coupling or weakening tenant, identity, safety, privacy or audit boundaries.

The design may use Apache Kafka or an equivalent broker after evaluation. Naming a technology here is not evidence that it has been selected, deployed, configured or independently assessed.

## 2. Status and evidence discipline

This document is a proposed design specification. Unless supported by implementation evidence, all controls, workflows, integrations, service-level objectives and acceptance criteria described here are targets, not claims that they are operational.

The following evidence states must be distinguished:

- **PROPOSED:** documented design, not yet implemented.
- **IMPLEMENTED:** code or configuration exists and has been reviewed.
- **TESTED:** a named test ran against a stated version and environment, with retained results.
- **VERIFIED:** evidence has been independently or formally reviewed against defined criteria.
- **APPROVED:** the designated accountable authority has accepted the relevant risk or release decision.

A document, schema or passing unit test alone does not establish production readiness.

## 3. Architectural principles

1. **Domain ownership:** each event has one authoritative producer domain responsible for its meaning and lifecycle.
2. **Loose coupling:** consumers depend on published contracts, not producer database structures or internal implementation.
3. **Explicit trust:** broker access, topic access and event content are authenticated, authorised and auditable.
4. **Tenant isolation:** tenant context is mandatory where an event is tenant-scoped; cross-tenant access is denied by default.
5. **At-least-once tolerance:** consumers are designed for duplicate delivery and safe idempotent processing. Exactly-once claims require a narrowly defined, tested boundary.
6. **Evidence and provenance:** material events retain source, actor/service identity, correlation and relevant evidence references.
7. **Data minimisation:** event payloads contain only information needed by authorised consumers.
8. **Schema evolution:** contracts are versioned and compatibility-checked before deployment.
9. **Resilience:** transient failures are retried within bounded policies; poison messages are isolated for controlled investigation.
10. **Human and safety boundaries:** events can inform workflows and escalate risks, but cannot silently override manufacturer controls, protection electronics, certified testing processes or qualified human decisions.

## 4. Logical architecture

The proposed logical flow is:

`Domain Service / Approved Skill Adapter → Outbox → Event Publisher → Broker → Policy & Schema Validation → Consumer Inbox → Domain Handler → Audit / Observability`

Supporting capabilities include:

- Event schema registry and contract catalogue.
- Broker administration and topic policy.
- Service identity and workload authentication.
- Secrets and key management.
- Dead-letter queue (DLQ) operations.
- Event replay and controlled backfill.
- Audit evidence store and operational telemetry.

Services should publish through a controlled producer library or gateway where practical. Direct broker access is restricted to approved workloads and explicitly authorised operational roles.

## 5. Domain boundaries and event ownership

The seven mobility domains are:

- Road and electric mobility.
- Aviation.
- Maritime.
- Railway.
- Heavy equipment.
- Public transport.
- Micromobility.

Each domain maintains its own event catalogue, data classification, producer ownership, consumer permissions and domain-specific safety constraints. Shared platform events may be used for identity, tenant, billing, Skill lifecycle, policy, audit and platform operations.

Examples of candidate event families include:

| Domain / capability | Candidate events (illustrative) |
|---|---|
| Identity and tenancy | `identity.account.updated.v1`, `tenant.membership.changed.v1` |
| Skill registry | `skill.version.published.v1`, `skill.execution.requested.v1`, `skill.execution.completed.v1` |
| Road / EV | `battery.telemetry.received.v1`, `vehicle.health.assessment.created.v1` |
| Aviation | `aircraft.component.condition.reported.v1` |
| Maritime | `vessel.system.status.reported.v1` |
| Railway | `rail.asset.condition.reported.v1` |
| Heavy equipment | `equipment.maintenance.due.v1` |
| Public transport | `fleet.service.disruption.reported.v1` |
| Micromobility | `micromobility.asset.status.changed.v1` |
| Trust and evidence | `evidence.record.created.v1`, `risk.review.required.v1` |

These names are examples for catalogue design, not a declaration that the event types or domain integrations currently exist. Domain owners must approve precise semantics before use.

## 6. Event envelope

All governed events should use a common envelope. A proposed JSON representation is:

```json
{
  "specversion": "1.0",
  "id": "globally-unique-event-id",
  "type": "vehicle.health.assessment.created.v1",
  "source": "urn:axis:mobility:road:health-service",
  "subject": "opaque-resource-reference",
  "time": "2026-12-23T12:00:00Z",
  "datacontenttype": "application/json",
  "dataschema": "https://schemas.example.invalid/axis/vehicle-health/1.0.0",
  "tenant": {
    "tenant_id": "opaque-tenant-id",
    "scope": "tenant"
  },
  "actor": {
    "kind": "service",
    "id": "workload-identity"
  },
  "correlation_id": "request-or-workflow-id",
  "causation_id": "parent-event-id",
  "traceparent": "W3C-trace-context",
  "sequence": 42,
  "classification": "CONFIDENTIAL",
  "provenance": {
    "producer_version": "service-version",
    "source_system": "approved-source-identifier",
    "evidence_refs": []
  },
  "data": {}
}
```

The example uses placeholder values and a reserved invalid schema host. Production schema URLs and identifiers must be assigned through governed registries.

Required fields: `specversion`, `id`, `type`, `source`, `time`, `actor`, `correlation_id`, `classification`, and `data`. Tenant-scoped events must include a validated tenant context. Additional fields are required where domain risk, provenance or traceability demands them.

Rules:

- Event IDs must be globally unique within the platform's defined uniqueness strategy.
- Event time is UTC RFC 3339; ingestion and processing times are recorded separately.
- `correlation_id` links a business transaction or workflow; `causation_id` identifies the immediate triggering event where applicable.
- Resource references should be opaque identifiers, not embedded credentials or unnecessary personal data.
- `data` must conform to the registered schema for the exact event type and version.
- Do not place access tokens, passwords, private keys, payment secrets or unrestricted personal data in event headers or payloads.
- A consumer must not trust tenant, actor, classification or provenance values solely because they appear in the message. They must be validated against authenticated producer identity and policy.

## 7. Event naming, schema registry and versioning

Use the convention `<domain>.<aggregate>.<event>.v<major>`. Event names are stable semantic identifiers; schema versions are separately recorded in the schema registry.

The registry should store:

- Event type, owner, purpose and lifecycle status.
- JSON Schema or another approved schema definition.
- Data classification and tenant scope.
- Producer and authorised consumer catalogue.
- Compatibility policy and deprecation date.
- Licence and provenance for imported schema components.
- Change history, approval and test evidence.

Compatibility policy:

- Additive optional fields may be backward-compatible only where consumers tolerate unknown fields.
- Do not change the meaning or type of an existing field in place.
- Breaking semantic changes require a new major event version and a migration plan.
- Consumers must reject invalid or unsupported major versions safely.
- Contract tests must run for producer and consumer changes before release.
- Schema compatibility mode must be selected per event family; a global permissive mode is not acceptable.

## 8. Broker and topic design

The broker is a transport and persistence component, not the authoritative business database. Broker choice must consider security, operational capability, throughput, latency, retention, recovery, regional constraints, total cost and team competence.

Topic controls should define:

- Owning domain and accountable service.
- Approved producers and consumers.
- Tenant-scoping and partition strategy.
- Data classification and encryption requirements.
- Retention, compaction and deletion policy.
- Maximum message size and rate limits.
- Schema and compatibility policy.
- Replay eligibility and approval process.
- DLQ destination and operational owner.

Use separate topics or equivalent isolation boundaries where data classification, domain sensitivity or access policy makes shared topics unsafe. Do not rely on consumer-side filtering as the sole tenant isolation control.

## 9. Authentication and authorisation

- Use workload identities with short-lived credentials where supported.
- Authenticate producers and consumers using mutually authenticated TLS or an equivalently strong broker-supported mechanism.
- Authorise least-privilege publish, consume, describe, administer and replay permissions separately.
- Scope permissions to specific topics, consumer groups and environments.
- Separate production and non-production credentials and broker namespaces.
- Restrict administrative actions to named roles with MFA and auditable approval.
- Rotate credentials and certificates under a documented lifecycle.
- Deny anonymous access and wildcard permissions in production unless a formally approved, bounded exception exists.
- Verify that the authenticated workload is entitled to assert the event's declared source and tenant scope.

A valid broker credential does not grant permission to read every topic or act for every tenant.

## 10. Tenant isolation and cross-domain access

Tenant context must be established by a trusted service boundary, not accepted from untrusted client input. The producer identity, tenant membership and requested operation must be authorised before publication.

Controls:

1. Bind the authenticated producer identity to permitted tenant scopes.
2. Validate tenant ownership of referenced resources.
3. Apply topic ACLs and consumer-group permissions.
4. Use tenant-aware partitioning only where it does not expose sensitive identifiers or create unacceptable hot partitions.
5. Enforce tenant authorisation again in the consumer before business processing.
6. Prevent a consumer from using a message to retrieve another tenant's data.
7. Log denied cross-tenant attempts without leaking payload content.
8. Test negative cases across all seven mobility domains and shared services.

Cross-tenant platform events must use a separately governed platform scope and explicit purpose. They must not be created by omitting tenant identity from an otherwise tenant-scoped event.

## 11. Integrity, confidentiality and provenance

Protect data in transit with current approved TLS configurations and data at rest with broker-supported encryption and managed key controls. Key custody, rotation, access and recovery must be documented.

Where end-to-end integrity or non-repudiation is required, use a reviewed message-signing design with canonical serialisation, key identifiers, rotation and verification rules. Do not invent a signature scheme or treat a transport checksum as proof of producer identity. Signing keys must be held in an approved secrets manager or hardware-backed key service where justified.

Record provenance sufficient to establish:

- Which authenticated service or approved integration produced the event.
- Which software or Skill version was involved.
- The source system and ingestion method.
- Relevant evidence references and transformations.
- Whether values are observed, imported, estimated, predicted, recommended or human-approved.

Preserve original evidence where required by the applicable retention policy. Derived events must retain lineage to their source evidence without duplicating unnecessary sensitive payloads.

## 12. Delivery, ordering and idempotency

The default delivery model should assume at-least-once delivery. Duplicate messages are normal failure conditions and must not cause duplicate financial, identity, safety or lifecycle actions.

Consumers should:

- Persist processed event IDs or idempotency keys in a durable inbox/ledger.
- Make the business state change and processed-message record atomic where feasible.
- Return or record the prior outcome when the same event is received again.
- Define a bounded deduplication retention period consistent with replay and business requirements.
- Handle out-of-order events using aggregate versions, sequence numbers or state reconciliation.
- Reject stale or invalid transitions where domain rules require ordering.
- Avoid claiming global exactly-once processing across independent services.

Ordering is only guaranteed within the broker's documented ordering boundary, typically a partition or equivalent key. Partition keys should preserve aggregate ordering where required while avoiding unbalanced load and unintended disclosure.

## 13. Retries, backoff and dead-letter handling

Transient failures may be retried using bounded exponential backoff with jitter and a maximum attempt or elapsed-time policy. Permanent validation or authorisation failures should not be retried indefinitely.

DLQ requirements:

- Preserve the original event ID, type, source, correlation and failure category.
- Restrict access to authorised operational and domain owners.
- Redact or encrypt sensitive content according to classification.
- Record retry count, first-failure time, last-failure time and consumer version.
- Alert on DLQ growth, age and repeated failure patterns.
- Require an explicit, audited decision before replay or discard.
- Correct the underlying cause before replaying.
- Prevent replay from bypassing current authorisation, schema validation or idempotency checks.

Never silently drop a business-critical event. Any deliberate discard must have a reason, approver and audit record.

## 14. Transactional outbox and inbox patterns

Where a service updates its database and publishes an event, use a transactional outbox or an equivalent reliable publication pattern:

1. Commit the business state change and outbox record in one database transaction.
2. A publisher reads eligible outbox records.
3. Publish with a stable event ID and retry safely.
4. Mark publication state only after broker acknowledgement.
5. Reconcile stale or repeatedly failing outbox records.

Consumers should use an inbox or equivalent durable deduplication record. The consumer's business update and inbox completion should be atomic where possible.

Outbox/inbox records must have retention, access, cleanup and monitoring policies. Do not use a distributed transaction across every service as the default consistency strategy.

## 15. Replay, retention and privacy

Replay is a privileged operational capability, not an ordinary consumer feature.

- Define retention by event purpose, classification, contractual obligations and applicable law.
- Minimise payload data and prefer references to protected evidence stores.
- Apply deletion and legal-hold requirements consistently across broker replicas, archives, DLQs and derived stores.
- Ensure replay cannot restore data that has been validly deleted or bypass a retention restriction.
- Require scoped approval for bulk replay, historical backfill and cross-region replication.
- Use a replay namespace or controlled replay mode where possible.
- Preserve original event time and record replay time and operator identity.
- Revalidate current schema, consumer permissions and idempotency during replay.

A broker retention setting alone is not a complete data-retention or deletion programme.

## 16. Sensitive payload and secrets policy

The following must never be published as event content: passwords, reset tokens, session tokens, API secrets, private keys, raw payment credentials or secret recovery material.

Sensitive or high-volume data should normally remain in a separately controlled data store. Events should carry a short-lived or access-controlled reference where necessary. Reference resolution must perform fresh authorisation and must not rely on possession of an opaque identifier alone.

Personal, vehicle, passenger, operator, location, telemetry and commercially sensitive data require classification, purpose limitation, minimisation and access logging. Fine-grained location and operational data may be highly sensitive even when direct personal identifiers are absent.

## 17. AXIS Skills ecosystem integration

The Skills ecosystem may interact with events only through approved, governed adapters. A Skill must not receive unrestricted broker credentials or arbitrary topic access.

Each Skill integration should declare:

- Skill ID, version, publisher and licence/provenance.
- Requested event types and minimum required fields.
- Whether it publishes, consumes or both.
- Required tenant scope and data classification.
- External tool/network permissions, if any.
- Execution limits, timeout, resource limits and failure behaviour.
- Human approval requirements and risk classification.
- Evidence and audit outputs.

The platform should mediate event subscriptions and publication, validate permissions at runtime and isolate Skills from broker administration. Skill output must be labelled according to its evidential status, such as informational, estimated, predictive, recommendation, verified or human-approved. A Skill cannot self-assign a verified or human-approved status.

The current product architecture includes 16 planned Skills ecosystem roles/interfaces; their actual event permissions must be defined individually rather than inferred from the count.

## 18. Safety and domain-specific constraints

Events concerning battery condition, thermal risk, vehicle health, aircraft components, vessel systems, railway assets or heavy equipment are intelligence and workflow inputs. They do not replace:

- Manufacturer safety controls and protection electronics.
- Certified inspection, maintenance or testing procedures.
- Applicable operational control systems.
- Qualified engineers, technicians, operators or other accountable humans.

Safety-related events should include confidence, evidence references, model or rule version, applicable operating context and explicit uncertainty where appropriate. Escalation policies must be domain-specific and reviewed by competent specialists. No universal threshold should be applied across different chemistries, equipment classes, operating environments or regulatory regimes.

Where a message indicates a potentially serious hazard, the system should follow a pre-approved escalation workflow and preserve the evidence trail. It must not automatically issue an unsafe operational command merely because an event was received.

## 19. Observability and audit

Collect structured telemetry for:

- Publish and consume success/failure rates.
- End-to-end event processing latency.
- Broker availability, partition health and consumer lag.
- Retry volume, DLQ count and oldest-message age.
- Schema validation failures and unsupported versions.
- Authentication and authorisation denials.
- Tenant-scope violations and replay operations.
- Outbox/inbox backlog and reconciliation failures.
- Key/certificate expiry and rotation status.

Propagate W3C trace context where appropriate. Correlation IDs must be non-secret and should not encode personal information. Logs must redact sensitive payloads and credentials.

Audit records should capture privileged topic changes, ACL changes, schema approvals, replay, deletion, DLQ disposition and administrative access. Audit storage should be access-controlled and tamper-resistant according to the platform's risk assessment.

## 20. Resilience, backup and disaster recovery

The broker design must document failure domains, replication, quorum or equivalent durability settings, capacity limits and recovery dependencies. Recovery objectives (RTO/RPO) must be defined per event family based on business impact; this specification does not assert universal numeric targets.

Disaster scenarios to test include:

- Broker node or availability-zone failure.
- Network partition and regional connectivity loss.
- Producer outage with growing outbox backlog.
- Consumer outage and lag accumulation.
- Schema registry or identity provider unavailability.
- Key-management service outage or key rotation failure.
- Accidental topic deletion or retention misconfiguration.
- Corrupt or malicious message propagation.
- Regional recovery and controlled replay.

Backups must be protected, periodically restored in a controlled environment and reconciled with event retention and deletion obligations. Replication is not a substitute for backup or recovery testing.

## 21. Operational controls and incident response

Runbooks should cover broker degradation, consumer lag, DLQ spikes, credential compromise, suspected cross-tenant disclosure, schema incompatibility, replay mistakes, data deletion failures and regional recovery.

For a suspected security incident:

1. Preserve relevant logs, broker metadata and audit evidence.
2. Contain affected producer, consumer, credential or topic permissions.
3. Assess tenant and data-classification impact.
4. Stop unsafe replay or automated downstream actions.
5. Rotate or revoke compromised credentials and keys as appropriate.
6. Identify affected event IDs, consumers and derived records.
7. Follow the approved incident, privacy and notification process.
8. Restore service only after risk assessment and documented authorisation.

Incident response must coordinate with the AXIS security, data governance and observability specifications.

## 22. Testing and verification requirements

Testing must use synthetic or explicitly authorised data. External datasets, connectors, SDKs, schemas and code may be included only when their licence or documented permission allows the intended use, including commercial use. Public availability is not permission. Record attribution, notices and share-alike obligations; exclude material with unclear rights pending written permission.

Minimum test areas:

- Schema validation, compatibility and unknown-field handling.
- Producer and consumer authentication and least-privilege ACLs.
- Tenant isolation, including negative cross-tenant tests.
- Duplicate delivery and idempotent processing.
- Out-of-order, delayed and stale event handling.
- Retry exhaustion, DLQ isolation and controlled replay.
- Outbox/inbox crash windows and reconciliation.
- Message tampering, invalid signatures and key rotation where signing is used.
- Sensitive-data leakage and secret scanning.
- Broker outage, network partition and recovery.
- Consumer lag, throughput, back-pressure and load shedding.
- Trace propagation, audit completeness and alert delivery.
- Skill adapter permission boundaries and sandbox isolation.
- Domain-specific safety escalation and human-approval gates.

Every test record should identify the requirement, software/configuration version, environment, test data provenance, execution date, result, logs or evidence reference, defect severity and reviewer. A test plan is not a test result.

## 23. Acceptance criteria

The architecture may be considered ready for a controlled implementation pilot only when the accountable reviewers have evidence that:

1. Every production event family has an owner, purpose, schema, classification and authorised producer/consumer list.
2. Broker authentication and topic-level least-privilege authorisation are configured and tested.
3. Tenant isolation is tested positively and negatively across shared and domain-specific event paths.
4. Consumers safely handle duplicates, retries, out-of-order delivery and poison messages.
5. Outbox/inbox consistency and recovery behaviour are tested under crash and network-failure conditions.
6. Schema compatibility checks are integrated into the release process.
7. Sensitive data and secrets are excluded or protected according to policy.
8. Replay, retention, deletion and DLQ operations are controlled and audited.
9. Observability, alerting and operational runbooks are exercised.
10. Backup restoration and agreed recovery objectives are tested.
11. Skill adapters enforce declared permissions and cannot access unrestricted broker functions.
12. Domain safety escalation and human oversight are reviewed by competent domain owners.
13. All external components and materials have documented licence/provenance approval.
14. Critical and high-severity defects are resolved or formally risk-accepted by an authorised owner.

Passing these criteria does not constitute regulatory certification, independent security assurance or approval for every mobility domain. Production release requires the wider AXIS release gates and explicit accountable approval.

## 24. Decisions still required

The following decisions remain open until supported by an Architecture Decision Record:

- Broker technology and managed/self-hosted operating model.
- Schema registry product and compatibility policy by event family.
- Regional topology, data residency and cross-region replication.
- Encryption/key-management implementation and message-signing scope.
- Topic naming, partitioning and retention values.
- Per-domain RTO/RPO and service-level objectives.
- Event catalogue ownership and operational on-call model.
- Replay approval authority and legal-hold handling.

## 25. Related AXIS specifications

This document should be implemented consistently with:

- AXIS Master Implementation Blueprint.
- AXIS Universal Skill Manifest Schema.
- AXIS OpenAPI Contract.
- AXIS Security Architecture & Threat Model.
- AXIS API Security & Zero-Trust Specification.
- AXIS Data Architecture & Database Security Specification.
- AXIS Data Governance, Privacy & Information Security Policy.
- AXIS Software Supply Chain Security & SBOM Framework.
- AXIS CI/CD Pipeline Engineering Specification.
- AXIS Observability, Monitoring & Incident Response Architecture.
- AXIS Architecture Decision Records & Technical Change Governance.
- AXIS Phase 1 Acceptance Criteria and Automated Test Strategy.

---

**Document end — AXIS-EVENT-001 v1.0**

**Control statement:** This is a proposed engineering baseline. Implementation, testing, independent review, operational readiness and production approval remain separate activities and must be evidenced independently.
