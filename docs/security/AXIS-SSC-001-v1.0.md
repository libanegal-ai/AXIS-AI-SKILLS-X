# AXIS Software Supply Chain Security & SBOM Framework

**Document ID:** AXIS-SSC-001  
**Version:** 1.0  
**Status:** Proposed Engineering Baseline — Subject to Implementation, Testing and Independent Review  
**Repository:** AXIS-AI-SKILLS-X  
**Applies to:** AXIS Universal Global Mobility Intelligence Infrastructure and its linked Skills ecosystem  
**Owner:** To be formally assigned  
**Effective date:** Upon formal approval

---

## 1. Purpose

This framework defines the proposed controls for identifying, evaluating, approving, recording, monitoring and removing software components used to build, test, package, deploy and operate AXIS.

It establishes a traceable software supply-chain process covering:

- First-party source code and build artefacts.
- Open-source and commercial dependencies.
- Runtime, build-time and development tools.
- Container base images and operating-system packages.
- AI models, model-serving components, agent frameworks and Skills.
- APIs, SDKs, plugins and external integrations.
- Generated code, datasets and other machine-readable assets.
- Software Bill of Materials (SBOM), provenance and vulnerability records.

The framework is intended to reduce risks from vulnerable, malicious, counterfeit, abandoned, compromised, incompatible or improperly licensed components.

This document is a proposed control baseline. It does not establish that any control, scanner, SBOM generator, signing service or review process is currently deployed or effective.

## 2. Scope and safety boundary

The framework applies across development, CI/CD, testing, staging, production and distribution workflows for the seven AXIS mobility domains:

1. Road and electric mobility.
2. Aviation.
3. Maritime.
4. Railway.
5. Heavy equipment.
6. Public transport.
7. Micromobility.

It applies to the master platform and the linked AXIS Skills catalogue. A Skill is treated as a software supply-chain item where it contains or references executable code, instructions, tools, dependencies, models, data or external services.

AXIS is an intelligence and workflow layer. It does not replace manufacturer safety systems, battery-management systems, protection electronics, certified inspection or testing processes, or qualified human decision-makers.

No supply-chain status, SBOM record or automated scan is a safety certification.

## 3. Normative language and evidence discipline

The words **MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT** and **MAY** express requirement strength within this proposed framework.

Every control record must distinguish:

- **Proposed:** documented but not implemented or evidenced.
- **Implemented:** deployed in a defined environment with implementation evidence.
- **Tested:** evaluated against defined test cases with retained results.
- **Verified:** independently or otherwise appropriately reviewed against stated acceptance criteria.
- **Exception:** formally approved deviation with scope, owner, rationale, expiry and compensating controls.

A policy statement, configuration example, planned workflow or generated SBOM is not by itself proof that the corresponding control is effective.

## 4. Governance and responsibilities

The following roles are proposed and must be assigned to named accountable people or teams before operational use.

| Role | Core responsibility |
|---|---|
| Engineering owner | Maintains component inventory and technical integration |
| Security owner | Defines security review and vulnerability acceptance criteria |
| Open-source/licensing reviewer | Reviews licence obligations and usage permissions |
| Data owner | Reviews datasets, model data and data provenance |
| Product/domain owner | Assesses operational and domain-specific impact |
| Release authority | Approves release eligibility and exceptions |
| Independent reviewer | Reviews high-impact or conflicted decisions |

One person may hold multiple roles in an early project, but high-risk approvals SHOULD have independent review. A contributor MUST NOT be the sole approver of their own high-risk exception or release.

## 5. Component inventory and identity

Every externally sourced or internally produced component MUST have a traceable inventory record before inclusion in a release candidate.

Minimum component fields:

- Stable component identifier.
- Component name and description.
- Supplier, publisher or originating repository.
- Exact version, tag or immutable revision.
- Package URL (PURL), where applicable.
- Source URL and retrieval date.
- Cryptographic digest for downloaded artefacts, where technically applicable.
- Component type and lifecycle status.
- Direct or transitive dependency relationship.
- Intended product, service, Skill and deployment environment.
- Maintainer and support status.
- Licence identifier and evidence location.
- Security review status and known vulnerability references.
- Approval record, reviewer and date.
- Replacement or removal plan where relevant.

Mutable references such as floating tags or unpinned versions SHOULD NOT be used for release builds. Where immutable pinning is not technically possible, the exception and compensating verification MUST be documented.

## 6. Source and provenance requirements

For each component, AXIS SHOULD retain sufficient evidence to answer:

1. Who created or published it?
2. Where was it obtained?
3. Which exact version or revision was used?
4. Has the artefact changed since retrieval?
5. What licence or written permission governs its use?
6. What dependencies and build processes produced it?
7. Which AXIS releases contain it?

Preferred evidence includes signed release metadata, verified source repositories, checksums, attestations, supplier documentation and reproducible build records where feasible.

A public URL, public repository or downloadable package MUST NOT be treated as permission for commercial use.

If the intended use is not clearly permitted by the licence or documented authorisation, the component MUST be excluded until the rights position is resolved in writing. Attribution, notice preservation, source disclosure, copyleft, patent, redistribution and share-alike obligations MUST be assessed where applicable.

## 7. Licence and usage approval

Before approval, the reviewer MUST assess:

- Whether the licence is identifiable and authentic.
- Whether the intended AXIS use is permitted, including commercial use where relevant.
- Whether modification, hosting, redistribution and sublicensing are permitted where needed.
- Attribution, copyright notice and notice-file obligations.
- Source-code disclosure or reciprocal licensing obligations.
- Patent grants, termination clauses and restrictions.
- Dataset, model-weight, API and content-specific terms.
- Third-party marks, branding and usage restrictions.
- Conflicts between direct and transitive dependency obligations.

An unknown, missing, conflicting or incompatible licence is a blocking issue until resolved. Legal interpretation beyond the reviewer's competence MUST be escalated to qualified counsel.

Approval records MUST identify the exact component version and intended use; approval of one version or use does not automatically approve another.

## 8. Vulnerability and malicious-package management

Components SHOULD be assessed using suitable sources and tools for:

- Known vulnerabilities and security advisories.
- Exploited-vulnerability intelligence where available.
- Package typosquatting and namespace confusion.
- Malicious install scripts and unexpected network behaviour.
- Dependency confusion and compromised maintainer accounts.
- Abandoned or unsupported packages.
- Suspicious release changes and unexpected binary content.
- Secrets accidentally embedded in source or artefacts.

Each finding MUST record the affected component and version, source of the finding, severity methodology, exploitability assessment, AXIS exposure, owner, remediation decision and closure evidence.

Severity alone MUST NOT determine acceptance. Exposure, reachability, privilege, exploit maturity, deployment context and operational impact SHOULD inform prioritisation.

Critical or actively exploited vulnerabilities SHOULD block release until remediated or until a documented emergency exception is approved by the designated security and release authorities. Exceptions MUST be time-limited and include compensating controls and a remediation deadline.

## 9. SBOM requirements

AXIS SHOULD generate a machine-readable SBOM for each releasable software artefact and retain it alongside the corresponding release evidence.

Supported formats SHOULD include:

- SPDX, using a supported current specification version.
- CycloneDX, using a supported current specification version.

The selected format and version MUST be recorded for each SBOM. The SBOM SHOULD include, where supported:

- Supplier and component name.
- Component version.
- Unique identifiers and PURL.
- Licence information and declared licence evidence.
- Dependency relationships.
- File or package hashes where available.
- External references and source information.
- Build and generation metadata.
- Known vulnerability references where supported by the chosen workflow.

An SBOM MUST accurately describe its scope. A source-only SBOM MUST NOT be represented as a complete runtime or container inventory. Missing, unresolved or opaque components MUST be explicitly identified.

SBOMs SHOULD be generated from the actual release build inputs and artefacts, not solely from a manually maintained list. Generation failures or material coverage gaps MUST be visible release-gate results.

## 10. Build integrity and provenance

Release builds SHOULD run in controlled CI environments with:

- Reviewed and version-controlled build definitions.
- Pinned actions, tools and dependencies where feasible.
- Least-privilege job permissions.
- Protected release credentials.
- Isolation between untrusted pull requests and privileged release jobs.
- Restricted and logged access to signing keys.
- Recorded source revision and build parameters.
- Retained build logs and artefact digests.
- Provenance attestations where supported.

Build provenance SHOULD connect source revision, build workflow, builder identity, dependencies and output artefact digest.

Signing keys MUST NOT be exposed to untrusted code or ordinary application runtime processes. Private signing material SHOULD be held in an appropriately controlled secret-management or signing service.

A signature confirms integrity and origin relative to the signing process; it does not prove that the software is safe, correct or free of vulnerabilities.

## 11. Containers and operating-system dependencies

Container images and operating-system packages MUST be included in component inventory and vulnerability review.

Proposed controls:

- Use trusted, documented base-image sources.
- Pin images by immutable digest for release builds.
- Prefer minimal images appropriate to the workload.
- Scan images and package inventories before release.
- Avoid running processes as root unless justified.
- Remove build tools and unnecessary packages from runtime images.
- Rebuild images when critical base-image updates are required.
- Retain image digests and associated SBOMs.
- Define image refresh and end-of-support procedures.

Exceptions MUST identify the image digest, exposure, reason, compensating controls and expiry.

## 12. AI models, agents, Skills and data assets

AI-specific supply-chain items require additional provenance and usage review.

For each model or model-derived asset, record where applicable:

- Publisher, model name and immutable version or revision.
- Model card or technical documentation source.
- Model-weight and code licence.
- Permitted commercial and deployment uses.
- Training or fine-tuning data provenance disclosures available to AXIS.
- Known restrictions, safety limitations and usage conditions.
- Integrity digest and retrieval record.
- Evaluation status and intended use boundary.

For each AXIS Skill, record:

- Skill ID, version and maintainer.
- Source repository and immutable revision.
- Manifest and interface version.
- Declared tools, permissions and network access.
- Runtime and dependency requirements.
- Licence and third-party notices.
- Data inputs and outputs.
- Risk classification and human-approval requirements.
- Security and compatibility test evidence.
- Release and deprecation status.

Skills MUST NOT receive broader permissions than their documented purpose requires. Untrusted Skill code or content MUST be treated as untrusted input and isolated according to the runtime threat model.

Datasets, documentation, model inputs and other content MUST have documented provenance and permission for the intended use. Public availability is not permission. Items with unclear rights MUST be excluded pending written authorisation.

## 13. CI/CD integration and release gates

The proposed pipeline SHOULD perform the following stages:

1. Resolve and validate dependency versions.
2. Check manifest and component inventory completeness.
3. Evaluate licences and policy restrictions.
4. Scan source code and dependencies for vulnerabilities.
5. Detect exposed secrets.
6. Scan container and packaged artefacts.
7. Generate SBOMs.
8. Validate build provenance and artefact digests.
9. Run relevant tests and policy checks.
10. Publish evidence and evaluate release gates.

A release MUST be blocked when a mandatory gate fails, evidence is missing for a critical requirement, or an unresolved licence restriction prohibits the intended use.

A release exception MUST be explicit, scoped, approved, time-limited and auditable. It MUST NOT silently convert a failed control into a passed control.

## 14. Continuous monitoring and remediation

After release, AXIS SHOULD monitor supported vulnerability advisories, supplier notices, dependency end-of-life announcements and licence changes.

When a material issue is identified:

1. Identify affected component versions and releases.
2. Assess exposure and operational impact.
3. Assign a responsible owner and priority.
4. Decide whether to patch, upgrade, isolate, disable or remove.
5. Test compatibility and regression risk.
6. Approve and deploy the remediation through controlled release procedures.
7. Verify the deployed version and retain evidence.
8. Update inventory, SBOM and risk records.

Where an issue may affect a safety-relevant workflow, the relevant domain owner and qualified human reviewers MUST assess operational consequences. AXIS MUST NOT autonomously override manufacturer protections or certified procedures.

## 15. Exceptions and emergency response

Every exception MUST include:

- Unique exception ID.
- Affected component, version and release.
- Requirement being waived.
- Business and technical rationale.
- Security, privacy, licensing and operational impact.
- Compensating controls.
- Named accountable owner and approvers.
- Start date, expiry date and remediation plan.
- Evidence and review history.

Emergency changes SHOULD be limited to the minimum necessary scope. They MUST be logged, reviewed after implementation and followed by a retrospective decision record. Emergency handling does not waive legal or licensing obligations.

## 16. Records, retention and auditability

The project SHOULD retain, subject to applicable retention and privacy requirements:

- Component inventory snapshots.
- Licence approvals and permission documents.
- SBOMs and their generation metadata.
- Vulnerability scan results and remediation records.
- Build logs, artefact digests and provenance attestations.
- Release-gate outcomes and exception approvals.
- Supplier and maintainer communications relevant to risk.
- Security incidents and post-incident reviews.

Records MUST be access-controlled and protected against unauthorised alteration. Retention periods and deletion rules require formal approval under the AXIS data-governance policy.

## 17. Proposed acceptance criteria

This framework is not operationally accepted until evidence demonstrates that:

- A component inventory exists for an identified release scope.
- Direct and transitive dependencies can be traced to versions.
- Licence and permission review is completed for included third-party items.
- Unclear or incompatible rights lead to exclusion or an approved resolution.
- SBOMs are generated for defined release artefacts and validated for scope.
- Vulnerability findings are triaged and tracked to closure or approved exception.
- Build provenance and artefact integrity evidence are retained.
- Skills and AI assets have documented source, permissions and risk boundaries.
- CI/CD gates enforce the approved policy.
- Release and emergency exceptions are auditable.
- Independent review has assessed high-impact controls.
- Operational owners and review cadence are formally assigned.

No criterion is considered passed merely because it is written in this document.

## 18. Metrics

Potential measures include:

- Percentage of release artefacts with validated SBOMs.
- Percentage of components with identified versions and provenance.
- Percentage of components with reviewed licence status.
- Number of components with unknown or unresolved licensing.
- Vulnerability remediation time by severity and exploitability.
- Number and age of overdue exceptions.
- Percentage of release builds with provenance evidence.
- Percentage of Skills with complete permission and dependency declarations.
- Number of unsupported or end-of-life components in active releases.

Metrics MUST state their denominator, scope, collection method and reporting period. They MUST NOT be presented as assurance without validated source data.

## 19. Review and change control

The framework SHOULD be reviewed at least annually and after material changes to the AXIS architecture, build system, dependency strategy, AI/Skill execution model, licensing requirements or threat landscape.

Changes MUST follow the AXIS Architecture Decision Records and Technical Change Governance process. Material changes require an owner, impact assessment, review evidence and version history.

## Appendix A — Component approval record template

| Field | Required entry |
|---|---|
| Component ID | Unique identifier |
| Name and version | Exact package/model/tool version |
| Supplier/source | Publisher and source location |
| Digest/revision | Immutable digest or commit where available |
| Intended use | AXIS service, Skill or release |
| Licence/permission | Identifier and evidence |
| Security assessment | Findings and disposition |
| Dependency scope | Direct/transitive/runtime/build |
| Data implications | Data handled and provenance |
| Reviewer | Named reviewer |
| Decision | Proposed / Approved / Rejected / Exception |
| Evidence | Links or record identifiers |
| Review date | Date and next review |

## Appendix B — SBOM release record template

| Field | Required entry |
|---|---|
| Release ID | Unique release identifier |
| Artefact | Name and digest |
| Source revision | Immutable source revision |
| Build workflow | Workflow identity and revision |
| SBOM format | SPDX or CycloneDX and version |
| SBOM location | Controlled record location |
| Generation tool | Name and version |
| Coverage limitations | Known omissions or unresolved items |
| Validation result | Evidence-backed outcome |
| Approver | Release authority |

## Appendix C — Initial implementation work packages

1. Define component inventory data model and ownership.
2. Select SBOM formats, generation tools and validation approach.
3. Define licence policy and escalation route.
4. Integrate dependency, source, secret and container scanning into CI.
5. Define build provenance and signing architecture.
6. Add model, dataset and Skill provenance fields to manifests.
7. Define vulnerability triage SLAs and exception workflow.
8. Create release evidence storage and access controls.
9. Pilot on a non-production service and a representative Skill.
10. Independently review results before expanding to all services.

These work packages are proposed. No completion or production deployment is implied.

---

**Document end — AXIS-SSC-001 v1.0**
