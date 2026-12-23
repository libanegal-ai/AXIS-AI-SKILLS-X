# AXIS AI Model Registry — Database Schema & API Implementation Specification

**Document ID:** AXIS-AIMR-001  
**Version:** 1.0  
**Status:** Proposed Engineering Specification — Subject to Architecture Review, Implementation and Validation  
**Repository:** AXIS-AI-SKILLS-X  
**Date:** 23 December 2026  
**Related framework:** AXIS-AIG-001 v1.0 — AI Model Governance, Evaluation & Risk Management Framework

---

## 1. Purpose

This specification defines a proposed database and API design for the AXIS AI Model Registry. The registry is the authoritative inventory for AI models and model versions used by AXIS services, agents, Skills and product interfaces.

It supports model identity and immutable version records; provider and deployment metadata; intended-use statements and domain scope; risk classification and review records; evaluation plans, benchmark datasets and results; licence, provenance and provider data-processing evidence; approval decisions and deployment authorisations; model-to-Skill, model-to-agent and model-to-service dependencies; monitoring, drift events, incidents, restrictions and retirement; and tenant-aware access control with auditable governance operations.

This is a proposed schema and API contract. It does not establish that the database, APIs, controls or user interfaces have been implemented or tested.

## 2. Design principles

1. **Immutable version identity:** model family and model version are distinct records. A released version is not silently overwritten.
2. **Controlled lifecycle:** state transitions require authorisation and audit evidence.
3. **Evidence linkage:** approvals reference evaluation, security, rights and domain-review records.
4. **Least privilege:** registry permissions are separate from model execution permissions.
5. **Tenant isolation:** tenant-owned records are isolated; platform-wide catalogue records are explicitly distinguished.
6. **Traceability:** every material change records actor, time, request correlation and reason.
7. **No self-approval:** model-generated content cannot approve its own model or assign authoritative governance states.
8. **Rights first:** a public model or dataset is not automatically approved for AXIS use.
9. **Fail closed:** missing approval, expired evidence or suspended status prevents new production deployment authorisations.
10. **Portable contracts:** API schemas are versioned and do not depend on a particular model provider.

## 3. Scope and system boundaries

### 3.1 Registry responsibilities

The registry stores metadata and governance evidence references. It does not host model weights, execute inference, act as a secrets vault, or replace the policy enforcement layer.

### 3.2 External systems

Potential integrations include AXIS identity and tenant registry; AXIS Skills catalogue; agent and workflow orchestration; evaluation runners; software supply-chain and licence review services; observability and incident management; secure object storage; and model providers or deployment platforms. These integrations are proposed, not confirmed as implemented.

### 3.3 Data classification

Registry records may contain confidential provider terms, security findings and operational metadata. Evidence artefacts may contain personal, customer or commercially sensitive information. Store only necessary metadata in the relational database; store protected documents in approved object storage with access-controlled references.

## 4. Logical data model

| Entity | Purpose |
|---|---|
| ai_model_families | Stable identity for a model family or product line. |
| ai_model_versions | Immutable version-specific technical and provider metadata. |
| ai_model_cards | Intended use, limitations, domains and human oversight requirements. |
| ai_model_risk_assessments | Risk tier, factors, rationale and reviewer outcome. |
| ai_model_providers | Provider identity and due-diligence status. |
| ai_model_licenses | Licence and usage-rights assessment. |
| ai_model_evaluations | Evaluation runs, metrics, dataset and report references. |
| ai_model_approvals | Scoped approval decisions and conditions. |
| ai_model_deployments | Model-version deployment authorisations and environments. |
| ai_model_dependencies | Links to Skills, agents, services and workflows. |
| ai_model_monitoring_events | Drift, performance and policy signals. |
| ai_model_incidents | Model-related incidents and remediation tracking. |
| ai_model_evidence | Evidence metadata and protected artefact references. |
| ai_model_audit_events | Append-only governance audit trail. |

## 5. Relational database specification

The following PostgreSQL DDL is an illustrative logical baseline. It assumes an existing AXIS identity and tenant foundation. Foreign-key targets for accounts, tenants and users must be mapped to the actual approved identity schema before migration. Do not deploy unchanged without migration review, permission hardening and testing.

### 5.1 Enumerated values

~~~sql
CREATE TYPE axis_model_lifecycle_state AS ENUM (
  'PROPOSED', 'UNDER_REVIEW', 'EXPERIMENTAL', 'EVALUATION',
  'APPROVED_FOR_STAGING', 'APPROVED_FOR_PRODUCTION',
  'RESTRICTED', 'SUSPENDED', 'DEPRECATED', 'RETIRED', 'REJECTED'
);

CREATE TYPE axis_model_risk_tier AS ENUM ('R0', 'R1', 'R2', 'R3');

CREATE TYPE axis_model_evidence_class AS ENUM (
  'INFORMATIONAL', 'ESTIMATED', 'PREDICTIVE', 'RECOMMENDATION',
  'VERIFIED', 'HUMAN_APPROVED', 'BLOCKED'
);

CREATE TYPE axis_model_environment AS ENUM (
  'DEVELOPMENT', 'EVALUATION', 'STAGING', 'PILOT', 'PRODUCTION'
);

CREATE TYPE axis_model_approval_decision AS ENUM (
  'APPROVED', 'APPROVED_WITH_CONDITIONS', 'RESTRICTED',
  'REQUIRES_MORE_EVIDENCE', 'REJECTED', 'SUSPENDED', 'REVOKED'
);

CREATE TYPE axis_model_dependency_type AS ENUM (
  'SKILL', 'AGENT', 'SERVICE', 'WORKFLOW', 'PRODUCT_INTERFACE'
);

CREATE TYPE axis_model_evidence_type AS ENUM (
  'MODEL_CARD', 'RISK_ASSESSMENT', 'EVALUATION_REPORT',
  'DATASET_MANIFEST', 'LICENSE_REVIEW', 'PROVIDER_REVIEW',
  'SECURITY_REVIEW', 'RED_TEAM_REPORT', 'DOMAIN_REVIEW',
  'APPROVAL_RECORD', 'MONITORING_REPORT', 'INCIDENT_REPORT',
  'OTHER'
);
~~~

### 5.2 Provider and model family tables

~~~sql
CREATE TABLE ai_model_providers (
  id UUID PRIMARY KEY,
  provider_key TEXT NOT NULL UNIQUE,
  display_name TEXT NOT NULL,
  website_url TEXT,
  provider_status TEXT NOT NULL DEFAULT 'UNDER_REVIEW'
    CHECK (provider_status IN ('UNDER_REVIEW','APPROVED','RESTRICTED','SUSPENDED','REJECTED')),
  security_review_status TEXT NOT NULL DEFAULT 'NOT_REVIEWED'
    CHECK (security_review_status IN ('NOT_REVIEWED','IN_PROGRESS','PASSED','CONDITIONAL','FAILED','EXPIRED')),
  data_processing_review_status TEXT NOT NULL DEFAULT 'NOT_REVIEWED'
    CHECK (data_processing_review_status IN ('NOT_REVIEWED','IN_PROGRESS','PASSED','CONDITIONAL','FAILED','EXPIRED')),
  review_due_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE ai_model_families (
  id UUID PRIMARY KEY,
  model_key TEXT NOT NULL UNIQUE,
  display_name TEXT NOT NULL,
  provider_id UUID NOT NULL REFERENCES ai_model_providers(id),
  model_type TEXT NOT NULL,
  modalities JSONB NOT NULL DEFAULT '[]'::jsonb,
  description TEXT,
  catalogue_scope TEXT NOT NULL DEFAULT 'PLATFORM'
    CHECK (catalogue_scope IN ('PLATFORM','TENANT')),
  tenant_id UUID,
  lifecycle_state axis_model_lifecycle_state NOT NULL DEFAULT 'PROPOSED',
  owner_user_id UUID,
  created_by UUID NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  CHECK (
    (catalogue_scope = 'PLATFORM' AND tenant_id IS NULL) OR
    (catalogue_scope = 'TENANT' AND tenant_id IS NOT NULL)
  )
);
~~~

### 5.3 Version and model card tables

~~~sql
CREATE TABLE ai_model_versions (
  id UUID PRIMARY KEY,
  model_family_id UUID NOT NULL REFERENCES ai_model_families(id),
  version_key TEXT NOT NULL,
  provider_model_identifier TEXT,
  provider_revision TEXT,
  deployment_mode TEXT NOT NULL
    CHECK (deployment_mode IN ('PROVIDER_API','SELF_HOSTED','PRIVATE_CLOUD','EDGE','OTHER')),
  hosting_region TEXT,
  immutable_digest TEXT,
  release_notes TEXT,
  lifecycle_state axis_model_lifecycle_state NOT NULL DEFAULT 'PROPOSED',
  risk_tier axis_model_risk_tier,
  intended_use_summary TEXT NOT NULL,
  prohibited_use_summary TEXT NOT NULL,
  model_parameters JSONB NOT NULL DEFAULT '{}'::jsonb,
  configuration_digest TEXT,
  approved_at TIMESTAMPTZ,
  retired_at TIMESTAMPTZ,
  created_by UUID NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE (model_family_id, version_key),
  CHECK (retired_at IS NULL OR retired_at >= created_at)
);

CREATE TABLE ai_model_cards (
  id UUID PRIMARY KEY,
  model_version_id UUID NOT NULL REFERENCES ai_model_versions(id),
  card_version INTEGER NOT NULL CHECK (card_version > 0),
  intended_users TEXT NOT NULL,
  supported_domains JSONB NOT NULL DEFAULT '[]'::jsonb,
  excluded_contexts JSONB NOT NULL DEFAULT '[]'::jsonb,
  input_requirements JSONB NOT NULL DEFAULT '{}'::jsonb,
  output_boundaries JSONB NOT NULL DEFAULT '{}'::jsonb,
  known_limitations JSONB NOT NULL DEFAULT '[]'::jsonb,
  failure_modes JSONB NOT NULL DEFAULT '[]'::jsonb,
  human_oversight JSONB NOT NULL DEFAULT '{}'::jsonb,
  monitoring_requirements JSONB NOT NULL DEFAULT '{}'::jsonb,
  fallback_plan TEXT,
  status TEXT NOT NULL DEFAULT 'DRAFT'
    CHECK (status IN ('DRAFT','IN_REVIEW','APPROVED','SUPERSEDED')),
  authored_by UUID NOT NULL,
  reviewed_by UUID,
  approved_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE (model_version_id, card_version)
);
~~~

### 5.4 Risk, rights and evidence tables

~~~sql
CREATE TABLE ai_model_risk_assessments (
  id UUID PRIMARY KEY,
  model_version_id UUID NOT NULL REFERENCES ai_model_versions(id),
  assessment_version INTEGER NOT NULL CHECK (assessment_version > 0),
  risk_tier axis_model_risk_tier NOT NULL,
  severity_score SMALLINT CHECK (severity_score BETWEEN 1 AND 5),
  likelihood_score SMALLINT CHECK (likelihood_score BETWEEN 1 AND 5),
  autonomy_level TEXT NOT NULL
    CHECK (autonomy_level IN ('ADVISORY','HUMAN_CONFIRMED_ACTION','BOUNDED_AUTOMATION','AUTONOMOUS')),
  risk_factors JSONB NOT NULL DEFAULT '{}'::jsonb,
  rationale TEXT NOT NULL,
  residual_risk TEXT,
  status TEXT NOT NULL DEFAULT 'DRAFT'
    CHECK (status IN ('DRAFT','IN_REVIEW','ACCEPTED','REJECTED','SUPERSEDED')),
  assessed_by UUID NOT NULL,
  independently_reviewed_by UUID,
  reviewed_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE (model_version_id, assessment_version)
);

CREATE TABLE ai_model_licenses (
  id UUID PRIMARY KEY,
  model_version_id UUID NOT NULL REFERENCES ai_model_versions(id),
  license_name TEXT,
  license_url TEXT,
  terms_reference TEXT,
  commercial_use_allowed BOOLEAN,
  modification_allowed BOOLEAN,
  redistribution_allowed BOOLEAN,
  attribution_required BOOLEAN,
  share_alike_required BOOLEAN,
  restrictions JSONB NOT NULL DEFAULT '[]'::jsonb,
  permission_evidence_ref TEXT,
  review_status TEXT NOT NULL DEFAULT 'PENDING'
    CHECK (review_status IN ('PENDING','APPROVED','CONDITIONAL','REJECTED','EXPIRED')),
  reviewed_by UUID,
  reviewed_at TIMESTAMPTZ,
  review_due_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE ai_model_evidence (
  id UUID PRIMARY KEY,
  model_version_id UUID REFERENCES ai_model_versions(id),
  evidence_type axis_model_evidence_type NOT NULL,
  title TEXT NOT NULL,
  description TEXT,
  object_storage_ref TEXT NOT NULL,
  content_sha256 TEXT NOT NULL,
  media_type TEXT,
  sensitivity TEXT NOT NULL DEFAULT 'CONFIDENTIAL'
    CHECK (sensitivity IN ('PUBLIC','INTERNAL','CONFIDENTIAL','RESTRICTED')),
  provenance JSONB NOT NULL DEFAULT '{}'::jsonb,
  created_by UUID NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
~~~

### 5.5 Evaluation and approval tables

~~~sql
CREATE TABLE ai_model_evaluations (
  id UUID PRIMARY KEY,
  model_version_id UUID NOT NULL REFERENCES ai_model_versions(id),
  evaluation_key TEXT NOT NULL UNIQUE,
  evaluation_type TEXT NOT NULL
    CHECK (evaluation_type IN ('BASELINE','QUALITY','ROBUSTNESS','CALIBRATION','SAFETY','SECURITY','DOMAIN','PERFORMANCE','REGRESSION','RED_TEAM')),
  dataset_manifest_ref TEXT NOT NULL,
  methodology_ref TEXT NOT NULL,
  evaluator_version TEXT,
  metrics JSONB NOT NULL DEFAULT '{}'::jsonb,
  thresholds JSONB NOT NULL DEFAULT '{}'::jsonb,
  results JSONB NOT NULL DEFAULT '{}'::jsonb,
  outcome TEXT NOT NULL
    CHECK (outcome IN ('PASS','PASS_WITH_LIMITATIONS','FAIL','INCONCLUSIVE')),
  limitations JSONB NOT NULL DEFAULT '[]'::jsonb,
  report_evidence_id UUID REFERENCES ai_model_evidence(id),
  executed_by UUID NOT NULL,
  independently_reviewed_by UUID,
  executed_at TIMESTAMPTZ NOT NULL,
  reviewed_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE ai_model_approvals (
  id UUID PRIMARY KEY,
  model_version_id UUID NOT NULL REFERENCES ai_model_versions(id),
  approval_scope TEXT NOT NULL
    CHECK (approval_scope IN ('STAGING','PILOT','PRODUCTION','DOMAIN_LIMITED')),
  environment axis_model_environment NOT NULL,
  decision axis_model_approval_decision NOT NULL,
  approved_domains JSONB NOT NULL DEFAULT '[]'::jsonb,
  conditions JSONB NOT NULL DEFAULT '[]'::jsonb,
  evidence_ids JSONB NOT NULL DEFAULT '[]'::jsonb,
  valid_from TIMESTAMPTZ,
  expires_at TIMESTAMPTZ,
  decided_by UUID NOT NULL,
  independent_reviewer_id UUID,
  decision_reason TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  CHECK (expires_at IS NULL OR valid_from IS NULL OR expires_at > valid_from)
);
~~~

### 5.6 Deployment, dependency and monitoring tables

~~~sql
CREATE TABLE ai_model_deployments (
  id UUID PRIMARY KEY,
  model_version_id UUID NOT NULL REFERENCES ai_model_versions(id),
  environment axis_model_environment NOT NULL,
  deployment_key TEXT NOT NULL UNIQUE,
  target_service TEXT NOT NULL,
  target_region TEXT,
  approval_id UUID NOT NULL REFERENCES ai_model_approvals(id),
  deployment_config_digest TEXT NOT NULL,
  status TEXT NOT NULL
    CHECK (status IN ('REQUESTED','ACTIVE','RESTRICTED','SUSPENDED','ROLLED_BACK','REMOVED')),
  deployed_at TIMESTAMPTZ,
  ended_at TIMESTAMPTZ,
  created_by UUID NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE ai_model_dependencies (
  id UUID PRIMARY KEY,
  model_version_id UUID NOT NULL REFERENCES ai_model_versions(id),
  dependency_type axis_model_dependency_type NOT NULL,
  dependency_key TEXT NOT NULL,
  dependency_version TEXT,
  tenant_id UUID,
  required BOOLEAN NOT NULL DEFAULT TRUE,
  permission_profile_ref TEXT,
  status TEXT NOT NULL DEFAULT 'ACTIVE'
    CHECK (status IN ('ACTIVE','RESTRICTED','REMOVED')),
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE (model_version_id, dependency_type, dependency_key, dependency_version, tenant_id)
);

CREATE TABLE ai_model_monitoring_events (
  id UUID PRIMARY KEY,
  model_version_id UUID NOT NULL REFERENCES ai_model_versions(id),
  deployment_id UUID REFERENCES ai_model_deployments(id),
  event_type TEXT NOT NULL,
  severity TEXT NOT NULL CHECK (severity IN ('INFO','LOW','MEDIUM','HIGH','CRITICAL')),
  metric_name TEXT,
  observed_value JSONB,
  threshold_value JSONB,
  correlation_id TEXT,
  detected_at TIMESTAMPTZ NOT NULL,
  status TEXT NOT NULL DEFAULT 'OPEN'
    CHECK (status IN ('OPEN','ACKNOWLEDGED','MITIGATING','RESOLVED','FALSE_POSITIVE')),
  resolution_note TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
~~~

### 5.7 Incident and audit tables

~~~sql
CREATE TABLE ai_model_incidents (
  id UUID PRIMARY KEY,
  incident_key TEXT NOT NULL UNIQUE,
  model_version_id UUID REFERENCES ai_model_versions(id),
  deployment_id UUID REFERENCES ai_model_deployments(id),
  severity TEXT NOT NULL CHECK (severity IN ('LOW','MEDIUM','HIGH','CRITICAL')),
  category TEXT NOT NULL,
  summary TEXT NOT NULL,
  affected_scope JSONB NOT NULL DEFAULT '{}'::jsonb,
  status TEXT NOT NULL DEFAULT 'OPEN'
    CHECK (status IN ('OPEN','CONTAINED','INVESTIGATING','REMEDIATING','CLOSED')),
  owner_user_id UUID,
  opened_at TIMESTAMPTZ NOT NULL,
  closed_at TIMESTAMPTZ,
  root_cause TEXT,
  corrective_actions JSONB NOT NULL DEFAULT '[]'::jsonb,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE ai_model_audit_events (
  id UUID PRIMARY KEY,
  model_family_id UUID REFERENCES ai_model_families(id),
  model_version_id UUID REFERENCES ai_model_versions(id),
  tenant_id UUID,
  actor_user_id UUID,
  actor_type TEXT NOT NULL CHECK (actor_type IN ('USER','SERVICE','SYSTEM')),
  action TEXT NOT NULL,
  target_type TEXT NOT NULL,
  target_id UUID,
  before_state JSONB,
  after_state JSONB,
  reason TEXT,
  correlation_id TEXT,
  occurred_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
~~~

### 5.8 Migration and hardening notes

- Select UUID generation explicitly: application-generated IDs or an approved PostgreSQL extension.
- Map foreign keys to the actual AXIS identity tables and columns.
- Add indexes for foreign keys, lifecycle state, provider, model key, tenant, risk tier, approval expiry, deployment status and event timestamps.
- Enforce immutability for approved version snapshots and append-only audit events.
- Use least-privilege database roles; application roles must not own tables or bypass RLS.
- Apply row-level security to tenant-scoped records. Platform catalogue visibility must be explicitly authorised.
- Do not rely on nullable tenant identifiers alone as an isolation control.
- Store evidence in encrypted object storage and verify SHA-256 digests on retrieval.
- Validate JSONB schemas at the API boundary; do not place secrets or raw sensitive prompts in registry tables.
- Use UTC timestamps and synchronised clocks.
- Test migrations against a disposable PostgreSQL environment before any shared or production database.

## 6. Tenant isolation and access model

### 6.1 Proposed permissions

| Permission | Typical role |
|---|---|
| model.read | Approved registry readers. |
| model.create | Model Owner or authorised catalogue curator. |
| model.update_metadata | Model Owner within assigned scope. |
| model.submit_review | Model Owner / reviewer. |
| model.review_risk | Independent Model Risk Reviewer. |
| model.approve_staging | Staging Release Authority. |
| model.approve_production | Production Release Authority. |
| model.suspend | Designated security/governance authority under emergency procedure. |
| model.manage_provider | Provider governance owner. |
| model.read_evidence | Explicit evidence access grant. |
| model.audit.read | Authorised audit and governance roles. |

### 6.2 Tenant rules

- Platform catalogue models and tenant-private models must be distinguishable.
- Tenant users may only read or modify tenant-owned records permitted by their role.
- A tenant must not infer another tenant's model usage, evaluations, deployment metadata or confidential evidence.
- Platform administrators require explicit privileged access, justification and audit.
- Cross-tenant dependency links require an approved platform-level policy.
- Tenant context must derive from authenticated identity and authorised membership, not an untrusted request body alone.

### 6.3 Row-level security

Enable RLS on tenant-scoped tables after the tenant context mechanism is established. Define both USING and WITH CHECK policies. Ensure connection-pool reuse cannot leak tenant context; set context transaction-locally and reset safely. Test direct SQL access, API access, background jobs and privileged roles. Address superuser and table-owner bypass risks operationally.

## 7. API design

Base path: /v1/ai-model-registry

All endpoints require authenticated identity. Authorisation must be checked at resource and tenant level. The API must not accept a client-supplied role or trust a tenant identifier without validating membership.

### 7.1 API conventions

- JSON request and response bodies.
- UUID identifiers and UTC ISO 8601 timestamps.
- Cursor-based pagination for large collections.
- Idempotency keys for create operations where retries may occur.
- Optimistic concurrency through ETag / If-Match or an explicit version field.
- Consistent error envelope with machine-readable code and correlation ID.
- Rate limits on search, evidence and mutation endpoints.
- Sensitive fields redacted from logs.
- OpenAPI contract versioned with the service.

### 7.2 Endpoint catalogue

| Method | Path | Purpose |
|---|---|---|
| GET | /models | Search permitted model families. |
| POST | /models | Register a model family. |
| GET | /models/{modelId} | Read model family metadata. |
| PATCH | /models/{modelId} | Update permitted mutable metadata. |
| GET | /models/{modelId}/versions | List versions. |
| POST | /models/{modelId}/versions | Register a new version. |
| GET | /versions/{versionId} | Read a version. |
| POST | /versions/{versionId}/model-card | Submit a model card revision. |
| POST | /versions/{versionId}/risk-assessments | Create a risk assessment. |
| POST | /versions/{versionId}/licenses | Record rights/licence review. |
| POST | /versions/{versionId}/evaluations | Register an evaluation run. |
| GET | /versions/{versionId}/evaluations | List evaluation runs. |
| POST | /versions/{versionId}/approvals | Submit an approval decision. |
| GET | /versions/{versionId}/approvals | List approval history. |
| POST | /versions/{versionId}/deployments | Request an authorised deployment. |
| GET | /versions/{versionId}/dependencies | List Skill/agent/service dependencies. |
| POST | /versions/{versionId}/dependencies | Register a dependency. |
| POST | /versions/{versionId}/monitoring-events | Ingest a monitoring event. |
| POST | /incidents | Register a model incident. |
| GET | /incidents/{incidentId} | Read an authorised incident. |
| GET | /audit-events | Search permitted audit events. |
| POST | /versions/{versionId}/suspend | Suspend a version under authorised procedure. |
| POST | /versions/{versionId}/retire | Retire a version. |

### 7.3 Example model registration request

~~~json
{
  "modelKey": "provider-family-example",
  "displayName": "Example Model Family",
  "providerId": "00000000-0000-4000-8000-000000000001",
  "modelType": "MULTIMODAL",
  "modalities": ["TEXT", "IMAGE"],
  "catalogueScope": "PLATFORM",
  "description": "Illustrative placeholder only"
}
~~~

This is an illustrative contract example, not a real provider registration.

### 7.4 Example model version request

~~~json
{
  "versionKey": "provider-version-pinned",
  "providerModelIdentifier": "provider-specific-id",
  "deploymentMode": "PROVIDER_API",
  "hostingRegion": "REVIEW_REQUIRED",
  "intendedUseSummary": "Defined, bounded assistance use",
  "prohibitedUseSummary": "No safety-critical autonomous control",
  "riskTier": "R1",
  "modelParameters": {
    "temperature": 0,
    "maxOutputTokens": 2048
  }
}
~~~

Provider identifiers and parameter semantics must be validated against provider contracts. Do not assume parameters have identical meanings across providers.

### 7.5 Example approval request

~~~json
{
  "approvalScope": "STAGING",
  "environment": "STAGING",
  "decision": "APPROVED_WITH_CONDITIONS",
  "approvedDomains": ["ROAD_ELECTRIC_MOBILITY"],
  "conditions": [
    {
      "condition": "Human review required for consequential recommendations",
      "ownerRole": "MODEL_OWNER",
      "dueAt": "2027-01-31T00:00:00Z"
    }
  ],
  "evidenceIds": [
    "00000000-0000-4000-8000-000000000002"
  ],
  "decisionReason": "Illustrative example; not an actual approval"
}
~~~

An approval endpoint must reject decisions where the actor lacks authority, required evidence is missing, approval has expired, or separation-of-duties requirements are unmet.

## 8. Lifecycle transition policy

The service must enforce state transitions centrally. Clients must not directly patch lifecycle state.

| Current state | Allowed next state | Required condition |
|---|---|---|
| PROPOSED | UNDER_REVIEW, REJECTED | Registry metadata and owner present. |
| UNDER_REVIEW | EXPERIMENTAL, EVALUATION, REJECTED | Initial governance screening. |
| EXPERIMENTAL | EVALUATION, RESTRICTED, REJECTED | Isolated test scope. |
| EVALUATION | APPROVED_FOR_STAGING, RESTRICTED, REJECTED | Evaluation and risk review evidence. |
| APPROVED_FOR_STAGING | APPROVED_FOR_PRODUCTION, RESTRICTED, SUSPENDED | Production gates and release authority. |
| APPROVED_FOR_PRODUCTION | RESTRICTED, SUSPENDED, DEPRECATED | Controlled governance decision. |
| RESTRICTED | UNDER_REVIEW, EVALUATION, SUSPENDED, RETIRED | Restriction review and evidence. |
| SUSPENDED | UNDER_REVIEW, REJECTED, RETIRED | Incident or suspension resolution. |
| DEPRECATED | RETIRED | Dependency migration and retirement checks. |

Additional transitions require an approved ADR. Rejected and retired records are terminal for deployment purposes; a materially new version must be registered separately.

## 9. Approval policy enforcement

Before creating an active deployment, the service must verify:

1. Model version exists and is not suspended, rejected or retired.
2. Required model card is approved.
3. Risk assessment is accepted and current.
4. Licence and rights review permits the proposed use.
5. Provider security and data-processing reviews are current.
6. Evaluation results meet approved thresholds for the intended scope.
7. Domain review exists where required.
8. Approval decision covers the exact version, environment and domain.
9. Approval has not expired or been revoked.
10. Human oversight and rollback requirements are configured.
11. Required independent reviewer differs from proposer/owner where policy requires.
12. Tenant and service permissions are valid.

A deployment authorisation must bind to the exact model version, configuration digest, environment, domain scope and approval record. Any material change invalidates or triggers re-evaluation of the authorisation.

## 10. Audit and event model

Every create, update, review, approval, rejection, suspension, deployment, rollback, dependency change and retirement must emit an audit event.

Audit events should contain actor identity, actor type, action, target, tenant scope, timestamp, reason, correlation ID and before/after metadata where appropriate. Do not store raw prompts, secrets or unnecessary personal data in the audit log.

Audit storage should be append-only for application roles. Corrections should be represented by subsequent events, not destructive edits. Audit access must be restricted and monitored.

Proposed domain events:

- ai.model.family.registered
- ai.model.version.registered
- ai.model.card.submitted
- ai.model.risk.assessed
- ai.model.license.reviewed
- ai.model.evaluation.completed
- ai.model.approval.decided
- ai.model.deployment.authorised
- ai.model.deployment.suspended
- ai.model.monitoring.alerted
- ai.model.incident.opened
- ai.model.version.retired

Events must use the AXIS event envelope, schema versioning, tenant identity, correlation/causation identifiers and idempotent consumer patterns. Event publication should use a transactional outbox or equivalent reliable delivery pattern.

## 11. Security requirements

- OIDC/OAuth2 authentication through the approved AXIS identity service.
- MFA and stronger step-up authentication for privileged approval actions.
- RBAC plus resource and tenant-level ABAC checks.
- Service-to-service authentication with scoped identities.
- TLS in transit and encryption at rest using approved key management.
- Secrets held outside the registry database.
- Strict input validation and output encoding.
- Parameterised SQL; no dynamic SQL from user-controlled identifiers.
- Rate limits and abuse controls.
- Evidence download authorisation and short-lived access links.
- Audit trail integrity and restricted audit access.
- No public listing of private tenant model metadata.
- No model or agent self-approval.
- Secure backups, recovery testing and retention controls.
- Dependency, container and API security scanning in CI/CD.
- Threat modelling and penetration testing before production exposure.

## 12. Privacy and retention

Store the minimum metadata needed for governance. Define retention schedules for model metadata, evaluation reports, approval records, incidents and audit events. Evidence deletion must account for legal holds, contractual obligations and audit requirements.

The registry must not be used as a general-purpose store for user prompts, inference payloads, training corpora or raw customer datasets. Store those only in separately governed systems with approved purpose and retention.

## 13. Operational requirements

Define service objectives only after workload measurement. At minimum, plan for health and readiness endpoints; structured logs with correlation IDs; request volume, latency and error metrics; tracing across identity, registry, evidence storage and deployment services; alerts for expired approvals, suspended model use, provider review expiry and unusual privileged actions; backup and restore; database migration and rollback; approved disaster recovery objectives; runbooks and on-call ownership.

## 14. Testing and verification plan

### 14.1 Database tests

- Schema migration applies cleanly to a supported PostgreSQL version.
- Foreign keys and uniqueness constraints behave as intended.
- Immutable version and audit protections cannot be bypassed by application roles.
- RLS prevents cross-tenant reads and writes.
- Connection pooling does not leak tenant context.
- Expired and revoked approvals cannot authorise deployment.
- Concurrent updates detect stale versions.
- Evidence digest mismatch is detected.
- Backup and restore preserve referential integrity.

### 14.2 API tests

- Authentication and resource authorisation on every endpoint.
- Tenant spoofing and cross-tenant IDOR attempts are denied.
- Invalid lifecycle transitions are rejected.
- Model owner cannot self-approve where independent review is required.
- Approval cannot be reused for a different version, environment or domain.
- Suspended, retired or rejected versions cannot be deployed.
- Duplicate idempotency keys do not create duplicate records.
- Pagination and filters do not leak restricted records.
- Error responses do not disclose secrets or internal stack traces.
- Rate limits and abuse controls operate as designed.

### 14.3 Security and resilience tests

- Privilege escalation and role manipulation.
- SQL injection and unsafe JSON handling.
- Evidence access-control bypass.
- Audit tampering attempts.
- Provider compromise and version-change scenarios.
- Event replay, duplicate delivery and out-of-order event handling.
- Database failover and recovery.
- High-volume read and write behaviour.
- Incident suspension propagation to dependent Skills and agents.

### 14.4 Acceptance evidence

Each test result must include test ID, build/commit, environment, database version, test data provenance, execution timestamp, expected result, actual result, logs or report reference, defect severity and reviewer. Do not mark tests passed without recorded execution evidence.

## 15. Implementation sequence

**Phase A — Schema and migration**
- Confirm identity and tenant foreign-key mappings.
- Review DDL and naming conventions.
- Implement migrations and indexes.
- Implement RLS and database roles.
- Test migration, rollback and tenant isolation.

**Phase B — Registry service**
- Implement model family and version CRUD.
- Implement model cards, risk, licence and evidence metadata.
- Implement lifecycle transition service.
- Implement audit and idempotency.

**Phase C — Governance workflows**
- Implement evaluations and reviewer workflows.
- Implement approval and expiry enforcement.
- Implement dependency registration.
- Implement deployment authorisation.

**Phase D — Operations**
- Implement monitoring and incident endpoints.
- Integrate events and observability.
- Implement backup, recovery and operational runbooks.
- Conduct security and acceptance testing.

**Phase E — Controlled pilot**
- Register a limited set of non-critical models.
- Use synthetic or appropriately permitted evaluation data.
- Validate approval, suspension and rollback flows.
- Expand only after formal review and evidence.

No timeline or release date is guaranteed by this specification.

## 16. Proposed acceptance criteria

- [ ] Actual AXIS identity and tenant schema mappings reviewed and approved.
- [ ] DDL migration created, peer-reviewed and applied in a disposable test environment.
- [ ] Database roles and least-privilege grants implemented.
- [ ] RLS policies implemented and cross-tenant tests pass.
- [ ] Model family and immutable version registry implemented.
- [ ] Model card, risk, licence and evidence workflows implemented.
- [ ] Evaluation records and benchmark provenance linked.
- [ ] Lifecycle transitions enforced server-side.
- [ ] Approval and deployment binding enforced.
- [ ] Separation-of-duties checks implemented.
- [ ] Skill, agent and service dependency links implemented.
- [ ] Append-only audit and reliable event publication implemented.
- [ ] Monitoring, suspension and incident workflows integrated.
- [ ] API authentication, authorisation, rate limiting and validation tested.
- [ ] Backup, restore and disaster recovery tests recorded.
- [ ] Security testing and independent review completed.
- [ ] Operational ownership and runbooks approved.

A criterion is complete only when its implementation artefact and verification evidence are linked. This specification itself is not proof that any criterion has passed.

## 17. Open decisions before implementation

Architecture and engineering owners must resolve:

1. Exact PostgreSQL version and migration tooling.
2. Actual identity schema table and column mappings.
3. Tenant context propagation and RLS strategy.
4. Platform catalogue versus tenant-private model ownership.
5. Evidence object storage provider and key-management design.
6. Event broker and transactional outbox implementation.
7. API framework and service ownership.
8. Model provider integration patterns.
9. Retention periods and legal-hold requirements.
10. Named approval authorities and risk acceptance thresholds.

Record decisions as Architecture Decision Records before implementation where they materially affect security, tenancy or data integrity.

## 18. Status and limitations

This specification is a proposed database and API design. It is not an executable migration package, deployed service, completed security review, passing test report, provider approval or production authorisation.

The SQL is illustrative and requires alignment with the actual AXIS identity schema, migration conventions, PostgreSQL version, security architecture and operational environment. UUID generation, RLS, privileged-role behaviour, immutable records, audit integrity and approval enforcement require implementation and adversarial testing.

---

**End of document — AXIS-AIMR-001 v1.0**
