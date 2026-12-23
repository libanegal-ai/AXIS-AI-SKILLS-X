# AXIS CI/CD Pipeline and GitHub Actions Engineering Specification

**Document ID:** AXIS-CICD-001  
**Version:** 1.0  
**Status:** Proposed engineering baseline — not yet implemented or security-approved  
**Applies to:** AXIS-AI-SKILLS-X and its linked AXIS engineering workflows  
**Repository:** `libanegal-ai/AXIS-AI-SKILLS-X`  
**Default branch:** `main`  
**Last updated:** 23 December 2026

---

## 1. Purpose

This specification defines a controlled Continuous Integration and Continuous Delivery (CI/CD) approach for AXIS. It describes the pipeline stages, workflow boundaries, security controls, evidence requirements and release gates expected as the repository evolves.

The objective is to make changes traceable and repeatably verifiable before merge or release. This document is a proposed design. It does not assert that workflows, runners, deployment environments, branch protections, secrets, tests or release processes have been configured.

CI validates changes. CD deploys only when explicitly authorised and when the required release gates have been met. A successful CI run alone is not production approval.

## 2. Scope and non-goals

### 2.1 In scope

- Pull request and branch validation.
- Markdown, YAML, JSON and OpenAPI linting.
- Schema and API contract validation.
- SQL migration static checks and isolated database tests.
- Unit, integration, contract and end-to-end test orchestration.
- Dependency, secret, licence and software composition checks.
- Static analysis and container/image scanning where applicable.
- Build artefact provenance, checksums and retention.
- Controlled release tagging and deployment approvals.
- Test evidence, failure handling and rollback planning.

### 2.2 Non-goals

This specification does not:

- Claim any application service or deployment environment exists.
- Replace the security architecture or threat model.
- Certify AI outputs, mobility systems, battery systems or operational equipment.
- Authorise automatic production deployment.
- Permit unlicensed code, data, models, documents or dependencies.
- Treat a green workflow badge as evidence of regulatory compliance or production safety.

## 3. Pipeline design principles

1. **Least privilege:** workflow tokens and credentials receive only the permissions required for the individual job.
2. **Untrusted pull request isolation:** code from forks or untrusted branches must not receive privileged secrets or write-capable tokens.
3. **No secrets in source:** credentials are stored in approved secret-management facilities and are never printed to logs.
4. **Reproducibility:** pin actions and dependencies to reviewed immutable versions or commit SHAs where feasible.
5. **Fail closed for critical gates:** unresolved critical security, licence or integrity failures block merge or release.
6. **Separation of duties:** code validation, release approval and production deployment are distinct controls.
7. **Evidence retention:** retain workflow run IDs, commit SHAs, test results and artefact digests.
8. **No hidden bypass:** exceptions require an accountable approver, reason, scope and expiry.
9. **Explicit environment boundaries:** development, test, staging and production credentials and data remain separate.
10. **Human control:** privileged operations, high-impact policy changes and production release require authorised human approval.

## 4. Proposed pipeline stages

<details>
<summary>Pipeline overview (text)</summary>

```text
Change / Pull Request
        |
        v
  Event and Trust Check
        |
        v
  Formatting and Lint
        |
        v
  Schema and API Validation
        |
        v
  Secret / Dependency / Licence Scans
        |
        v
  Static Analysis and Build
        |
        v
  Unit and Component Tests
        |
        v
  Integration / Contract / Database Tests
        |
        v
  Security and Tenant-Isolation Tests
        |
        v
  Acceptance Tests and Evidence
        |
        v
  Required Review + Protected Merge
        |
        v
  Versioned Release Candidate
        |
        v
  Approval + Deployment Readiness Gates
        |
        v
  Controlled Deployment (when authorised)
        |
        v
  Post-deployment Verification / Rollback
```

</details>

### 4.1 Pull request validation

Every pull request targeting a protected branch should run the applicable validation jobs. A pull request must not be merged while required checks are pending or failing.

Minimum checks:

- Change and workflow syntax validation.
- Markdown, YAML and JSON linting.
- OpenAPI validation.
- Skill manifest schema validation.
- SQL static checks.
- Secret scanning.
- Dependency and licence review.
- Relevant automated tests.
- Security-sensitive change review.

### 4.2 Main branch validation

After merge, repeat the required checks against the exact merged commit. Build outputs must identify that commit and must not silently reuse unverified pull request artefacts.

### 4.3 Release candidate

A release candidate should be created from a reviewed commit or protected release branch. It must have:

- A unique version and immutable source commit.
- Completed required test evidence.
- Dependency and licence status.
- Security findings and accepted exceptions.
- Build artefact digest.
- Release notes and known limitations.
- Named release approver.

### 4.4 Deployment

Deployment remains disabled until a deployment target, operational owner, monitoring, backup and rollback procedures, access model and incident process are explicitly approved.

Production deployment must use a protected environment with required reviewers. No pull request workflow should deploy to production.

## 5. Proposed workflow catalogue

The following filenames are suggested workflow boundaries. They are not files that have already been created.

| Proposed workflow | Trigger | Main responsibility |
|---|---|---|
| `.github/workflows/validate-pr.yml` | Pull request | Fast required checks and validation orchestration |
| `.github/workflows/validate-main.yml` | Push to protected main | Validate merged source |
| `.github/workflows/security.yml` | Pull request, schedule, manual | Security, secret and dependency checks |
| `.github/workflows/contracts.yml` | Pull request, relevant path changes | OpenAPI and manifest contract checks |
| `.github/workflows/database.yml` | Migration or identity changes | Migration and database integration tests |
| `.github/workflows/release.yml` | Protected tag or manual approval | Release candidate build and evidence |
| `.github/workflows/deploy-staging.yml` | Approved release candidate | Staging deployment, once configured |
| `.github/workflows/deploy-production.yml` | Protected release and environment approval | Production deployment, once authorised |

Use path filters carefully. A change to shared schemas, workflow definitions, security policy or common libraries may affect many components and must not be excluded by overly narrow filters.

## 6. Job dependency and failure policy

Jobs should be divided into independent checks where safe, then joined by an explicit required-check gate.

| Job group | Failure handling |
|---|---|
| Syntax and formatting | Block merge for required files |
| Schema and API contracts | Block merge on invalid contract |
| Secret detection | Block merge on confirmed exposed secret; rotate/revoke if exposure occurred |
| Licence and provenance | Block use of material with unclear or incompatible rights |
| Unit and component tests | Block merge for required failing tests |
| Database migration tests | Block merge for migration or isolation failures |
| Security tests | Block for critical/high findings unless a documented exception is approved |
| Build and artefact integrity | Block release if build or digest verification fails |
| Deployment verification | Stop rollout and invoke approved rollback process if health gates fail |

A scanner alert must be triaged. False-positive closure requires a recorded rationale and reviewer; it must not be silently suppressed.

## 7. Security requirements for GitHub Actions

### 7.1 Workflow permissions

- Set workflow-level permissions to read-only by default.
- Grant write permissions only to the specific job that requires them.
- Avoid broad `contents: write`, `packages: write` or administration permissions.
- Do not expose write tokens to untrusted pull request code.
- Use short-lived credentials and supported workload identity federation where available.
- Do not use personal access tokens where a narrowly scoped GitHub token or approved integration is sufficient.

### 7.2 Third-party actions

- Pin third-party actions to full commit SHAs where feasible.
- Review the action source, maintainer history, permissions and release provenance.
- Prefer maintained, narrowly scoped actions.
- Record approved action versions and update them through reviewed changes.
- Do not execute unreviewed scripts downloaded from arbitrary URLs in privileged jobs.

### 7.3 Pull request trust boundaries

- Treat fork-originated pull requests as untrusted.
- Do not use `pull_request_target` to check out and execute untrusted pull request code with privileged permissions.
- Separate metadata-only privileged tasks from code execution.
- Do not pass secrets to build, test or package scripts from untrusted contributions.
- Validate user-controlled workflow inputs before using them in shell commands.
- Quote shell variables and avoid constructing executable commands from untrusted strings.

### 7.4 Secret management

- Store deployment and integration credentials only in approved GitHub Environments or an approved external secret manager.
- Use distinct credentials for each environment.
- Mask sensitive values and prevent command tracing from revealing them.
- Rotate any credential that is exposed or suspected to be exposed.
- Do not place secrets in workflow artefacts, caches, test reports or build logs.

### 7.5 Runner isolation

- Prefer GitHub-hosted ephemeral runners for ordinary CI unless a reviewed requirement dictates otherwise.
- Treat self-hosted runners as sensitive infrastructure.
- Do not share persistent self-hosted runners between untrusted pull requests and privileged release jobs.
- Rebuild or clean runners between jobs and verify that no residual secrets or workspace data remain.
- Restrict network egress for jobs that do not require external access.

## 8. Validation and test integration

The pipeline should orchestrate the verification strategy defined in:

- `tests/automated/PHASE-1-TEST-STRATEGY.md`
- `tests/automated/TEST-DATA-AND-FIXTURES-STRATEGY.md`
- `tests/acceptance/PHASE-1-ACCEPTANCE.md`

Required validation families as applicable:

1. Markdown and documentation lint.
2. YAML and JSON syntax validation.
3. JSON Schema validation for Skill manifests.
4. OpenAPI 3.1 contract validation.
5. SQL lint and migration execution against an isolated supported database.
6. Unit and component tests.
7. API integration and contract tests.
8. Multi-tenant authorisation and isolation tests.
9. Global password-reset and cross-tenant session invalidation tests.
10. Runtime policy and prompt-injection tests.
11. Dependency, licence and secret scanning.
12. Build and artefact integrity verification.

A test stage must report skipped or unavailable tests explicitly. A missing test command must not be converted into a successful placeholder result.

### 8.1 Database migration gate

Database workflows must:

- Create a clean ephemeral database.
- Apply migrations in order.
- Verify schema and constraints.
- Exercise rollback or recovery expectations where defined.
- Test tenant isolation and account-wide session invalidation.
- Destroy the ephemeral database after evidence is collected.

The identity migration and its privileged function require specific review of function ownership, SECURITY DEFINER behaviour, search path, execute grants, transaction boundaries and row-level security interaction. CI execution is necessary but does not replace independent security review.

## 9. Dependency, licence and supply-chain governance

- Generate and retain a dependency inventory for each releasable build.
- Review direct and transitive dependencies.
- Check package licences against the intended AXIS use, including commercial distribution.
- Record attribution and notice obligations.
- Identify copyleft, source-disclosure, field-of-use and redistribution restrictions.
- Block dependencies with unknown or incompatible rights until reviewed.
- Prefer lockfiles and reproducible dependency resolution.
- Use vulnerability scanning and define remediation deadlines by severity.
- Produce an SBOM for release artefacts where supported by the build system.
- Verify checksums or signatures for downloaded build inputs where available.

The same rules apply to datasets, models, prompts, documents, sample code and other non-package assets. Publicly accessible does not mean commercially reusable. If permission is unclear, exclude the asset or obtain written permission.

## 10. Build artefact integrity and provenance

Each release artefact should be associated with:

- Repository and source commit SHA.
- Release version and build run ID.
- Build workflow identity.
- Dependency lockfile state.
- SBOM reference, where generated.
- Artefact checksum or digest.
- Build timestamp.
- Test and security evidence references.
- Approver and release decision.

Do not rebuild a release from a mutable branch after approval and assume it is identical. Promote the same immutable artefact between environments where the deployment architecture supports it.

## 11. Environment and deployment controls

| Environment | Intended use | Data and credentials |
|---|---|---|
| Development | Local engineering | Synthetic data and development-only credentials |
| CI test | Automated verification | Ephemeral synthetic data and short-lived test credentials |
| Staging | Release candidate verification | Separate staging configuration; synthetic or explicitly authorised data |
| Production | Live service, only when approved | Production secrets and authorised operational data |

Production environment protections should include:

- Required reviewers.
- Restricted deployment branches or tags.
- Separate credentials and access roles.
- Deployment audit trail.
- Health checks and monitoring.
- Backup and recovery readiness.
- Rollback procedure and accountable operator.
- Incident escalation path.

No production environment or deployment is assumed to exist merely because this specification describes it.

## 12. Release gates

A release must not proceed until all applicable gates are satisfied.

| Gate | Required evidence |
|---|---|
| Source integrity | Reviewed commit and protected-branch history |
| Required CI | All mandatory checks completed successfully |
| Test coverage | Relevant test results and acceptance mapping |
| Security | Findings triaged; critical/high blockers resolved or formally excepted |
| Licence | Approved provenance and licence record for included assets |
| Data protection | Fixture and data handling review completed |
| Database | Migration and recovery evidence |
| Operations | Monitoring, backup, support and rollback readiness |
| Approval | Named authorised release decision |
| Artefact | Immutable artefact and digest recorded |

A waiver must state the risk, affected component, compensating controls, accountable owner, approver, expiry date and remediation issue. A waiver cannot convert an unknown licence into permission or bypass a legal restriction.

## 13. Observability, reporting and evidence

For each pipeline run, retain:

- Workflow name and run identifier.
- Trigger type and actor.
- Source commit SHA and branch or tag.
- Job-level result and duration.
- Test suite and fixture versions.
- Security and licence scan summaries.
- Artefact digest, if produced.
- Failure logs with secrets and personal data removed.
- Approved exceptions and linked issues.
- Release decision and approver, where applicable.

Reports must distinguish success, failure, cancellation, skip and not-run. Do not claim “all tests passed” if required tests were skipped, unavailable or not executed.

Retention periods must be defined according to repository policy, legal obligations and operational requirements. Do not retain secrets or unnecessary personal data in evidence artefacts.

## 14. Failure response and rollback

When a required CI gate fails:

1. Stop the merge or release progression.
2. Identify the failing job and affected commit.
3. Preserve sanitised diagnostic evidence.
4. Open or update a tracked defect.
5. Assign an owner and severity.
6. Fix the underlying issue or document a valid exception.
7. Rerun the affected tests and dependent gates.

For deployment failure, stop further rollout and follow the approved rollback or recovery plan. Database rollback must not be improvised: use a reviewed forward-fix or recovery procedure where destructive rollback could cause data loss.

If a secret is exposed, revoke or rotate it, assess access and downstream impact, preserve incident evidence and follow the security incident process.

## 15. Proposed implementation sequence

This sequence is a plan, not a statement of completed work.

1. Review repository structure, supported runtimes and actual build commands.
2. Establish branch protection and required status checks.
3. Add minimal pull request syntax, schema and documentation validation.
4. Add manifest and OpenAPI validation.
5. Add secret, dependency and licence scanning.
6. Add isolated database migration tests.
7. Integrate unit, integration, tenant-isolation and security tests as executable suites become available.
8. Add build provenance, checksums and SBOM generation.
9. Configure protected release environments and human approvals.
10. Add staging deployment only after a real target and operational ownership are approved.
11. Add production deployment only after all production gates are independently satisfied.
12. Run a controlled pipeline review and record evidence, exceptions and remaining gaps.

## 16. Acceptance criteria for CI/CD implementation

The CI/CD implementation may be considered complete for a defined scope only when:

- Workflow files exist and have been reviewed.
- Required branch protections and status checks are configured.
- Workflow permissions are least-privilege.
- Untrusted pull request execution is isolated from secrets.
- Actions and dependencies are pinned and reviewed.
- Schema, API and relevant SQL validation execute successfully.
- Required automated tests run and publish accurate results.
- Secret, dependency and licence controls are active.
- Build artefacts are traceable to immutable source commits.
- Release approvals and environment boundaries are enforced.
- Failure, evidence retention and rollback procedures are tested.
- Security and operational owners approve the defined release scope.

These criteria do not by themselves establish regulatory compliance, product certification, safety assurance or production readiness beyond the specifically reviewed scope.

## 17. Related documents

- `docs/engineering/AXIS-MIB-005-v5.0.md`
- `standards/skill-manifest/skill-manifest.schema.json`
- `standards/api-contracts/openapi.yaml`
- `services/identity/migrations/001_initial_identity_registry.sql`
- `docs/security/PHASE-1-SECURITY-AND-THREAT-MODEL.md`
- `tests/acceptance/PHASE-1-ACCEPTANCE.md`
- `tests/automated/PHASE-1-TEST-STRATEGY.md`
- `tests/automated/TEST-DATA-AND-FIXTURES-STRATEGY.md`

---

**Document control:** AXIS-CICD-001 v1.0  
**Status:** Proposed CI/CD engineering specification. Workflow implementation, branch protection, test execution, security review and deployment approval remain separate activities.
