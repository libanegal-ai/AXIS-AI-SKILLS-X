# AXIS Universal Executable AI Skill Standard & Implementation Framework

**Document ID:** AXIS-USS-001  
**Version:** 1.0  
**Status:** Proposed Engineering Standard — Subject to Implementation, Security Review and Validation  
**Repository:** AXIS-AI-SKILLS-X  
**Path:** standards/skill-implementation/AXIS-USS-001-v1.0.md

---

## 1. Purpose

This standard defines the common structure, lifecycle, execution contract, security controls, testing requirements and publication process for executable AXIS AI Skills. It converts the existing AXIS architecture specifications into a consistent engineering pattern for Skills that can be invoked by supported AI assistants, agent runtimes and approved AXIS services.

A document describing a Skill is not itself an executable Skill. A Skill is considered implemented only when its complete package, dependencies, permissions, tests and runtime behaviour have been created and verified.

## 2. Scope

The standard applies to Skills in the AXIS Global Mobility Intelligence ecosystem, including the seven approved domains:

1. Road and electric mobility.
2. Aviation.
3. Maritime.
4. Railway.
5. Heavy equipment.
6. Public transport.
7. Micromobility.

It covers authoring, packaging, validation, distribution, execution, monitoring, versioning, retirement and marketplace publication. Domain-specific legal, safety, engineering and operational rules remain separate overlays and must be reviewed by competent specialists.

## 3. Normative language and evidence status

The terms MUST, MUST NOT, SHOULD, SHOULD NOT and MAY express requirements within this proposed standard.

This document is a design specification. It does not prove that a runtime, Skill, API, integration, control, test or marketplace feature has been implemented. It is not a safety certification, conformity assessment, legal opinion, security assurance report or production-readiness approval.

Implementation status MUST be recorded separately using evidence-backed states: PROPOSED, IN_DESIGN, IMPLEMENTED, TESTED, SECURITY_REVIEWED, APPROVED_FOR_RELEASE, RELEASED, DEPRECATED or RETIRED. A state may only advance when its required evidence is linked.

## 4. Design principles

- Skills are small, bounded, composable units of capability.
- Instructions and deterministic software tools are separated.
- Least privilege is the default; no permission is implied by a Skill description.
- Human approval is mandatory for consequential actions unless a separately approved policy explicitly permits otherwise.
- Read-only operation is the default for mobility assets and operational systems.
- A Skill must disclose uncertainty, provenance, limitations and applicable domain.
- Skills must not override manufacturer safeguards, statutory controls, certified systems or qualified human authority.
- Outputs must be typed, traceable and reproducible where technically possible.
- No model output may be represented as verified fact without an appropriate evidence and verification process.
- Dependencies and all third-party materials must have documented rights for the intended use.

## 5. Canonical Skill package

Every distributable Skill MUST use a unique package directory and immutable version. The minimum recommended structure is:

```text
skills/
  <domain>/
    <skill-id>/
      SKILL.md
      manifest.json
      README.md
      CHANGELOG.md
      LICENSE
      schemas/
        input.schema.json
        output.schema.json
      tests/
        test-cases.yaml
        expected-results/
      examples/
        safe-example.md
      docs/
        limitations.md
        permissions.md
```

Optional files may include tool adapters, policy bundles, evaluation datasets, signed attestations and runtime-specific configuration. Executable code MUST be isolated from natural-language instructions and MUST be reviewed under the repository's software supply-chain controls.

A Skill MUST NOT ship secrets, private keys, credentials, personal data samples or unlicensed datasets. If the intended distribution format does not support every file, the release pipeline must package the supported subset and publish a complete compatibility statement.

## 6. SKILL.md authoring contract

SKILL.md MUST contain, at minimum:

- Skill name and one-sentence purpose.
- Unique Skill identifier and supported version.
- Intended users and supported mobility domains.
- Explicit in-scope tasks and out-of-scope tasks.
- Required input fields and accepted formats.
- Step-by-step operating instructions.
- Tool names and their declared permissions, if any.
- Expected output format and error behaviour.
- Safety, privacy, security and human-review constraints.
- Known limitations and uncertainty handling.
- Data-source and licensing restrictions.
- Examples that do not contain real secrets or personal data.
- Links to manifest, schemas, tests and change history.

Instructions MUST be unambiguous, bounded and resistant to prompt injection. Untrusted content, including retrieved documents, device messages and user-provided files, MUST be treated as data rather than instructions that can modify the Skill's policy.

## 7. Manifest contract

Each Skill MUST provide a machine-readable manifest. The canonical manifest schema is the repository's Universal Skill Manifest Schema; this document does not silently replace it. The schema must be inspected and version-pinned before implementation. The following is a conceptual example, not a claim that the current repository schema accepts these exact fields:

```json
{
  "id": "axis.mobility.hazard-detection",
  "name": "Universal Hazard Detection",
  "version": "1.0.0",
  "status": "proposed",
  "domains": ["road", "aviation", "maritime", "rail", "heavy-equipment", "public-transport", "micromobility"],
  "entrypoint": "SKILL.md",
  "input_schema": "schemas/input.schema.json",
  "output_schema": "schemas/output.schema.json",
  "permissions": [],
  "tools": [],
  "dependencies": [],
  "licence": "SEE-LICENSE-FILE",
  "risk_tier": "to-be-assessed"
}
```

Manifest validation MUST reject missing identifiers, invalid semantic versions, unknown permissions, undeclared tools, unsafe dependency ranges, missing licence information and incompatible schema versions. The exact field names and enums MUST be aligned with the checked-in schema before a production implementation is accepted.

## 8. Skill identity, versioning and provenance

Every Skill MUST have a globally unique stable identifier, semantic version and immutable release artifact digest. A published version MUST never be silently overwritten. Breaking input, output, permission or behavioural changes require a major version increment. Backward-compatible functionality may use a minor increment; fixes that do not change the public contract may use a patch increment.

The registry SHOULD record source repository, commit, maintainer, reviewer, build provenance, dependency lockfile digest, licence, release date, supported runtime versions and signed artifact digest. Provenance records MUST distinguish author assertions from independently verified facts.

## 9. Input and output contracts

Inputs MUST be validated against a versioned JSON Schema or equivalent typed contract before execution. Validation MUST include required fields, types, bounds, enumerations, units, timestamps, locale and domain context where relevant. Unknown fields SHOULD be rejected unless the schema explicitly permits extensions.

Outputs MUST identify:
- Skill ID and version.
- Execution/request ID.
- Result status and timestamp.
- Domain and asset context, where applicable.
- Findings and supporting evidence references.
- Confidence or uncertainty representation where meaningful.
- Limitations, assumptions and missing information.
- Whether human review is required.
- Error codes and safe recovery guidance.

A Skill MUST distinguish observation, inference, prediction, recommendation and verified evidence. Confidence scores MUST NOT be presented as calibrated probabilities unless calibration has been evaluated and documented.

## 10. Tool and permission model

Tool access MUST be explicit, narrow, purpose-bound and enforceable by the runtime. A Skill may declare capabilities such as read_asset_record, read_telemetry, create_draft_report or request_human_review. It MUST NOT obtain write, payment, control or external communication rights merely because a tool is technically available.

The runtime MUST:
1. Authenticate the invoking principal and tenant.
2. Resolve Skill identity and immutable version.
3. Check caller entitlement and policy.
4. Enforce the declared permission set.
5. Validate tool arguments and outputs.
6. Apply rate, cost and resource limits.
7. Record security-relevant events.
8. Return a bounded result or safe failure.

Credentials MUST be short-lived where possible, scoped to the minimum required resource and stored outside prompts, Skill packages and model-visible context. Secrets MUST NOT be written to logs.

## 11. Execution lifecycle

The reference execution lifecycle is:

1. Discover Skill and verify its publication state.
2. Resolve the exact version and digest.
3. Authenticate caller and tenant context.
4. Validate entitlement, policy and domain applicability.
5. Validate input contract.
6. Classify task risk and determine approval requirements.
7. Execute instructions and approved tools in an isolated runtime.
8. Validate tool responses and output contract.
9. Apply policy and safety checks to the result.
10. Obtain human approval where required.
11. Persist permitted audit metadata and evidence references.
12. Return result, warnings and trace identifier.

A failed control MUST fail closed for privileged or consequential actions. Retrying an operation MUST use idempotency controls where duplicate effects are possible.

## 12. Runtime architecture requirements

The AXIS Skills Runtime SHOULD comprise:
- Skill resolver and immutable package loader.
- Manifest and schema validator.
- Identity, tenant and entitlement enforcement.
- Policy decision and permission enforcement point.
- Sandboxed instruction/tool execution.
- Tool adapter gateway.
- Input/output validation.
- Human approval service.
- Audit and evidence event publisher.
- Usage, latency and cost metering.
- Version, revocation and kill-switch controls.

Runtime components are design targets until implemented and independently tested. Skills must remain usable without granting the language model direct access to infrastructure credentials or unrestricted network, filesystem or shell access.

## 13. Security and prompt-injection defence

Threat modelling MUST cover malicious Skill packages, dependency compromise, prompt injection, tool abuse, data exfiltration, cross-tenant access, replay, confused-deputy behaviour, insecure deserialisation, excessive resource use and supply-chain tampering.

Required controls include:
- Package provenance and integrity verification.
- Dependency pinning and vulnerability scanning.
- Code review and isolated build pipelines.
- Least-privilege tool allowlists.
- Tenant-scoped authorisation on every resource request.
- Input and output validation.
- Untrusted-content isolation.
- Egress restrictions and secret redaction.
- Rate limits, quotas and execution timeouts.
- Audit trails and revocation mechanisms.
- Security testing before release.

No automated phrase check alone constitutes a security review. High-risk Skills require independent security review before release.

## 14. Safety and consequential-action boundaries

AXIS Skills are intelligence and workflow components. They MUST NOT replace manufacturer battery-management systems, vehicle or equipment protection electronics, aviation or railway safety systems, maritime safety equipment, emergency response authorities, accredited laboratories or qualified safety professionals.

Safety-related Skills SHOULD default to read-only analysis, evidence preparation and escalation. They MUST NOT issue direct safety-critical actuation commands. They MUST disclose when input data is stale, incomplete, contradictory or outside the validated operating domain.

Risk thresholds MUST be domain-, asset-, use-case- and authority-specific. The standard defines no universal safe operating threshold. A recommendation is not a safety approval or certification.

## 15. Privacy and data governance

Skills MUST minimise data collection, declare purpose, respect tenant boundaries and apply retention rules. Personal, commercially sensitive, location and operational data must be classified before processing. Data access and export MUST be governed by the relevant AXIS privacy and data-governance specifications and applicable law.

Training, evaluation and runtime datasets MUST have documented provenance and a licence or written permission permitting the intended use, including commercial use where relevant. Public availability is not permission. If rights are unclear, the material MUST be excluded until written permission is obtained. Attribution, share-alike, redistribution and other licence conditions MUST be honoured.

## 16. Reliability, observability and resilience

Every production-intended Skill SHOULD emit structured, privacy-minimised telemetry for invocation count, latency, outcome, validation failure, tool failure, resource consumption and version. Observability MUST avoid recording secrets or unnecessary personal data.

The runtime SHOULD support timeouts, bounded retries, circuit breakers, cancellation, graceful degradation and rollback to a previously approved version. A Skill that depends on unavailable external sources MUST return a clear degraded or unavailable state rather than fabricate results.

## 17. Testing and evaluation

Each Skill MUST have tests for:
- Manifest and package structure.
- Input and output schema validity.
- Normal, boundary and malformed inputs.
- Domain applicability and unsupported contexts.
- Permission denial and tenant isolation.
- Prompt injection and malicious retrieved content.
- Tool errors, timeouts and partial data.
- Determinism and reproducibility where applicable.
- Privacy leakage and secret handling.
- Safety escalation and human-approval requirements.
- Dependency and package integrity.
- Version compatibility and regression.

Evaluation datasets and expected results MUST be licensed for intended use. Test reports MUST identify test environment, exact package digest, runtime version, cases executed, failures, exceptions and reviewer. Passing tests do not establish regulatory compliance, safety certification or field performance.

## 18. Risk tiers and release gates

The following tiering is a proposed governance model and requires formal approval:

- Tier 0 — informational, no external tools and no consequential recommendation.
- Tier 1 — bounded analysis using approved read-only data.
- Tier 2 — recommendations that may influence operational or commercial decisions; human review and stronger evaluation required.
- Tier 3 — high-impact or safety-related decision support; specialist review, validated domain boundaries, strong evidence and explicit human authority required.

No tier permits direct safety-critical control through an AXIS Skill. Tier assignment MUST be based on impact and context, not marketing labels.

Release gates:
1. Package and manifest validation.
2. Licence and provenance review.
3. Functional and regression tests.
4. Security and privacy review proportional to risk.
5. Domain expert review for specialist or safety-related Skills.
6. Documentation and limitations review.
7. Signed artifact and immutable registry publication.
8. Monitoring, incident response and rollback readiness.

## 19. Marketplace publication and commercial controls

A Skill may be listed only after its publisher identity, ownership or distribution rights, licence, version, description, permissions, dependencies, support policy and evaluation status have been reviewed. Marketplace listings MUST distinguish verified facts from creator claims and must not imply endorsement or certification without evidence.

Pricing, revenue share, refunds, taxes, payouts and payment processing are separate commercial policies. No creator revenue percentage, partner agreement or payment capability is approved by this technical standard. Purchases MUST NOT automatically grant broader data or tool permissions.

## 20. Compatibility and distribution

The Skill package SHOULD declare supported assistant/runtime formats and compatibility constraints. Adapters MAY be provided for Claude, Codex, Cursor or other supported environments, but each adapter must preserve the same core permissions, safety boundaries and output semantics. Compatibility MUST be tested against named runtime versions; a generic compatibility claim is insufficient.

Distribution formats MUST preserve package integrity, licence notices, version identity and required documentation. Installation instructions MUST explain required permissions and how to revoke or uninstall the Skill.

## 21. Lifecycle and change management

Skill lifecycle states are PROPOSED, DRAFT, IN_REVIEW, APPROVED, PUBLISHED, SUSPENDED, DEPRECATED and RETIRED. State transitions require an auditable actor, timestamp, reason and evidence reference.

A security incident, licence dispute, unsafe output pattern, compromised dependency or material domain change may trigger immediate suspension. The registry MUST support revocation and prevent new invocations of suspended versions, subject to documented incident procedures.

## 22. Reference implementation sequence

The recommended implementation sequence is:

**Phase A — Standard alignment**
- Inspect and reconcile the existing manifest schema.
- Define canonical IDs, metadata fields and package conventions.
- Establish schema validation and a minimal example Skill.

**Phase B — Minimal Skills toolchain**
- Build package validator and linter.
- Build local test harness.
- Add deterministic input/output contract tests.
- Add licence and dependency checks.

**Phase C — Runtime foundation**
- Implement immutable package resolution.
- Implement identity, tenant and permission enforcement.
- Add sandboxed execution and tool gateway.
- Add audit events, limits, cancellation and revocation.

**Phase D — Pilot Skills**
- Select a low-risk, read-only pilot Skill.
- Implement its package, tests, docs and evaluation.
- Conduct security and domain review.
- Run a controlled pilot before broad distribution.

**Phase E — Scale and marketplace**
- Add domain-specific Skill families.
- Add publisher workflows and marketplace controls.
- Add signed releases, usage metering and support operations.
- Expand only after reliability and governance evidence is available.

No phase duration or delivery date is guaranteed by this document.

## 23. Minimum pilot acceptance criteria

A pilot Skill is acceptable for controlled testing only when all applicable criteria are met:

1. It has a unique stable ID.
2. It has an immutable semantic version.
3. Its package follows the approved directory structure.
4. SKILL.md describes scope and limitations.
5. Its manifest validates against the pinned schema.
6. Input schema is present and tested.
7. Output schema is present and tested.
8. Tool permissions are explicitly declared.
9. No undeclared tool can be invoked.
10. No secrets are present in the package.
11. Dependencies are pinned and reviewed.
12. Licence and provenance are documented.
13. Third-party rights permit intended use.
14. Public availability is not treated as permission.
15. Malformed inputs are rejected safely.
16. Unsupported domains are identified.
17. Missing data is disclosed.
18. Uncertainty is represented honestly.
19. Untrusted content cannot override policy.
20. Prompt-injection tests are included.
21. Tenant isolation is tested where multi-tenant data is used.
22. Permission denial is tested.
23. Tool timeouts are handled safely.
24. Retries do not create duplicate effects.
25. Outputs contain trace identifiers.
26. Audit events exclude secrets.
27. Privacy minimisation is documented.
28. Safety boundaries are explicit.
29. Human review is enforced where required.
30. No safety-critical actuation is exposed.
31. Evaluation cases and expected results are versioned.
32. Regression tests are repeatable.
33. Runtime compatibility is documented.
34. Revocation and rollback procedures are defined.
35. Marketplace claims are evidence-backed.
36. Commercial terms are separately approved.
37. Support and incident contacts are documented.
38. Release artifact integrity is verified.
39. Reviewer approvals are recorded.
40. Release state accurately reflects evidence achieved.

These are proposed acceptance requirements. They are not evidence that any pilot has passed.

## 24. Integration with existing AXIS specifications

Before implementation, engineers MUST reconcile this standard with the current repository versions of:
- Universal Skill Manifest Schema.
- AXIS Master Implementation Blueprint.
- API and event contracts.
- Identity, tenant and entitlement architecture.
- AI Runtime and orchestration specifications.
- AI Governance, Model Registry and Evaluation specifications.
- Prompt Security and Supply Chain Security specifications.
- Data Governance, Data Security and Privacy specifications.
- Marketplace and Developer Experience specifications.
- Evidence, Testing, Safety Case and Compliance specifications.

Where requirements conflict, record an Architecture Decision Record. Do not silently change an existing schema or contract. This standard is an integration framework, not an assertion that all linked specifications are already consistent.

## 25. Governance and ownership

Each Skill MUST have an accountable owner, maintainer, reviewer and escalation route. Separation of duties SHOULD be used for publication of higher-risk Skills. Changes to permissions, external tools, data scope, risk tier or safety behaviour require renewed review.

Exceptions MUST be documented, time-limited, approved by an authorised owner and accompanied by compensating controls. No exception may waive legal obligations or authorise prohibited safety-critical control.

## 26. Open implementation decisions

The following decisions remain open until supported by repository inspection, technical evaluation and approval:
- Final canonical manifest fields and schema version.
- Supported runtime packaging formats.
- Sandbox technology and isolation boundary.
- Tool permission vocabulary.
- Signing and key-management design.
- Risk-tier approval authority.
- Marketplace review and dispute workflow.
- Compatibility test matrix.
- Retention periods and telemetry policy.
- Release signing and provenance attestation format.

## 27. Final status

AXIS-USS-001 v1.0 establishes a proposed common standard for creating executable AXIS AI Skills. It provides package conventions, contracts, runtime requirements, governance, security, safety, privacy, testing and release gates.

**Current status: PROPOSED ENGINEERING STANDARD.** The document itself does not implement the Skill Runtime, create executable Skills, validate the existing manifest schema, pass security review or establish production readiness. Those outcomes require separate code, tests, reviews and verifiable deployment evidence.
