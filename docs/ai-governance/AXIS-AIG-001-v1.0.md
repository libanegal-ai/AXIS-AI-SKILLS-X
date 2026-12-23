# AXIS AI Model Governance, Evaluation & Risk Management Framework

**Document ID:** AXIS-AIG-001  
**Version:** 1.0  
**Status:** Proposed Engineering and Governance Baseline — Subject to Review, Approval, Implementation and Validation  
**Applies to:** AXIS Universal Global Mobility Intelligence Infrastructure and AXIS AI Skills  
**Owner:** Axis Ledger Lab Ltd (proposed accountable owner; formal role assignment required)  
**Date:** 23 December 2026

---

## 1. Purpose

This framework defines proposed governance controls for selecting, registering, evaluating, approving, deploying, monitoring, changing and retiring AI models used by AXIS.

It applies across seven mobility domains:

1. Road and electric mobility.
2. Aviation.
3. Maritime.
4. Railway.
5. Heavy equipment.
6. Public transport.
7. Micromobility.

It covers internally developed, externally hosted, open-weight, fine-tuned, multimodal, classification, forecasting, retrieval, ranking and third-party API models.

This is a proposed control framework. Publication does not establish that controls have been implemented, models evaluated, legal requirements satisfied, or AXIS declared safe or production-ready.

## 2. Scope and governing principles

### 2.1 In scope

- Model discovery, procurement and provider due diligence.
- Model and model-version registration.
- Intended-use definition and prohibited-use controls.
- Data suitability, rights, provenance and processing review.
- Model evaluation, benchmarking and acceptance.
- Risk classification and approval authority.
- Prompt, system instruction, tool and configuration versioning.
- Deployment, monitoring, incident handling, rollback and retirement.
- Model use by AXIS services, agents, Skills and product interfaces.
- Human oversight, output evidence classification and traceability.
- Model-provider, subprocessor and supply-chain dependencies.

### 2.2 Out of scope

This framework does not certify a model, battery, vehicle, vessel, aircraft, railway system or other physical asset. It does not replace manufacturer controls, battery-management protections, safety interlocks, accredited testing, statutory inspections or qualified professional judgement. It does not itself establish compliance with any law, standard or regulator requirement. It does not authorise autonomous control of safety-critical physical systems.

### 2.3 Governing principles

1. **Purpose limitation:** every model must have a documented intended purpose and defined boundaries.
2. **Evidence before claims:** capability claims require reproducible evaluation evidence.
3. **Risk-proportionate governance:** review depth increases with potential harm and decision impact.
4. **Human accountability:** a model is not an accountable decision-maker.
5. **Least privilege:** models receive only the data, tools and permissions required for an approved task.
6. **Traceability:** model, data, prompt, configuration, tool and output versions must be traceable where technically feasible.
7. **Reproducibility:** evaluation datasets, methods, thresholds and results must be versioned and reviewable.
8. **Uncertainty disclosure:** material uncertainty, missing data and known limitations must be visible to users.
9. **Rights-respecting development:** no dataset, model, code, document or other material may be used unless its licence or documented permission clearly allows the intended use, including commercial use where relevant.
10. **Safe failure:** where evidence is inadequate or a safety boundary is reached, the system must abstain, block or escalate rather than invent certainty.

## 3. Governance structure and responsibilities

Formal role holders must be appointed before production use. The following are proposed functions and may be assigned through an approved responsibility matrix.

| Role | Proposed accountability |
|---|---|
| Executive accountable owner | Accepts organisational accountability and approves risk appetite. |
| AI Governance Lead | Maintains this framework, model register and governance workflow. |
| Model Owner | Defines intended use, limitations, performance requirements and lifecycle plan. |
| Model Risk Reviewer | Independently challenges risk classification, evaluation and residual risk. |
| Data Owner / Steward | Confirms data purpose, quality, provenance, retention and access conditions. |
| Security Lead | Reviews model, API, runtime, prompt-injection and supply-chain security. |
| Domain Safety Reviewer | Reviews domain-specific hazards and human oversight requirements. |
| Product Owner | Ensures user experience, disclosures, escalation and product controls. |
| Release Authority | Approves deployment only after required gates are evidenced. |
| Incident Lead | Coordinates investigation, containment, notification assessment and recovery. |

### 3.1 Separation of duties

For high and critical risk models, the Model Owner must not be the sole approver of risk classification, evaluation outcome or production release. Independent review must be documented.

### 3.2 Governance records

The governance repository should retain model register entries, model cards, intended-use statements, risk assessments, dataset and benchmark manifests, evaluation reports, security findings, provider and licence reviews, approval records, monitoring reports, incidents, rollback and retirement records. Access must follow the AXIS data-governance policy.

## 4. Model inventory and registry

Every model used in a non-trivial AXIS workflow must have a registry record before deployment. Experimental models must be marked experimental and isolated from production decision paths.

### 4.1 Minimum registry fields

Each record should include:

- Immutable model identifier, display name and model family.
- Provider, developer or responsible organisation.
- Exact model version, build or API revision where available.
- Model type and modality.
- Hosting and deployment location.
- Intended use and supported domains.
- Prohibited uses and safety boundaries.
- Model Owner and reviewers.
- Risk tier and rationale.
- Training or fine-tuning provenance, where disclosed.
- Evaluation dataset and report references.
- Licence, terms of service and usage restrictions.
- Data processing, retention and residency terms.
- External dependencies and subprocessors.
- Prompt, tool and configuration compatibility.
- Approved environment and deployment status.
- Approval date, review date and retirement status.

### 4.2 Registry lifecycle states

Proposed states: PROPOSED, UNDER_REVIEW, EXPERIMENTAL, EVALUATION, APPROVED_FOR_STAGING, APPROVED_FOR_PRODUCTION, RESTRICTED, SUSPENDED, DEPRECATED, RETIRED and REJECTED.

State transitions must be authorised and auditable. A model must not move to production solely because a provider labels it production-ready.

### 4.3 Version pinning

Production workloads should pin an exact model version or explicitly controlled provider revision. Floating aliases may be used only where change notification, compatibility evaluation, rollback and monitoring controls are demonstrably adequate. Unannounced provider changes are potential change events.

## 5. Model risk classification

Classification must consider both technical behaviour and the consequences of the workflow. A capable general model may still be high risk when connected to sensitive data, external tools or consequential decisions.

### 5.1 Proposed risk tiers

| Tier | Description | Examples | Minimum governance |
|---|---|---|---|
| R0 — Limited | Low-impact assistance with no consequential action. | Formatting, non-operational summaries. | Registry, basic quality and licence review. |
| R1 — Moderate | Operational support where errors are recoverable and independently checked. | Search assistance, routine categorisation. | R0 plus documented evaluation, access controls and monitoring. |
| R2 — High | Outputs may materially influence asset, financial, compliance, operational or safety decisions. | Battery condition estimates, maintenance prioritisation, compliance evidence preparation. | Independent risk review, domain validation, human approval, security testing and controlled release. |
| R3 — Critical | Potential for severe harm if relied upon or connected to safety-critical control or emergency response. | Direct physical control or safety-critical operational decisions. | Prohibited by default for autonomous AXIS action; separate formal safety engineering and explicit competent-authority approval required before any narrowly bounded use. |

### 5.2 Risk factors

Assess severity and reversibility of foreseeable harm; probability and detectability of error; autonomy and external-action capability; user reliance and decision criticality; data sensitivity and scale; malicious-input exposure; uncertainty and performance variability; domain variability; third-party dependency; and ability to intervene, stop, reverse or recover.

The highest applicable tier should govern unless an independent reviewer approves a documented rationale for another classification.

### 5.3 Prohibited default uses

Unless separately authorised through a documented safety case and applicable legal and regulatory review, AXIS models must not:

- Replace or override manufacturer battery-management or protection systems.
- Disable alarms, interlocks, protective limits or emergency mechanisms.
- Make final airworthiness, seaworthiness, railworthiness or roadworthiness determinations.
- Issue statutory certification, accredited test results or professional sign-off.
- Directly control safety-critical physical equipment.
- Make an unreviewed final release-to-service decision where qualified approval is required.
- Present an estimate, generated explanation or model score as a certified measurement.

## 6. Intended-use statement and model card

A model must have an approved model card before production use.

### 6.1 Required model card sections

1. Model identity and exact version.
2. Provider and deployment architecture.
3. Intended users and intended use.
4. Supported mobility domains and operating conditions.
5. Excluded users, contexts and use cases.
6. Input types, data requirements and quality assumptions.
7. Output types and decision boundaries.
8. Evaluation methodology and results.
9. Known limitations and failure modes.
10. Bias, fairness and accessibility considerations where relevant.
11. Security and privacy considerations.
12. Human oversight and escalation.
13. Monitoring indicators and thresholds.
14. Rollback and fallback model.
15. Licence and provider restrictions.
16. Approval status and review date.

A shared model requires separate domain-specific model cards where performance, hazards, input assumptions or permitted use differ materially. Approval for one domain does not automatically authorise use in another.

## 7. Data governance, provenance and rights

### 7.1 Data admission requirements

Before data is used, record its source and collection method; owner or rights holder; licence or written permission; permitted purposes including commercial use where relevant; attribution and share-alike obligations; sensitivity classification; quality and representativeness; retention and transfer restrictions; and whether it may be used for training, fine-tuning, retrieval, evaluation or inference.

Public accessibility is not permission. If rights or intended-use permissions are unclear, exclude the material until adequate written permission or licence evidence is obtained.

### 7.2 Provider data-processing review

Before sending AXIS data to an external model provider, assess prompt and output retention, provider training use, processing and storage locations, subprocessors, deletion mechanisms, confidentiality and security commitments, incident notification terms, and contractual restrictions.

Sensitive or restricted data must not be sent to an external provider until relevant security, privacy, contractual and data-owner approvals are recorded.

## 8. Evaluation and benchmarking lifecycle

Evaluation must be defined before testing begins. Thresholds must not be retrofitted merely to make a model appear to pass.

### 8.1 Evaluation stages

1. Document review: provider documentation, model card, licence, limitations and version.
2. Data review: rights, provenance, quality, representativeness and leakage.
3. Baseline testing: comparison with a documented baseline or existing workflow.
4. Task performance: task-specific quality and error analysis.
5. Robustness: input variation, missing data, noisy data and out-of-distribution inputs.
6. Calibration and uncertainty: whether confidence indicators correspond to observed reliability.
7. Safety and misuse: unsafe requests, prompt injection and tool misuse.
8. Domain review: competent assessment of domain validity and foreseeable hazards.
9. Operational evaluation: latency, availability, cost, rate limits and provider dependency.
10. Independent review: findings, exceptions and residual risks.
11. Release decision: approve, restrict, reject or request further evidence.

### 8.2 Evaluation dataset requirements

Each benchmark dataset must have a unique ID and version, documented provenance and permission, inclusion and exclusion criteria, target population and operating context, separation of training/tuning/holdout data where applicable, synthetic-versus-real data description, label and adjudication guidance, known gaps and limitations, and reproducible sampling instructions.

Do not use customer, partner or third-party data unless permissions and data-protection requirements allow it. Prefer synthetic or appropriately anonymised fixtures when adequate.

### 8.3 Evaluation dimensions

Evaluate, where relevant:

- Task accuracy and error rate.
- Precision, recall and class-specific performance.
- False-positive and false-negative consequences.
- Calibration and uncertainty quality.
- Hallucination and unsupported-claim rate.
- Completeness and consistency.
- Robustness to missing, corrupted and adversarial inputs.
- Out-of-distribution detection and abstention.
- Reproducibility and version stability.
- Latency, throughput and availability.
- Cost per task and peak-load cost.
- Fairness across relevant groups or contexts.
- Explainability and traceability appropriate to the use case.

A single aggregate score must not conceal a serious failure in a safety-relevant subgroup or operating condition.

### 8.4 Acceptance thresholds

The Model Owner and domain reviewer must set thresholds before evaluation. R2 and R3 use cases require independent review. Reports must state metric definition, threshold and rationale, observed result, confidence interval where appropriate, dataset size and coverage, failure examples and severity, reviewer decision and limitations.

If a meaningful threshold cannot be justified, the model must not be described as validated for that use.

## 9. Hallucination, uncertainty and calibration

### 9.1 Hallucination controls

For factual or technical workflows:

- Ground outputs in approved sources where feasible.
- Preserve source references and timestamps.
- Distinguish sourced facts from inference and generated explanation.
- Validate structured outputs against schemas.
- Check critical values against authoritative records or independent systems.
- Detect missing evidence and contradictory inputs.
- Require abstention when evidence is insufficient.
- Prevent generated text from silently becoming an authoritative system record.

### 9.2 Uncertainty representation

Self-reported model confidence must not be treated as calibrated probability unless independently evaluated for the specific task and population.

Where feasible, expose the estimate or prediction; uncertainty interval or defined confidence measure; input quality and missing-data warnings; model version; evidence and source coverage; and conditions under which the output should not be relied upon.

### 9.3 AXIS evidence classes

- INFORMATIONAL — descriptive information, not a verified conclusion.
- ESTIMATED — an estimate derived from available inputs.
- PREDICTIVE — a forecast or prediction with uncertainty.
- RECOMMENDATION — a suggested action requiring appropriate review.
- VERIFIED — independently checked against defined authoritative evidence by an authorised process.
- HUMAN_APPROVED — explicitly approved by an identified authorised human.
- BLOCKED — withheld because a policy, safety, evidence or permission condition was not met.

A model must never self-assign VERIFIED or HUMAN_APPROVED. These states require independent verification or an authenticated human approval event. A generated citation alone does not establish verification.

## 10. Bias, fairness and explainability

Where outputs may affect access, pricing, financing, insurance, employment, service prioritisation or other consequential outcomes, assess unjustified differences across relevant groups and operating contexts.

The assessment should identify relevant protected or vulnerable groups where legally and ethically appropriate; avoid collecting sensitive attributes without a lawful and approved basis; test subgroup performance where suitable data exists; review proxy variables and indirect discrimination; assess accessibility and language limitations; document trade-offs and remediation; and provide meaningful explanations appropriate to the decision.

If evidence is insufficient to assess a material fairness risk, record the limitation and restrict the affected use rather than claiming the model is fair.

## 11. AI security and red-team evaluation

Models and surrounding applications must be assessed as a complete system.

### 11.1 Threat scenarios

Test direct and indirect prompt injection; malicious content in documents, websites, messages, images and retrieved records; data exfiltration; cross-tenant disclosure; tool misuse; privilege escalation; secrets in logs or outputs; denial of service and cost amplification; compromised model/provider updates; unsafe generated code or configuration; and inadequate refusal or escalation behaviour.

### 11.2 Red-team requirements

For R2 and above, conduct documented adversarial testing before production approval and after material changes. Findings must include severity, reproducibility, affected versions, remediation owner and retest result. A model must not be approved solely because it passes a provider's generic safety benchmark.

### 11.3 Tool-use controls

Model-generated tool calls must pass an independent policy enforcement layer. The model must not grant itself permissions. High-impact or irreversible actions require explicit human approval, scoped authorisation, transaction limits and an auditable record.

## 12. Governance of AXIS Skills and agents

### 12.1 Skill-level model declaration

Each Skill using an AI model should declare permitted model families and versions; provider substitution rules; required capabilities; data categories sent to the model; required tools and permission scopes; risk tier and human-approval conditions; output schema and evidence class; fallback and abstention behaviour; and licence and provider dependencies.

A Skill must not silently switch to a materially different model or provider without controlled change review.

### 12.2 Agent permissions

Agent roles receive permissions through an external identity and policy system. Agent instructions do not grant authority. Permissions must be scoped to tenant, task, data and time period.

### 12.3 Multi-agent workflows

Record model and agent versions at each material stage; preserve provenance between input, intermediate and final results; prevent unverified output from becoming verified evidence; apply policy checks at every external-action boundary; detect loops and uncontrolled delegation; enforce aggregate cost, time and resource budgets; and provide a human stop and escalation path.

## 13. Prompt and configuration management

System prompts, templates, retrieval settings, safety instructions, tool schemas, model parameters and routing rules are controlled configuration.

Each material change requires a unique version and owner, description and rationale, linked change request, security and risk assessment, appropriate evaluation, approval record and rollback version.

Production prompts and configuration must not be edited informally in ways that bypass version control and release governance. Secrets must never be embedded in prompts.

## 14. Approval and deployment gates

### 14.1 Minimum production approval package

1. Complete registry record and model card.
2. Approved intended use and risk classification.
3. Rights, licence and provider review.
4. Data and privacy review.
5. Evaluation plan and reproducible results.
6. Domain review appropriate to risk.
7. Security and red-team report.
8. Human oversight and escalation design.
9. Monitoring and incident response plan.
10. Rollback and fallback plan.
11. Independent review where required.
12. Named Release Authority decision.

### 14.2 Deployment stages

Development / isolated experimentation; evaluation environment; staging / limited pilot; restricted production pilot; and general production approval.

Progression is conditional on documented gates. Successful technical deployment is not evidence of model suitability or safe use.

### 14.3 Release decisions

The Release Authority may approve within a defined scope, approve with time-bound conditions, restrict to a lower-risk use, require further evidence, or reject/suspend. Conditions require an owner, due date and consequence if unmet.

## 15. Monitoring and model drift

Monitoring must be designed before production deployment and proportionate to risk.

### 15.1 Monitoring dimensions

Where technically and legally appropriate, monitor input distribution and quality; output distribution and error signals; task performance using reviewed outcomes; calibration and uncertainty; hallucination and unsupported claims; abstention, block and escalation rates; safety and policy violations; approved fairness indicators; latency, availability and provider errors; token, compute and financial cost; model/provider version changes; user feedback; and human override and correction rates.

### 15.2 Drift response

Define thresholds and response owners for data drift, concept drift, performance degradation, calibration degradation, new failure modes, provider/version changes, and cost or latency anomalies.

Responses may include increased sampling, restricted scope, fallback, suspension, re-evaluation or rollback. Thresholds must be documented per model and use case rather than assumed universal.

### 15.3 Human review sampling

For consequential workflows, define a statistically and operationally justified human review plan. Samples must be selected and retained in accordance with data governance and privacy requirements.

## 16. Change, rollback and retirement

### 16.1 Material changes

New review is required when a change materially affects model version/provider, training or fine-tuning data, intended use or supported domain, prompt/tool permissions/agent orchestration, retrieval sources or evaluation data, hosting/residency/retention, performance or user reliance, or external-action capability.

### 16.2 Rollback

Each production model must have a documented rollback or safe-disable procedure. Consider compatibility of stored outputs, API contracts, workflow state and data schemas. If a safe prior version is unavailable, the service must fail closed or use an approved non-AI fallback.

### 16.3 Retirement

Retirement must address removal from routing and deployment; credential and provider-access revocation; preservation of required audit evidence; data deletion or retention obligations; dependent Skills, agents and services; user communication where required; and replacement-model review and approval.

## 17. Mobility-domain safety overlays

The common framework must be supplemented by domain-specific risk analysis.

| Domain | Key model-risk considerations | Required boundary |
|---|---|---|
| Road and electric mobility | Battery chemistry, temperature, state estimation, vehicle condition, charging and maintenance context. | Do not override BMS, manufacturer protection or qualified inspection. |
| Aviation | Safety assurance, configuration control, traceability and airworthiness context. | No autonomous safety-critical flight or airworthiness decision. |
| Maritime | Vessel configuration, environmental conditions, machinery and emergency context. | No replacement of statutory survey, certified systems or competent operator decisions. |
| Railway | Signalling separation, rolling stock, infrastructure and operational safety. | No direct control of signalling or safety-critical railway systems. |
| Heavy equipment | Variable duty cycles, loads, terrain, maintenance and operator safety. | No bypass of machine guards, interlocks or manufacturer controls. |
| Public transport | Fleet-wide impact, passenger safety, accessibility and service continuity. | Consequential operational changes require authorised human control. |
| Micromobility | Device quality, battery condition, charging and public-space exposure. | No unsupported safety certification or automatic release-to-service decision. |

These overlays are minimum considerations, not a complete domain safety case.

## 18. Incidents, complaints and escalation

A model-related incident includes a material safety concern, harmful output, unauthorised action, data disclosure, rights violation, unexplained performance degradation or provider compromise.

### 18.1 Initial response

1. Protect people and contain ongoing harm.
2. Disable or restrict the affected model, Skill or workflow where necessary.
3. Preserve relevant logs and evidence under access control.
4. Identify model, prompt, data, tool and configuration versions.
5. Assess affected tenants, users, assets and decisions.
6. Notify designated security, privacy, safety and governance roles.
7. Assess contractual and legal notification obligations.
8. Correct, validate and approve before restoration.
9. Record root cause and preventive actions.

### 18.2 Incident evidence

Record timestamps, correlation IDs, model version, request context, relevant data lineage, tool actions, policy decisions, reviewer actions and remediation. Avoid retaining unnecessary personal or confidential content.

## 19. Exceptions and risk acceptance

Exceptions must be written, scoped, time-limited and approved by the appropriate authority. They must identify the requirement, rationale, affected model/workflow/tenants, risk and consequences, compensating controls, monitoring and expiry, responsible owner and approver.

No exception may waive applicable law, contractual rights, manufacturer safety controls or mandatory professional approval. Critical-risk autonomous physical control is not authorised through a routine policy exception.

## 20. Records, audit and review

The AI Governance Lead should maintain a complete, searchable record of model lifecycle decisions. Records must be protected against unauthorised alteration and retained according to the approved retention schedule.

Review this framework at least annually and after material changes in technology, product scope, incidents, law, provider terms or risk appetite. Formal approval and effective date must be recorded before it is treated as an approved organisational policy.

## 21. Proposed acceptance criteria

- [ ] Named AI Governance Lead and accountable executive appointed.
- [ ] Model registry schema and access controls implemented.
- [ ] All production and pilot models inventoried.
- [ ] Model cards and intended-use statements completed.
- [ ] Risk-tier methodology and approval authority formally approved.
- [ ] Rights and provider data-processing reviews operational.
- [ ] Evaluation datasets have provenance and permission records.
- [ ] Reproducible evaluation reports exist for each model/use case.
- [ ] Thresholds are defined before evaluation and independently reviewed where required.
- [ ] Hallucination, uncertainty and abstention tests implemented.
- [ ] Domain safety overlays reviewed by competent personnel.
- [ ] Prompt-injection, tool-use and data-exfiltration tests completed.
- [ ] Skill and agent model dependencies declared and versioned.
- [ ] Production configuration and prompt changes controlled.
- [ ] Human approval and escalation paths tested.
- [ ] Monitoring, drift thresholds and incident runbooks operational.
- [ ] Rollback and safe-disable procedures tested.
- [ ] Exceptions and residual risks documented and approved.
- [ ] Release evidence retained and independently reviewable.

A checkbox is not evidence of completion. Each completed criterion must link to an implementation artefact, test result, review record or approval.

## 22. Required implementation artefacts

Proposed follow-on deliverables:

- Model registry data schema and API contract.
- Standard model card template.
- Model risk assessment template.
- Evaluation plan and results template.
- Dataset provenance and licence manifest.
- Red-team test catalogue.
- Model approval and release record.
- Model monitoring dashboard specification.
- Model incident runbook.
- Provider due-diligence questionnaire.
- Skill-to-model dependency manifest.
- Domain-specific safety review templates.

## 23. Status and limitations

This document establishes a proposed governance baseline only. It does not prove AXIS has a functioning model registry, evaluation pipeline, model monitoring, independent review function, provider agreement, approved model, certified safety process or production control.

No model should be represented as validated, certified, compliant, safe for a particular operational purpose or approved for production unless relevant evidence exists, is current and has been reviewed by authorised parties.

---

**End of document — AXIS-AIG-001 v1.0**
