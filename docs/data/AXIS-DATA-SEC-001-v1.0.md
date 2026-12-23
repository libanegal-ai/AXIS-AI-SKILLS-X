# AXIS Data Architecture & Database Security Specification

**Document ID:** AXIS-DATA-SEC-001  
**Version:** 1.0  
**Status:** Proposed Engineering Baseline — Subject to Implementation, Testing and Independent Review  
**Repository:** AXIS-AI-SKILLS-X  
**Applies to:** AXIS platform data stores, databases, data pipelines, Skills data interfaces and operational records  
**Owner:** To be formally assigned

---

## 1. Purpose

This specification defines the proposed data architecture and database security requirements for AXIS. It establishes design controls for data classification, storage, tenant isolation, integrity, encryption, access governance, lifecycle, backup, recovery, migrations and auditability.

It is intended to guide implementation and verification. It does not prove that a database, backup service, encryption configuration, migration process or operational control has been deployed or tested.

## 2. Scope and architecture principles

The specification covers:
- Transactional relational databases, including the proposed PostgreSQL identity and platform stores.
- Time-series and telemetry stores.
- Object and file storage.
- Search indexes and caches.
- Event streams, queues and data pipelines.
- Analytics and reporting stores.
- Data used by AI models, agents and Skills.
- Backup, archive, export and recovery copies.

The architecture SHOULD be designed around:
1. Data minimisation and purpose limitation.
2. Tenant isolation by default.
3. Least-privilege access.
4. Encryption in transit and at rest.
5. Explicit data ownership and classification.
6. Traceable data provenance and lineage.
7. Controlled retention and deletion.
8. Tested backup and restoration.
9. Separation of duties for privileged data operations.
10. Evidence-based assurance.

AXIS is an intelligence and workflow layer. It does not replace manufacturer safety systems, battery-management systems, protection electronics, certified inspection or testing processes, or qualified human decision-makers.

## 3. Data domains and logical stores

The following are logical architectural domains, not confirmation that each technology is deployed.

| Data domain | Illustrative content | Proposed storage pattern |
|---|---|---|
| Identity and access | Accounts, organisations, tenants, memberships, sessions, permissions | Relational database |
| Platform registry | Skills, manifests, versions, service metadata | Relational database and object storage |
| Mobility assets | Asset identity, configuration, lifecycle references | Relational database |
| Telemetry | Time-stamped measurements and events | Time-series or partitioned relational store |
| Evidence | Reports, test evidence, documents and artefacts | Object storage with metadata registry |
| Search | Indexed documents and metadata | Search index |
| Cache | Short-lived derived data and sessions where appropriate | Distributed cache |
| Events | Domain events and workflow messages | Durable event or queue system |
| Analytics | Aggregated and governed reporting data | Analytical store |
| Audit | Security, administrative and evidence events | Append-oriented protected store |

Technology selection MUST be based on workload, security, retention, availability, operational capability and total cost. A logical store in this document does not imply an existing deployment.

## 4. Data classification

Every data asset MUST have an assigned classification and accountable owner before production use.

Proposed classification levels:

- **Public:** approved for unrestricted public release.
- **Internal:** routine business information not intended for public distribution.
- **Confidential:** commercially sensitive, personal or operationally sensitive information requiring controlled access.
- **Restricted:** highly sensitive identity, authentication, security, legally protected or similarly high-impact information requiring enhanced safeguards.

Classification MUST consider content, context, combination risk and applicable legal or contractual obligations. Where classification is uncertain, the more protective category SHOULD apply until reviewed.

Each data inventory record SHOULD include purpose, owner, source, classification, tenant scope, storage location, access roles, retention rule, transfer conditions, deletion method and lineage references.

## 5. Data ownership and purpose

Each data domain MUST have a named accountable owner and defined permitted purposes.

Data collection MUST be limited to what is necessary for a documented product or operational purpose. AXIS MUST NOT collect data merely because it is technically available.

Before a new data source or processing purpose is introduced, the responsible owner SHOULD assess:
- Purpose and necessity.
- Data subjects or affected organisations, where relevant.
- Source authority and provenance.
- Permission and licence conditions.
- Accuracy and quality limitations.
- Sensitivity and security risks.
- Retention and deletion requirements.
- Cross-border transfer implications.
- AI training, inference or evaluation use.

Secondary use, including model training or product analytics, MUST have a documented permission and governance basis. Original collection permission MUST NOT be assumed to permit every later use.

## 6. Multi-tenant data isolation

Tenant isolation is a mandatory architectural control for tenant-scoped data.

Tenant identity MUST be derived from trusted authentication and membership context. Client-provided tenant identifiers MUST NOT independently grant access.

Every tenant-scoped record SHOULD carry an explicit tenant relationship or be reachable only through an enforceable tenant-scoped relationship. Access paths MUST enforce tenant scope in application logic and, where suitable, database policy.

Proposed controls:
- Tenant-aware data-access libraries and repository patterns.
- Database row-level security (RLS) where appropriate.
- Explicit database roles with least privilege.
- Safe transaction-scoped tenant context.
- Tenant-aware cache keys, object paths, search filters, queues and analytics.
- Isolation of background jobs and scheduled tasks.
- Controlled and audited cross-tenant support access.
- Negative tests for horizontal and vertical access violations.

If PostgreSQL RLS is used:
- Policies MUST be enabled and tested for every applicable table.
- Application roles MUST NOT own protected tables or possess bypass privileges.
- Tenant context MUST be set safely within transaction boundaries.
- Connection pooling MUST NOT leak tenant context between requests.
- Tests MUST cover missing, malformed, stale and conflicting tenant context.
- Administrative bypass MUST be restricted, monitored and independently reviewed.

RLS is defence in depth and does not replace application-level authorisation. A tenant identifier in a query, header or body is not proof of authority.

## 7. Database identity and access management

Database access MUST use distinct identities for applications, migrations, monitoring, backups and human administration.

Requirements:
- No shared default administrative credentials.
- Separate runtime and migration roles.
- Least-privilege grants at database, schema, table and function levels.
- No application use of superuser or table-owner accounts.
- Privileged human access through controlled, logged workflows.
- MFA for administrative access where supported.
- Credential rotation and revocation.
- Secrets stored in an approved secrets manager.
- Periodic access recertification.
- Removal of unused and former-user access.

Database functions with elevated privileges, including SECURITY DEFINER functions, MUST have reviewed ownership, fixed and safe search_path, narrowly scoped grants, safe input validation and explicit execution permissions. Public execution MUST be revoked unless specifically justified and approved.

The existing proposed global password-reset database function MUST undergo this review and PostgreSQL security testing before any production use.

## 8. Encryption and key management

### 8.1 In transit

Database, cache, object-storage and service connections SHOULD use authenticated encrypted transport. Certificate validation MUST be enabled. Insecure fallback connections MUST be disabled in production.

### 8.2 At rest

Confidential and Restricted data MUST be protected at rest using encryption appropriate to the selected storage platform and risk. Encryption coverage SHOULD include database volumes, object storage, backups, snapshots and exported files.

### 8.3 Keys

Key management MUST define:
- Key owner and purpose.
- Approved cryptographic service or protected storage.
- Access policy and separation of duties.
- Rotation schedule and emergency rotation process.
- Backup and recovery arrangements.
- Revocation and destruction process.
- Audit evidence.

Encryption keys MUST NOT be stored alongside the encrypted data in an unprotected form. Application-level encryption SHOULD be considered for selected high-sensitivity fields where infrastructure encryption alone is insufficient.

## 9. Data integrity and consistency

Critical data changes SHOULD be validated using database constraints, foreign keys, unique constraints, transaction boundaries and appropriate application-level invariants.

Controls SHOULD include:
- Referential integrity.
- Idempotent write operations where retries are possible.
- Optimistic or pessimistic concurrency controls chosen for workload.
- Consistent event publication patterns, such as transactional outbox where needed.
- Integrity checks for imported and exported data.
- Cryptographic digests for important immutable artefacts.
- Reconciliation for asynchronous or replicated records.
- Explicit handling of partial failures.

Derived AI outputs MUST retain provenance to relevant inputs, model or Skill version, timestamp, transformation and confidence or limitation metadata where appropriate. Estimated or predictive outputs MUST NOT be presented as verified facts.

## 10. Data quality, provenance and lineage

For each material data flow, AXIS SHOULD record:
- Source system or provider.
- Collection or receipt method.
- Timestamp and relevant time-zone context.
- Source version or record identifier.
- Permission and licence basis.
- Transformation and validation steps.
- Destination datasets or services.
- Known limitations and quality status.
- Responsible owner.

Data from external sources MUST be treated according to its trust level. Validation SHOULD cover schema, completeness, plausibility, duplication, freshness and source integrity.

Data quality status MUST be distinct from security approval, legal permission and domain verification. A technically valid record is not necessarily accurate, authorised or safe to rely on.

## 11. Data lifecycle, retention and deletion

Every data category MUST have an approved lifecycle covering creation, active use, archival, retention, deletion and any legal hold.

Retention MUST be purpose-based and no longer than justified by applicable law, contract, operational need or approved evidence requirements.

Deletion design MUST consider:
- Primary databases.
- Replicas and read copies.
- Object storage and versions.
- Search indexes and caches.
- Queues and event stores.
- Analytics and derived datasets.
- Backups and archives.
- Third-party processors and exports.

Where immediate deletion from immutable backups is not feasible, the policy MUST define expiry, access restriction and restoration-time reapplication of deletion requests. Deletion completion MUST be evidenced to the extent technically and legally appropriate.

Legal holds and statutory retention obligations MUST be handled through documented, access-controlled exceptions.

## 12. Data export, import and sharing

Exports MUST be authorised, purpose-limited and logged. Sensitive exports SHOULD require step-up authentication or approval.

Controls SHOULD include:
- Tenant and resource authorisation.
- Field minimisation.
- Format and schema validation.
- Encryption in transit and at rest.
- Expiry and controlled access links.
- Download and sharing audit events.
- Malware scanning where files are accepted.
- Protection against bulk extraction and enumeration.
- Documented recipient and onward-use restrictions.

Imports MUST validate source, format, size, schema, licence or permission, malware risk and tenant destination before processing.

Data sharing with suppliers, partners or external AI providers MUST be governed by documented contractual and privacy/security review.

## 13. Backups and disaster recovery

Backup and recovery requirements MUST be defined for each data store according to business impact and recovery objectives.

Each system owner MUST propose and obtain approval for:
- Recovery Time Objective (RTO).
- Recovery Point Objective (RPO).
- Backup frequency.
- Retention periods.
- Encryption and key dependencies.
- Backup access roles.
- Geographic and resilience requirements.
- Restoration procedure and test cadence.

Backups SHOULD be encrypted, access-restricted, monitored and protected against unauthorised deletion or ransomware. Immutable or offline backup protections SHOULD be considered for critical stores.

A backup is not considered reliable until restoration has been tested. Restore tests MUST verify data integrity, access controls, tenant isolation, application compatibility and recovery evidence.

Disaster recovery plans MUST address loss of a region or provider, corruption, accidental deletion, compromised credentials, key loss and failed migration.

## 14. Database migration and schema change governance

All schema changes MUST be version-controlled and reviewed.

Migrations SHOULD:
- Be deterministic and repeatable where feasible.
- Have clear preconditions and postconditions.
- Be tested against supported database versions and representative data volumes.
- Preserve data integrity and tenant boundaries.
- Avoid destructive operations without an approved migration and recovery plan.
- Define locking, downtime and performance impact.
- Include rollback or forward-fix strategy.
- Be recorded with source revision and execution evidence.

Production migration execution MUST use a dedicated, tightly scoped identity. Application runtime identities MUST NOT have unrestricted schema-alteration privileges.

For high-risk migrations, use staged expand-and-contract approaches where practical. Destructive changes require explicit approval, verified backups and tested restoration or recovery procedures.

## 15. Replication, caches and derived stores

Replicas, caches, search indexes, analytics stores and event streams MUST preserve the same access and privacy boundaries as their source data.

Controls SHOULD include:
- Defined consistency and freshness expectations.
- Tenant-aware filtering and partitioning.
- Encryption and access controls.
- Cache expiry and invalidation strategy.
- Protection against stale authorisation or membership data.
- Rebuild and reconciliation procedures.
- Deletion propagation.
- Monitoring of replication lag and failed consumers.

Sensitive data SHOULD NOT be copied into caches or analytics systems without a documented need and equivalent safeguards.

## 16. AI and Skills data governance

Data used by AXIS models, agents and Skills MUST have documented source, purpose, permission, quality and retention status.

Requirements:
- Do not use data for training, fine-tuning or evaluation without an appropriate documented permission basis.
- Do not infer commercial-use permission from public availability.
- Exclude data with unclear rights until written permission is obtained.
- Record model and Skill versions associated with material outputs.
- Minimise personal and confidential data sent to external model providers.
- Apply tenant boundaries to retrieval, embeddings, vector stores and prompt context.
- Prevent cross-tenant retrieval and leakage.
- Define deletion and re-indexing procedures for derived embeddings and indexes.
- Treat retrieved content as untrusted input, not as system instructions.
- Evaluate model outputs for known limitations and intended use.

AI-generated summaries, predictions or recommendations MUST retain appropriate provenance and MUST NOT be represented as independently verified measurements or certified conclusions.

## 17. Monitoring and audit

Database and data-platform monitoring SHOULD include:
- Authentication failures and unusual access.
- Privileged role and grant changes.
- Cross-tenant denial events.
- Bulk reads and exports.
- Schema and migration activity.
- Backup success and failure.
- Replication lag and integrity errors.
- Unexpected data deletion or modification.
- Unusual query volume and resource exhaustion.
- Key and credential operations.

Logs MUST NOT contain passwords, tokens, private keys or unnecessary raw sensitive data. Audit records SHOULD be protected against tampering and retained according to approved policy.

## 18. Proposed verification and testing

Verification SHOULD include:
- Tenant-isolation tests across all data stores.
- RLS policy tests using non-owner application roles.
- Privilege-escalation and function-permission tests.
- Encryption configuration and certificate-validation tests.
- Backup restoration and recovery exercises.
- Migration upgrade and rollback/forward-fix tests.
- Data integrity and reconciliation tests.
- Retention and deletion propagation tests.
- Export and import authorisation tests.
- Cache, search and embedding tenant-boundary tests.
- Data provenance and licence review.
- Load, failover and resilience tests.

Test data MUST be synthetic or otherwise demonstrably authorised for the intended test use. Fixtures and datasets with unclear commercial or reuse rights MUST be excluded pending written permission.

## 19. Proposed implementation work packages

**WP1 — Data inventory and classification:** identify stores, data owners, classifications, purposes and lifecycle requirements.

**WP2 — Tenant isolation:** define tenant model, safe context propagation, RLS strategy and cross-store isolation tests.

**WP3 — Database identity and encryption:** create separate database roles, secrets integration, TLS enforcement and key-management procedures.

**WP4 — Integrity and lineage:** define constraints, provenance metadata, quality checks and event consistency patterns.

**WP5 — Lifecycle and recovery:** approve retention, deletion, RTO/RPO, backup design and restoration tests.

**WP6 — Migration governance:** implement migration review, deployment roles, preflight checks and recovery plans.

**WP7 — AI and Skills data controls:** establish data permissions, model/Skill provenance, retrieval isolation and derived-data deletion.

**WP8 — Verification:** execute security, integrity, recovery and performance tests; retain evidence; close findings before release.

These work packages are proposed. They do not imply implementation or completion.

## 20. Acceptance criteria

This specification is not considered implemented or accepted until evidence demonstrates that:
- All production-intended data stores are inventoried and have accountable owners.
- Data classification, purpose and retention rules are approved.
- Tenant boundaries are enforced in databases and derived stores.
- RLS, if used, is tested with non-owner roles and safe pooled connections.
- Runtime, migration, backup and administrative identities are separated.
- Privileged database functions have reviewed ownership, search path and grants.
- Encryption in transit and at rest is verified for defined data classes.
- Key lifecycle and emergency rotation are documented and tested.
- Data integrity and provenance controls are operating.
- Backup restoration meets approved RTO/RPO targets in tests.
- Migration and recovery procedures are tested.
- Deletion and retention propagation are evidenced.
- AI and Skills data permissions and tenant retrieval boundaries are enforced.
- Monitoring and audit records are protected and privacy-conscious.
- Critical findings are remediated or covered by valid, time-limited exceptions.
- Independent review is completed for high-impact controls.

No criterion is passed by documentation alone.

## 21. Operational metrics

Potential measures include:
- Percentage of data stores with owners and classification.
- Percentage of tenant-scoped stores with verified isolation tests.
- Privileged database accounts and overdue access reviews.
- Backup success rate and restoration-test success.
- Actual RTO/RPO against approved targets.
- Migration failure and recovery rates.
- Data deletion completion and overdue requests.
- Unresolved provenance or licence issues.
- Number and age of high-risk database findings.

Every metric MUST state scope, denominator, source and reporting period.

## 22. Related AXIS documents

This specification should be used with:
- AXIS Identity Registry Migration.
- AXIS OpenAPI Contract.
- AXIS Security Architecture & Threat Model.
- AXIS Acceptance Criteria & Verification Plan.
- AXIS Automated Test Strategy.
- AXIS Test Data and Fixtures Strategy.
- AXIS Observability and Incident Response Architecture.
- AXIS Data Governance, Privacy & Information Security Policy.
- AXIS ADR & Technical Change Governance.
- AXIS Software Supply Chain Security & SBOM Framework.
- AXIS API Security & Zero-Trust Implementation Specification.

Related documents may evolve independently. Their current versions and implementation status MUST be checked before relying on them.

## 23. Review and change control

Review this baseline at least annually and after material changes to data stores, tenancy, data classification, retention, AI processing, external processors, backup architecture or applicable obligations.

Changes MUST follow the AXIS ADR and technical change governance process. High-impact changes require documented impact assessment, testing evidence and appropriate independent review.

---

**Document end — AXIS-DATA-SEC-001 v1.0**
