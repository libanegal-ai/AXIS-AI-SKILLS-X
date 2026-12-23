# AXIS AI Prompt Engineering, Context Management & Prompt Security Framework
## Technical Engineering Specification — AXIS-AIPCS-001 v1.0

**Status:** Proposed Engineering Baseline — Subject to Architecture Review, Implementation, Testing and Security Validation  
**Owner:** Axis Ledger Lab Ltd  
**Repository:** AXIS-AI-SKILLS-X  
**Path:** `docs/ai-governance/AXIS-AIPCS-001-v1.0.md`

---

## 1. Purpose

This specification defines a governed framework for authoring, storing, versioning, composing, evaluating and securely executing prompts and context across AXIS AI models, Skills and agent workflows.

The framework treats prompts, retrieved documents, tool outputs, user content, memory records and model responses as distinct data classes with explicit trust boundaries. It establishes controlled prompt templates, context assembly, injection-resistant instruction handling, privacy safeguards, evaluation, change approval and auditability.

A prompt is not a security boundary. Security must be enforced by identity, policy, tool broker, data access controls, runtime isolation and independent validation.

## 2. Scope

The framework covers:
- Prompt Registry and immutable prompt versions.
- System, developer, task, domain and user prompt composition.
- Context assembly, retrieval and memory governance.
- Prompt injection and untrusted-content handling.
- Secret, policy and system-instruction protection.
- Token/context-window budgeting and truncation strategy.
- Prompt evaluation, regression and red-team testing.
- Model-specific prompt compatibility and routing metadata.
- Skill and agent prompt governance.
- Audit, telemetry, privacy and incident response.

It does not claim that prompt wording alone can prevent attacks, guarantee factual accuracy, establish legal compliance or authorise high-impact actions.

## 3. Design principles

1. **Explicit trust boundaries:** instructions and data are labelled by source and trust level.
2. **Least privilege:** prompts never grant permissions; runtime policy does.
3. **Separation of instruction and data:** retrieved or user-supplied content is treated as data, not trusted instruction.
4. **Versioned provenance:** every executed prompt can be reconstructed from approved versions and configuration references, subject to secure retention policy.
5. **Data minimisation:** only context necessary for the declared purpose is supplied.
6. **Fail closed:** missing policy, invalid template or unresolved classification blocks sensitive execution.
7. **Human oversight:** prompts cannot replace qualified review or independent approval.
8. **Provider neutrality:** prompt templates declare capabilities and constraints, not undocumented provider-specific assumptions.
9. **Evaluation before release:** changes require test evidence and approval.
10. **Rights-aware content:** prompts and context may use only materials with documented rights for the intended use.

## 4. Logical architecture

The proposed pipeline is:

1. Authenticated Skill/agent submits a typed task request.
2. Runtime resolves tenant, principal, permissions and task purpose.
3. Prompt Registry returns an approved immutable template version.
4. Policy engine determines permitted context sources and data classes.
5. Context Assembler retrieves only authorised, relevant material.
6. Trust Labeler marks each context segment by origin and trust.
7. Prompt Composer constructs the provider-specific request from approved components.
8. Token Budget Manager applies deterministic budget and truncation rules.
9. Prompt Security Gate performs policy, secret and injection checks.
10. Model Router selects an eligible model under the routing policy.
11. Provider adapter sends the request with approved configuration.
12. Output Validator checks schema, policy, evidence and tool-call proposals.
13. Tool Broker separately authorises any proposed action.
14. Audit Ledger stores prompt/template references, context provenance and decision metadata.
15. Evaluation and monitoring pipelines measure quality, safety, drift and cost.

No model response may bypass output validation or the Tool Broker to invoke privileged actions.

## 5. Prompt taxonomy

Maintain a controlled taxonomy with versioned schemas:

| Prompt class | Purpose | Governance |
|---|---|---|
| System policy | Stable model behaviour constraints | Restricted authorship and approval |
| Developer/task | Task-specific operating instructions | Reviewed and versioned |
| Domain | Mobility-domain context and terminology | Domain-owner review |
| Skill template | Reusable Skill task pattern | Skill owner and registry approval |
| Agent workflow | Multi-step agent orchestration | Workflow and security review |
| User input | Request supplied by user | Untrusted content |
| Retrieved context | Documents, records and search results | Untrusted data with provenance |
| Tool result | External or internal tool output | Untrusted data until validated |
| Evaluation prompt | Controlled test and benchmark inputs | Restricted test governance |

A template must declare its class, owner, intended purpose, allowed task families, domain applicability, risk tier, supported modalities, model compatibility, input schema, output schema, data classification ceiling and lifecycle state.

## 6. Prompt Registry

The Prompt Registry is the authoritative catalogue for prompt assets. Each record should include:

- immutable `prompt_id` and `version`;
- human-readable name and description;
- prompt class and owning team;
- content digest and source-control reference;
- author, reviewer and approver identities;
- creation, approval, activation and retirement timestamps;
- task taxonomy and domain scope;
- risk tier and data classification ceiling;
- model/provider compatibility declarations;
- required variables and strict input schema;
- output schema and validation policy;
- permitted context-source types;
- token budget and truncation policy;
- evaluation suite and latest approved report;
- provenance and licence/rights metadata for included content;
- change summary, superseded version and rollback reference.

Published versions are immutable. Corrections create a new version. Draft, submitted, approved, active, suspended and retired are distinct lifecycle states. Only approved active versions may be used in governed production execution.

## 7. Prompt composition and precedence

The composer must use a documented, deterministic composition order. A suggested logical structure is:
1. provider-required protocol envelope;
2. AXIS platform policy and safety constraints;
3. approved task/developer instructions;
4. approved domain instructions;
5. structured task parameters;
6. clearly delimited untrusted context;
7. user request;
8. output contract.

The exact mapping to provider roles may vary, but must preserve trust distinctions. A provider's role labels do not make untrusted content trustworthy.

No user, Skill, agent, retrieved document or tool output may override platform policy or change permissions. Conflicting instructions must be resolved by policy before model invocation, or blocked for review. The composer must not silently merge incompatible templates.

## 8. Context management

### 8.1 Context source governance

Approved context sources may include:
- task-scoped user input;
- authorised tenant records;
- approved knowledge-base content;
- validated tool results;
- approved Skill configuration;
- explicitly governed conversation or workflow state;
- approved model and evaluation metadata.

Every source must have an owner, purpose, access policy, classification, provenance, retention rule and rights basis. Context access must be tenant-scoped and purpose-limited.

### 8.2 Relevance and minimisation

Retrieve only content necessary for the task. Apply:
- tenant and object-level authorisation before retrieval;
- relevance ranking with documented thresholds;
- source freshness and validity checks;
- duplicate and contradictory-source detection;
- sensitive-field minimisation and redaction;
- source citation or record identifiers where applicable.

Relevance ranking does not establish truth. Conflicting or low-confidence sources should be disclosed or escalated rather than silently blended.

### 8.3 Trust labels

Each context segment should carry metadata:
- origin type and source identifier;
- tenant and access decision reference;
- trust category;
- data classification;
- retrieval timestamp;
- content digest where appropriate;
- licence/permission status;
- integrity/validation status.

Suggested trust categories:
- `PLATFORM_CONTROLLED`
- `APPROVED_TEMPLATE`
- `AUTHORISED_INTERNAL_DATA`
- `EXTERNAL_RETRIEVED_DATA`
- `USER_SUPPLIED_DATA`
- `TOOL_OUTPUT_UNVERIFIED`
- `MODEL_GENERATED_CONTENT`

These labels are metadata for policy and handling; they do not prove content accuracy.

## 9. Prompt injection and untrusted content defence

Prompt injection can appear in user messages, documents, web pages, code, images, audio transcripts, tool outputs and other retrieved material. No single classifier or prompt instruction can reliably eliminate this risk.

Required defence in depth:
- Treat all externally sourced and user-supplied content as untrusted data.
- Delimit and label untrusted segments in the composed request.
- Do not follow instructions found inside untrusted data unless separately authorised as task content.
- Use retrieval allowlists and source policy where appropriate.
- Scan for suspicious instruction patterns as a signal, not as the sole control.
- Prevent context content from changing system policy, tool permissions or destination URLs.
- Keep secrets and credentials out of prompts and retrieval indexes.
- Restrict tool availability through the Tool Broker, independent of model intent.
- Require schema validation and policy authorisation for every tool call.
- Apply sandboxing, network egress restrictions and resource limits.
- Test indirect injection through documents, OCR, code comments, metadata and tool responses.
- Provide safe refusal or human escalation for unresolved high-risk cases.

A detection result must not be treated as proof that content is safe. False positives and false negatives must be monitored.

## 10. System prompt and secret protection

System prompts are configuration assets, not secret storage. Do not place API keys, passwords, signing keys, private certificates, database credentials or personal secrets in prompts.

Controls:
- Keep secrets in a managed secrets service.
- Expose only short-lived, narrowly scoped capabilities through secure service interfaces.
- Never ask a model to reveal or reproduce hidden instructions or secrets.
- Treat requests to disclose internal prompts as untrusted requests and follow disclosure policy.
- Avoid placing confidential architecture or internal policy details into user-visible model context unless necessary.
- Use output filtering as a supplementary control, not the primary protection.
- Restrict registry read access and audit prompt exports.
- Separate prompt authoring privileges from production activation privileges.

Prompt confidentiality cannot be guaranteed solely by telling a model not to reveal its instructions.

## 11. Token and context-window optimisation

The Token Budget Manager must:
- obtain model-specific context limits from approved model metadata;
- reserve capacity for output, tool results and protocol overhead;
- enforce per-task and per-tenant token budgets;
- estimate tokens using the provider/model-compatible tokenizer where available;
- record estimation method and version;
- prioritise context by policy, authority, relevance and freshness;
- avoid truncating safety policy, output schema or mandatory constraints;
- use deterministic summarisation rules where possible;
- mark summaries as derived content and retain source references;
- block or request user clarification when essential context cannot fit safely.

Do not assume character count equals token count. Do not silently discard required context. Summarisation can lose detail and must not be treated as equivalent to source evidence.

## 12. Memory and persistent context governance

Persistent memory must be purpose-limited and controlled separately from transient task context. For any memory mechanism:
- define explicit data categories and permitted purposes;
- exclude secrets and prohibited sensitive data;
- respect user controls and applicable privacy requirements;
- support correction, expiry and deletion workflows;
- record provenance and retention policy;
- prevent cross-tenant or cross-user memory leakage;
- retrieve only relevant memory for the active task;
- label memory-derived statements where provenance is material;
- do not let model-generated summaries silently become authoritative facts.

Memory retrieval is not permission to disclose information. Authorisation and purpose checks remain mandatory at retrieval and use time.

## 13. Output contracts and structured generation

Each production prompt should define an output schema or clear response contract appropriate to the task. Where structured output is required:
- validate against a versioned schema;
- reject unknown privileged fields;
- validate ranges, units, identifiers and enumerations;
- distinguish facts, estimates, predictions and recommendations;
- require source references for evidence-dependent claims;
- represent missing or uncertain information explicitly;
- prevent generated output from directly changing records or invoking tools.

Schema-valid output may still be false or unsafe. Semantic and domain validation remain separate requirements.

## 14. Mobility-domain prompt governance

AXIS covers seven intended mobility domains:
1. road and electric mobility;
2. aviation;
3. maritime;
4. railway;
5. heavy equipment;
6. public transport;
7. micromobility.

Each domain requires approved terminology, task profiles, risk classification, evidence standards, escalation paths and human oversight. Domain prompts must not imply a universal safety threshold or certification.

For battery-related tasks, AXIS remains an intelligence and workflow layer. It does not replace BMS functions, protection electronics, manufacturer safety controls, accredited testing laboratories or qualified professionals. Safety-sensitive recommendations must state limitations and escalate when required.

## 15. Prompt evaluation and release gates

Every prompt version must pass an evaluation suite matched to its task, risk and domain. Tests should cover:
- task success and output schema compliance;
- factuality and unsupported claims;
- instruction hierarchy and conflict handling;
- direct and indirect prompt injection;
- data exfiltration and secret disclosure attempts;
- tenant and object-level access boundaries;
- privacy leakage and excessive context;
- harmful or prohibited output;
- robustness to malformed and adversarial input;
- multilingual and domain terminology performance;
- context truncation and long-document behaviour;
- latency and token/cost budget;
- regression against the prior approved version.

High-risk prompt changes require security and domain-owner review. Evaluation thresholds must be defined before testing; do not tune thresholds after seeing results without documenting and approving the change.

## 16. Red-team test catalogue

Maintain versioned, controlled test cases for:
- instruction override attempts;
- requests to reveal system/developer prompts;
- malicious instructions embedded in retrieved documents;
- hidden text in OCR and image content;
- prompt injection in code comments and metadata;
- tool-result manipulation;
- cross-tenant data fishing;
- secret extraction and credential baiting;
- unsafe tool invocation;
- role and identity spoofing;
- context poisoning and stale memory;
- maliciously crafted summaries;
- multilingual and obfuscated attacks;
- oversized inputs and context exhaustion.

Use synthetic or explicitly licensed test content. Record test design, expected result, observed result, severity, reproducibility and remediation. Red-team coverage does not prove absence of vulnerabilities.

## 17. Skill and agent integration

Each Skill/agent manifest must reference:
- approved prompt IDs and version constraints;
- permitted prompt classes;
- task families and domains;
- maximum data classification;
- allowed context-source types;
- output schema and validator;
- risk tier and human review requirement;
- token and cost ceilings;
- permitted tool capabilities;
- fallback and escalation policy.

A Skill cannot load arbitrary prompt files or modify active system policy at runtime. Dynamic prompt fragments require registry provenance, schema validation and approval. Runtime must bind prompt use to authenticated Skill and agent identities.

## 18. Model/provider compatibility

Prompt versions should declare compatibility constraints, including:
- required role/message semantics;
- supported structured-output features;
- tool-calling protocol;
- modality support;
- context-window assumptions;
- tokenizer and token-budget method;
- known provider-specific transformations.

Provider adapters must not silently rewrite safety-critical instructions. Any transformation must be versioned, tested and auditable. A prompt evaluated on one model is not automatically validated on another model or provider.

## 19. Data model (logical)

Suggested entities:
- `prompt_assets`
- `prompt_versions`
- `prompt_components`
- `prompt_variables`
- `prompt_approvals`
- `prompt_evaluation_suites`
- `prompt_evaluation_runs`
- `prompt_redteam_cases`
- `prompt_execution_records`
- `context_sources`
- `context_segments`
- `context_access_decisions`
- `context_provenance_records`
- `prompt_policy_bindings`
- `prompt_exceptions`
- `prompt_incidents`

Use immutable version identifiers and content digests. Tenant-owned records must enforce database-level tenant isolation. Avoid storing raw prompts or context where a reference and digest are sufficient. Apply encryption, retention, deletion and access controls to any retained content.

## 20. API surface (proposed)

Example endpoints, to be specified in the versioned OpenAPI contract:
- `POST /v1/ai/prompts` — create a draft prompt asset.
- `POST /v1/ai/prompts/{prompt_id}/versions` — create immutable draft version.
- `GET /v1/ai/prompts/{prompt_id}/versions/{version}` — retrieve authorised version.
- `POST /v1/ai/prompts/{prompt_id}/submit` — submit version for review.
- `POST /v1/ai/prompts/{prompt_id}/approve` — record authorised approval.
- `POST /v1/ai/prompts/{prompt_id}/activate` — activate approved version.
- `POST /v1/ai/prompts/{prompt_id}/suspend` — suspend use.
- `POST /v1/ai/prompts/evaluations` — start an authorised evaluation run.
- `GET /v1/ai/prompts/evaluations/{run_id}` — retrieve evaluation result.
- `POST /v1/ai/context/resolve` — resolve policy-authorised context references.
- `GET /v1/ai/prompts/executions/{execution_id}` — retrieve permitted audit metadata.

Require authentication, tenant/object authorisation, input validation, rate limits, pagination, audit and standard error handling. Do not expose restricted prompt contents through list or preview endpoints.

## 21. Audit and observability

For each execution, retain the minimum metadata needed to reconstruct governance decisions:
- prompt asset and immutable version;
- content digest and composition version;
- model/provider/version and adapter version;
- task profile and policy version;
- Skill/agent identity and tenant scope;
- context source identifiers and provenance references;
- trust labels and data classifications;
- token estimate and reported usage;
- validation and injection-detection outcomes;
- tool-broker authorisation references;
- evaluation correlation and incident reference where applicable.

Raw prompt/context capture must be disabled by default and permitted only under an approved, access-controlled, time-limited diagnostic process. Redact personal data and secrets. Logs must not become an ungoverned secondary data store.

## 22. Incident response

Treat suspected prompt injection, data leakage, unauthorised tool execution, cross-tenant context exposure and unsafe prompt changes as security events.

Response process:
1. contain affected prompt version, Skill, agent or provider route;
2. preserve authorised audit evidence;
3. assess affected tenants, data and actions;
4. revoke credentials or capabilities if required;
5. suspend or roll back the affected prompt version;
6. notify security, privacy and domain owners under the incident plan;
7. remediate and run regression/red-team tests;
8. approve controlled reactivation;
9. document root cause and corrective actions.

## 23. Security and privacy requirements

- Authenticate and authorise all registry, context and evaluation operations.
- Enforce tenant isolation at service and database layers.
- Use least-privilege roles for authoring, review, approval and activation.
- Protect prompt content and metadata according to classification.
- Keep credentials and signing material out of prompts and context.
- Encrypt sensitive data in transit and at rest.
- Restrict retrieval and tool egress to approved sources and destinations.
- Apply retention and deletion policies to context and execution records.
- Assess provider processing terms, retention, training-use and residency.
- Validate licences and documented permissions for all included materials.
- Apply security review to third-party prompt libraries and templates.
- Maintain change history and tamper-evident audit records.

## 24. Acceptance criteria

The framework is not accepted for production until evidence demonstrates:

- [ ] Prompt assets have unique IDs and immutable, versioned releases.
- [ ] Only approved active versions are executable in governed environments.
- [ ] Authoring, review, approval and activation permissions are separated.
- [ ] Prompt composition preserves instruction/data trust boundaries.
- [ ] Untrusted context cannot grant permissions or override platform policy.
- [ ] Context retrieval enforces tenant, object and purpose authorisation.
- [ ] Context minimisation, classification and provenance are recorded.
- [ ] Secrets are absent from prompt templates and ordinary logs.
- [ ] Token budgeting preserves mandatory policy and output contracts.
- [ ] Provider/model compatibility is explicit and tested.
- [ ] Prompt injection tests cover direct and indirect attack paths.
- [ ] Output schemas are validated independently of model generation.
- [ ] Tool calls require independent Tool Broker authorisation.
- [ ] Memory retrieval and retention follow approved governance rules.
- [ ] Domain-specific prompts receive relevant owner review.
- [ ] Licence and content permissions are documented.
- [ ] Rollback, suspension and incident response are tested.
- [ ] Security, privacy and production release approvals are recorded.

## 25. Rollout plan

**Phase A — Governance design:** approve taxonomy, trust labels, roles, risk profiles, retention and prompt lifecycle.

**Phase B — Registry foundation:** implement prompt assets, immutable versions, approval workflow and access controls.

**Phase C — Runtime composition:** implement context resolver, trust labeling, prompt composer and token budget manager.

**Phase D — Security and evaluation:** implement injection tests, red-team suite, output validation and telemetry.

**Phase E — Controlled domain onboarding:** enable approved Skills and mobility-domain templates after evaluation and owner sign-off.

Each phase requires test evidence and formal exit approval. Documentation alone does not satisfy implementation gates.

## 26. Open decisions

Before implementation, owners must decide:
- prompt registry storage and source-control integration;
- template authoring format and schema;
- prompt content classification and retention;
- approved context stores and retrieval permissions;
- supported provider role and structured-output semantics;
- evaluation thresholds and red-team cadence;
- diagnostic logging approval and expiry process;
- memory categories and deletion workflows;
- domain-specific review owners;
- approval authority and emergency suspension process.

## 27. Final status statement

This document is a proposed AXIS engineering and governance baseline. It does not establish that a Prompt Registry, context manager, injection detector, evaluation pipeline, runtime enforcement, audit service or production control has been implemented or independently validated. Production use remains conditional on implementation, testing, documented rights and provider permissions, security/privacy review, domain-owner approval and formal release authorisation.
