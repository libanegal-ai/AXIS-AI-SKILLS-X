# AXIS AI Model Routing, Selection & Cost Optimisation Engine
## Technical Engineering Specification — AXIS-AIMROUTE-001 v1.0

**Status:** Proposed Engineering Baseline — Subject to Architecture Review, Implementation, Testing and Security Validation  
**Owner:** Axis Ledger Lab Ltd  
**Repository:** AXIS-AI-SKILLS-X  
**Path:** `docs/ai-governance/AXIS-AIMROUTE-001-v1.0.md`

---

## 1. Purpose

This specification defines a governed routing and model-selection capability for AXIS. It selects an eligible AI model or provider for a task using declared capability, evaluation evidence, risk, latency, cost, data-handling constraints, availability and policy.

The router is an orchestration control. It does not establish that a model is accurate, safe, certified or suitable merely because it is available or inexpensive. Selection must be constrained by approved model-registry records and current evaluation evidence.

## 2. Scope and non-goals

### In scope
- Model/provider catalogue integration and registry-backed eligibility.
- Task classification and capability matching.
- Policy-constrained selection and explainable decision records.
- Cost, latency, quality and availability optimisation.
- Provider adapters, timeouts, retries and controlled fallback.
- Version pinning, configuration provenance and change control.
- Privacy, residency, retention, licensing and contractual constraints.
- Budget controls, quotas, metering and cost attribution.
- Monitoring, evaluation feedback, drift response and audit.

### Non-goals
- Replacing domain-specific safety systems, manufacturer controls, accredited testing or qualified human judgement.
- Allowing a model to approve itself, alter its own risk tier or self-assign evidence status.
- Guaranteeing lowest cost, fixed latency, uninterrupted provider service or model correctness.
- Sending data to a provider without an approved purpose, lawful basis where applicable, and documented processing permission.
- Automatically executing high-impact actions solely because a model recommends them.

## 3. Architectural position

The routing engine sits between AXIS AI Runtime / Tool Broker and approved model-provider adapters. It consumes model registry and evaluation records; it returns a routing decision and a controlled execution plan.

Logical flow:

1. Skill or agent submits a typed task request.
2. Runtime authenticates the caller and resolves tenant, user, Skill and policy context.
3. Task classifier assigns a task category and required capability profile.
4. Policy engine builds hard eligibility constraints.
5. Candidate resolver queries the approved model registry.
6. Evaluation gate checks current benchmark and risk evidence.
7. Optimiser ranks eligible candidates against the request objective.
8. Budget and privacy gates perform a final authorisation check.
9. Router creates an immutable decision record and invokes the selected adapter.
10. Runtime validates response, records usage and evidence, and applies fallback rules only when permitted.

The policy engine must run before weighted ranking. A high score cannot override a failed hard constraint.

## 4. Core components

| Component | Responsibility |
|---|---|
| Task Profile Resolver | Validates task type, modality, domain, sensitivity and quality requirements |
| Policy Constraint Engine | Applies tenant, security, privacy, risk and provider restrictions |
| Registry Connector | Retrieves approved models, versions, capabilities and lifecycle state |
| Evaluation Evidence Gate | Checks benchmark freshness, thresholds and evaluation scope |
| Candidate Eligibility Engine | Excludes models that fail any mandatory condition |
| Multi-objective Ranker | Scores eligible candidates against the request objective |
| Budget & Quota Guard | Enforces per-request, tenant and organisation limits |
| Provider Adapter Layer | Normalises provider requests, responses, errors and usage |
| Fallback Controller | Applies bounded and policy-approved alternate routes |
| Decision & Usage Ledger | Persists decisions, cost estimates, actual usage and outcomes |
| Monitoring & Feedback | Tracks quality, drift, cost, latency and provider health |

## 5. Task request contract

Every routing request must carry a validated task envelope. Suggested logical fields:

- `request_id`: globally unique request identifier.
- `tenant_id`, `organisation_id`: trusted identity context, not caller-overridable.
- `principal_id`, `skill_id`, `agent_id`: authenticated execution identity.
- `task_type`: controlled taxonomy value.
- `mobility_domain`: one of the approved domains or `cross_domain`.
- `required_capabilities`: structured capability requirements.
- `input_modalities`, `output_modalities`: text, image, audio, structured data or other approved types.
- `data_classification`: classification assigned by trusted policy, not model inference.
- `processing_region`: permitted processing region or residency rule.
- `risk_tier`: policy-derived risk tier.
- `quality_profile`: required evaluation metrics and minimum thresholds.
- `latency_budget_ms`: optional upper bound.
- `max_cost`: optional request-level spending ceiling and currency.
- `fallback_policy_id`: approved fallback policy reference.
- `required_model_version`: optional pinned model/version.
- `purpose_code`: approved processing purpose.
- `correlation_id`: trace and audit correlation.

Reject unknown mandatory enum values, missing trusted context, invalid bounds and conflicting requirements. Never trust tenant, principal, classification or risk fields supplied without server-side verification.

## 6. Task taxonomy and capability matching

Maintain a versioned taxonomy, not free-form string matching alone. Initial task families may include:
- extraction and structured transformation;
- classification and routing;
- summarisation and retrieval-grounded synthesis;
- reasoning and planning;
- code generation or review;
- vision and document understanding;
- speech and multimodal processing;
- anomaly explanation and diagnostic assistance;
- translation and localisation;
- safety-sensitive decision support.

Capability matching must use explicit registry metadata and evaluation evidence. Marketing descriptions or provider model names are not sufficient evidence.

For each task family define:
- mandatory capabilities;
- optional capabilities;
- minimum evaluation profile;
- permitted data classifications;
- prohibited use cases;
- human review requirement;
- timeout and retry profile;
- evidence output requirements.

## 7. Hard eligibility constraints

A candidate is eligible only when all applicable conditions pass:

1. Registry lifecycle state is approved and active.
2. Exact model and provider version are identifiable and traceable.
3. Required capability and modality are supported.
4. Required benchmark evidence exists, is in scope and is sufficiently recent.
5. Minimum quality and safety thresholds are met.
6. Model risk tier is permitted for this task and domain.
7. Provider contract and intended-use rights permit the proposed use.
8. Data processing, retention, training-use and residency constraints are satisfied.
9. Tenant and organisation policy permit the provider and region.
10. Required security review and approvals are current.
11. Budget, quota and maximum-cost constraints can be met.
12. Required human approval is available before any controlled action.

A missing or stale mandatory field is a fail-closed condition. An administrator may not silently bypass a failed constraint; any exception must use a documented, time-limited, authorised exception workflow with compensating controls.

## 8. Risk and use-case policy

The router must consume risk classifications from AXIS governance. It must not independently downgrade risk to make a candidate eligible.

Suggested routing safeguards:
- Low-risk informational tasks: eligible models meeting ordinary quality and privacy rules.
- Moderate-risk decision support: stronger evaluation thresholds, provenance and uncertainty requirements.
- High-impact or safety-sensitive tasks: restricted approved models, domain-specific evidence, human oversight and explicit action boundaries.
- Prohibited tasks: block routing or return a safe refusal/escalation result.

For road/electric mobility, aviation, maritime, railway, heavy equipment, public transport and micromobility, thresholds and permitted outputs must be defined by domain-specific safety owners. No universal battery, vehicle or mobility safety threshold is implied.

## 9. Multi-objective ranking

Ranking occurs only after hard eligibility filtering. The optimiser may use normalised dimensions:
- evaluation quality for the exact task profile;
- safety and robustness evidence;
- calibrated uncertainty performance;
- latency distribution (including tail latency);
- estimated cost for the expected input/output size;
- provider availability and recent reliability;
- operational locality where permitted;
- energy or resource efficiency where measured reliably.

A configurable weighted score may be used for eligible candidates:

`score = Σ(weight_i × normalised_metric_i)`

Weights must be versioned by task profile, reviewed by governance and visible in the decision record. Do not combine incomparable metrics without documented normalisation. Missing metric values must not be treated as favourable values. For safety-critical profiles, mandatory thresholds take precedence over aggregate score.

Support at least these objective profiles:
- `QUALITY_FIRST`
- `BALANCED`
- `LATENCY_FIRST`
- `COST_CONTROLLED`
- `REGION_CONSTRAINED`

The caller may request an objective profile only if tenant policy permits it. The caller cannot weaken hard eligibility conditions.

## 10. Cost estimation and budget enforcement

Before invocation, estimate cost using the provider's current approved pricing configuration and expected input/output usage. Record:
- pricing source and effective date;
- model/provider/version;
- input and output unit assumptions;
- currency and conversion source if conversion is used;
- estimated cost and estimation uncertainty;
- request, tenant and organisation budget limits.

After invocation, record actual provider-reported usage and actual charge when available. Distinguish estimated, provider-reported and invoiced costs. Never represent an estimate as a settled charge.

Enforce:
- per-request maximum;
- per-user and per-Skill quota;
- tenant and organisation budget;
- rate and concurrency limits;
- emergency spend stop;
- alerts for anomalous usage.

If actual cost is unavailable, mark it unavailable; do not fabricate it. Pricing data must be refreshed and versioned. Currency conversion must use a traceable source and timestamp.

## 11. Provider adapters

Each adapter must implement a common internal contract:
- capability declaration;
- authentication via managed secrets or workload identity;
- request/response schema mapping;
- timeout and cancellation;
- structured error mapping;
- usage and cost metadata;
- provider request identifier;
- health and availability signals;
- data-processing and region metadata.

Adapters must not log raw prompts, secrets or sensitive payloads by default. Redaction and minimal telemetry are mandatory. Provider SDKs and dependencies require licence, provenance and vulnerability review.

## 12. Fallback, retry and circuit breaker

Fallback is not an unrestricted attempt to find any responding model.

Fallback is permitted only when:
- the fallback policy explicitly lists eligible alternatives;
- each alternative independently passes the same hard constraints;
- the task's data classification and purpose remain permitted;
- the fallback does not weaken quality, safety or human-review requirements;
- the remaining budget and latency budget allow it.

Retry only transient, retryable errors with bounded attempts, exponential backoff and jitter. Do not automatically retry non-idempotent external actions. Use idempotency keys where supported. Apply circuit breakers and provider health thresholds. Do not silently switch provider regions.

If no eligible candidate remains, return a controlled unavailable/blocked outcome and, where appropriate, route to a human workflow.

## 13. Version pinning and configuration governance

Production routes must identify immutable model version or provider deployment identifiers wherever the provider supports them. If a provider exposes only a moving alias, mark the route as non-reproducible and apply enhanced change monitoring and approval.

Version and audit:
- model identifier and version;
- provider and deployment/region;
- adapter version;
- system prompt and template version;
- task taxonomy version;
- policy and scoring configuration version;
- evaluation report identifiers;
- pricing snapshot;
- routing decision and fallback history.

Changes to weights, eligibility thresholds, prompt templates, model versions or provider regions require review and controlled release. Emergency changes must be time-limited and retrospectively reviewed.

## 14. Privacy, data residency and provider governance

Before routing, evaluate data minimisation and whether the task can be completed with redacted, pseudonymised or synthetic input. Apply approved provider-specific processing terms and data retention settings.

Maintain a provider register with:
- legal entity and service;
- approved purposes and data categories;
- processing and storage regions;
- retention and deletion commitments;
- training-use terms;
- subprocessors and transfer mechanism where relevant;
- security assurance evidence and review date;
- contract owner and approval status.

Do not infer legal compliance from a provider's marketing statements. Legal and privacy owners must review applicable obligations and cross-border transfers. If permission or terms are unclear, exclude the provider until documented approval is obtained.

## 15. Skills and agent integration

Every Skill and agent role must declare:
- allowed task families and domains;
- permitted model profiles;
- maximum risk tier;
- data classifications it may process;
- budget and rate limits;
- required human approval points;
- allowed fallback policy;
- required output schema and evidence class.

The router must enforce these declarations at runtime. A Skill cannot escalate its own privileges by editing its manifest at execution time. Manifest changes require signature/provenance validation and registry approval.

## 16. Output validation and evidence classes

The router selects a model; it does not certify the model's answer. Runtime validation and evidence management remain separate controls.

AXIS evidence classes:
- `INFORMATIONAL`
- `ESTIMATED`
- `PREDICTIVE`
- `RECOMMENDATION`
- `VERIFIED`
- `HUMAN_APPROVED`
- `BLOCKED`

A model or router cannot self-assign `VERIFIED` or `HUMAN_APPROVED`. Those statuses require the defined independent evidence process or authorised human approval. If output validation fails, required provenance is missing, or policy is breached, mark the result blocked or send it for review.

## 17. Security controls

- Authenticate every caller and service; authorise every task.
- Derive tenant context from verified identity and enforce tenant isolation in registry queries, budgets, logs and decision records.
- Protect provider credentials in a secrets manager; never expose them to prompts or Skills.
- Use TLS in transit and approved encryption at rest.
- Apply input size limits, schema validation, content controls and prompt-injection defences.
- Treat retrieved documents, user content and model outputs as untrusted.
- Prevent model output from directly invoking privileged tools; use the AXIS Tool Broker and policy checks.
- Separate routing administration from model execution permissions.
- Audit policy changes, exceptions, provider changes and access to sensitive routing records.
- Apply least privilege to service accounts and database roles.
- Redact personal and confidential information from telemetry.

## 18. Data model (logical)

Implementation may use relational tables with immutable audit/event records. Suggested entities:
- `routing_task_profiles`
- `routing_policy_versions`
- `routing_policy_constraints`
- `routing_objective_profiles`
- `routing_objective_weights`
- `routing_provider_allowlist`
- `routing_fallback_policies`
- `routing_decisions`
- `routing_candidates`
- `routing_attempts`
- `routing_usage_records`
- `routing_budget_accounts`
- `routing_budget_events`
- `provider_health_snapshots`
- `pricing_snapshots`
- `routing_exceptions`

Every tenant-owned record must carry tenant scope and be protected by database-level isolation controls. Global reference data must be explicitly distinguished from tenant-owned configuration. Store policy/configuration versions and immutable decision snapshots so historical decisions can be reconstructed.

## 19. API surface (proposed)

Example versioned endpoints; exact schemas belong in the OpenAPI contract:
- `POST /v1/ai/routing/decisions` — request a routing decision and, where authorised, execute.
- `POST /v1/ai/routing/preview` — explain eligible candidates without invoking a model.
- `GET /v1/ai/routing/decisions/{decision_id}` — retrieve an authorised decision record.
- `GET /v1/ai/routing/decisions/{decision_id}/attempts` — retrieve attempt/fallback history.
- `GET /v1/ai/routing/policies` — list policies visible to caller.
- `POST /v1/ai/routing/policies` — create a draft policy (privileged role).
- `POST /v1/ai/routing/policies/{policy_id}/submit` — submit for approval.
- `POST /v1/ai/routing/policies/{policy_id}/activate` — activate an approved version.
- `GET /v1/ai/routing/usage` — query authorised usage and cost attribution.
- `POST /v1/ai/routing/budgets/{budget_id}/suspend` — privileged emergency spend stop.

Require authentication, object-level authorisation, tenant scoping, idempotency for relevant operations, rate limiting, pagination and standard error envelopes. Preview endpoints must not reveal models or provider metadata that the caller is not authorised to see.

## 20. Observability and operational metrics

Monitor by task profile, model/version, provider, region and tenant where privacy policy permits:
- eligible-candidate count and no-route rate;
- routing decision latency;
- provider success/error/timeout rates;
- p50/p95/p99 latency;
- estimated versus reported cost variance;
- budget and quota denials;
- fallback and retry frequency;
- evaluation freshness and threshold failures;
- output validation and human escalation rates;
- model quality/drift indicators from approved evaluation pipelines.

Do not log raw sensitive prompts or responses as a default observability practice. Dashboards and alerts must use minimised, access-controlled telemetry.

## 21. Failure handling

| Condition | Required behaviour |
|---|---|
| No eligible model | Block or human-escalate; do not bypass policy |
| Evaluation evidence stale | Exclude candidate or require authorised re-evaluation |
| Budget exceeded | Deny invocation and emit budget event |
| Provider timeout | Bounded retry, then policy-approved fallback |
| Provider region mismatch | Block; never silently change region |
| Pricing unavailable | Apply configured conservative policy or block cost-capped tasks |
| Registry unavailable | Fail closed for governed production tasks |
| Invalid model response | Validate, reject/quarantine and record |
| Tenant context missing | Reject before candidate lookup |
| Human approval unavailable | Hold or block the controlled action |

## 22. Testing and verification

Required test layers:
1. Unit tests for constraint evaluation, ranking, pricing and budget arithmetic.
2. Contract tests for each provider adapter and registry integration.
3. Integration tests for tenant isolation, policy resolution and audit persistence.
4. Security tests for privilege escalation, secret leakage, injection and cross-tenant access.
5. Resilience tests for provider outage, timeout, rate limit and circuit breaker.
6. Regression tests for deterministic routing under pinned inputs/configuration.
7. Evaluation tests confirming candidates failing quality thresholds are excluded.
8. Cost tests covering estimates, actual usage, currency and budget boundaries.
9. Privacy tests verifying region, retention and data-minimisation enforcement.
10. Human workflow tests for high-impact tasks and approval failures.

Use synthetic or explicitly licensed datasets and fixtures. Any external dataset, SDK, model, code or benchmark must have documented rights for the intended use, including commercial use where applicable. Public availability alone is not permission.

## 23. Acceptance criteria

The capability is not accepted for production until all applicable criteria are evidenced:

- [ ] Every route is linked to an authenticated tenant, principal, Skill/agent and task profile.
- [ ] Hard constraints are applied before ranking and cannot be overridden by score.
- [ ] Only approved, active registry models can be selected.
- [ ] Evaluation evidence scope, freshness and thresholds are enforced.
- [ ] Risk and domain restrictions are enforced for all seven mobility domains.
- [ ] Cost estimates, actual usage and pricing snapshots are distinguishable.
- [ ] Request, tenant and organisation budgets are enforced under concurrency.
- [ ] Fallback candidates independently pass all mandatory constraints.
- [ ] Provider region cannot change without explicit policy approval.
- [ ] Model, adapter, prompt, policy and pricing versions are auditable.
- [ ] Tenant isolation tests pass for all routing and usage data.
- [ ] Secrets and sensitive payloads are absent from ordinary logs.
- [ ] No model can self-assign VERIFIED or HUMAN_APPROVED.
- [ ] High-impact workflows require configured human approval.
- [ ] Provider failure and registry failure behaviour is tested and fail-closed.
- [ ] Licence and provider processing rights are documented and approved.
- [ ] Monitoring, alerting, incident ownership and rollback are operational.
- [ ] Independent security review and production approval are recorded.

## 24. Rollout plan

**Phase A — Design:** approve task taxonomy, risk profiles, provider governance, objective profiles and data contracts.

**Phase B — Registry integration:** connect model registry and evaluation evidence; implement candidate eligibility and preview-only decisions.

**Phase C — Controlled execution:** implement provider adapters, budget guards, audit records and limited low-risk workloads.

**Phase D — Resilience and governance:** add fallback, circuit breakers, drift monitoring, privacy validation and human-approval integrations.

**Phase E — Domain expansion:** onboard mobility-domain task profiles only after domain-owner review, evidence thresholds and acceptance testing.

Each phase requires documented exit evidence. A written specification does not mean a phase has been implemented or passed.

## 25. Governance and ownership

Proposed accountable roles:
- AI Governance Owner: model policy, risk tiers and approval framework.
- Platform Engineering Owner: router, adapters, reliability and deployment.
- Security Owner: threat review, secrets, isolation and security testing.
- Privacy/Data Owner: processing purposes, minimisation, residency and retention.
- Finance/Commercial Owner: pricing sources, budgets and cost attribution.
- Domain Safety Owner: domain-specific thresholds and human oversight.
- Skill/Agent Owner: declared permissions, task profiles and operational outcomes.

Separate policy authoring, approval and activation where feasible. All exceptions must identify approver, reason, scope, compensating controls, expiry and review outcome.

## 26. Open decisions before implementation

The following require explicit architecture/product decisions:
- Initial approved provider list and provider contract evidence.
- Supported model modalities and task taxonomy for Phase 1.
- Currency and authoritative pricing-source policy.
- Default objective profile by task family.
- Evaluation freshness windows and minimum score thresholds.
- Data residency regions and permitted cross-border processing.
- Budget hierarchy and emergency suspension authority.
- Whether routing preview and execution are separate services.
- Retention period for decision and usage records.
- Domain-specific human approval and escalation owners.

## 27. Final status statement

This document defines a proposed AXIS routing, selection and cost-optimisation baseline. It is not evidence that routing services, provider adapters, budget enforcement, model evaluation integrations, monitoring, security controls or production operations have been implemented or independently validated. Production use remains conditional on implementation, testing, documented provider/data rights, security and privacy review, domain-owner approval and formal release authorisation.
