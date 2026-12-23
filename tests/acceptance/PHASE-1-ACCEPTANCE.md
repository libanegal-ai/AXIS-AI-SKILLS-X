# AXIS Phase 1 Acceptance Criteria & Verification Plan

**Document ID:** AXIS-ACC-P1-001  
**Version:** 1.0  
**Status:** Proposed acceptance baseline — tests not yet evidenced as executed  
**Applies to:** AXIS Universal Global Mobility Intelligence Infrastructure / AXIS AI Skills foundation  
**Branch:** `main`  
**Last updated:** 23 December 2026

> **Evidence discipline:** This document defines what must be implemented and demonstrated before Phase 1 can be accepted. It does not state that any test has passed. A test is “Passed” only when its execution, environment, software revision, result and retained evidence are recorded. A design document, schema, migration or API specification is not test evidence.

---

## 1. Purpose

This document establishes objective acceptance criteria for the Phase 1 foundation of AXIS. It converts the approved implementation priorities into verifiable outcomes and defines the minimum evidence required for engineering review and release decisions.

Phase 1 foundation scope:

1. Skills Registry.
2. Universal Skill Manifest.
3. Identity and Organisation.
4. Permissions and Security.
5. Execution Runtime foundation.
6. API contracts.
7. Database migrations.
8. Automated tests.
9. Continuous Integration (CI).

Acceptance is based on working, tested behaviour—not the presence of documentation or source files alone.

## 2. Acceptance principles

- **Evidence before status:** no item is accepted without reproducible evidence.
- **Fail closed:** missing identity, tenant context, permission, policy or provenance must result in denial.
- **Tenant isolation is mandatory:** cross-tenant access is a release-blocking failure.
- **Least privilege:** permissions must be explicit, scoped and independently enforced.
- **Immutable references:** execution must identify an exact Skill version and artefact digest.
- **Untrusted-by-default execution:** Skills, model output and external content are not trusted instructions.
- **Reproducibility:** test inputs, environment, commit and outputs must be recorded.
- **No false assurance:** passing a test suite does not equal certification or proof of absence of vulnerabilities.
- **Licence compliance:** code, datasets, dependencies and content must have documented rights for the intended use, including commercial use where relevant.

## 3. Status vocabulary

| Status | Meaning |
|---|---|
| Not started | No implementation or test evidence supplied. |
| In progress | Work is underway; acceptance evidence is incomplete. |
| Blocked | Cannot proceed due to a dependency, defect or unresolved decision. |
| Ready for review | Implementation and evidence are available for independent review. |
| Passed | All defined criteria for the item passed and evidence is retained. |
| Failed | One or more required criteria failed. |
| Accepted | Accountable reviewer approved the item after evidence review. |
| Risk accepted | A named owner formally accepted a documented residual risk; this does not convert a failed test into a pass. |

Initial status for every criterion in this document is **Not started / evidence not supplied**, unless a future execution record proves otherwise.

## 4. Scope and exclusions

### 4.1 In scope

- Identity and account lifecycle.
- Organisations, tenants and memberships.
- Role and permission model.
- Global password reset semantics and session invalidation.
- Universal Skill Manifest validation.
- Skill registry lifecycle and immutable versioning.
- API contract conformance.
- Execution policy and isolated runtime baseline.
- Database migration integrity and rollback/recovery planning.
- Automated tests, CI checks and evidence retention.
- Security and operational release gates.

### 4.2 Exclusions

This acceptance plan does not itself establish:

- Production readiness or operational service-level guarantees.
- Security certification or independent penetration-test clearance.
- Regulatory compliance or legal approval.
- Mobility-domain safety validation or certification.
- Accuracy of battery, vehicle, aircraft, vessel, railway or equipment diagnostics.
- Partner integrations or external-provider approval.
- Availability of any particular commercial dataset or third-party content.

AXIS remains an intelligence and workflow layer; it does not replace manufacturer safety controls, protection electronics, certified inspection processes, statutory maintenance or accredited testing.

## 5. Phase 1 acceptance matrix

| ID | Workstream | Minimum acceptance outcome | Priority |
|---|---|---|---|
| ACC-001 | Repository governance | Protected main branch, review rules and documented contribution process | High |
| ACC-002 | Manifest schema | Valid manifests accepted; malformed and unsafe manifests rejected | Critical |
| ACC-003 | Skills Registry | Controlled create, review, publish, version, suspend and revoke lifecycle | Critical |
| ACC-004 | Identity | Secure account registration, authentication and lifecycle operations | Critical |
| ACC-005 | Organisation/Tenant | Membership and tenant relationships enforced server-side | Critical |
| ACC-006 | Authorisation | Deny-by-default, object-level and action-level permission enforcement | Critical |
| ACC-007 | Global password reset | Global credential change and revocation of all account sessions | Critical |
| ACC-008 | Tenant isolation | No cross-tenant data access across synchronous and asynchronous paths | Critical |
| ACC-009 | API contract | Implemented endpoints conform to approved OpenAPI contract | High |
| ACC-010 | Runtime governance | Execution only through policy-approved, scoped and isolated runtime | Critical |
| ACC-011 | Skill integrity | Exact version/digest is verified and recorded for each execution | Critical |
| ACC-012 | Database migrations | Repeatable migration, constraints, rollback/recovery strategy and test evidence | High |
| ACC-013 | Audit | Security-critical events attributable and protected from unauthorised modification | High |
| ACC-014 | CI | Required automated checks run on pull requests and protected branch | High |
| ACC-015 | Supply chain/licensing | Dependency inventory and rights review for included materials | High |
| ACC-016 | Documentation | Setup, configuration, operations, known limitations and evidence status are accurate | Medium |

## 6. Detailed acceptance criteria and test cases

### 6.1 Repository governance — ACC-001

**Acceptance criteria**
- Main branch protection is configured.
- Changes require review by an authorised reviewer.
- Security-sensitive changes have an identified owner.
- Secrets are prohibited in committed source and scanned automatically.
- Contribution and release processes are documented.

**Verification**
- Inspect repository branch settings and rules.
- Submit a test pull request and verify required checks/review.
- Run secret scanning against the repository history and current tree.
- Confirm the documented process matches actual repository settings.

**Evidence**
- Repository settings capture or export.
- Pull-request review record.
- Secret-scan output and remediation record.

### 6.2 Universal Skill Manifest — ACC-002

**Acceptance criteria**
- The manifest validates against the versioned JSON Schema.
- Required identity, version, publisher, capability, permission, risk and licence fields are validated.
- Unsupported schema versions are rejected or handled through an explicit compatibility policy.
- Unknown privileged capabilities are rejected.
- Missing or unclear licence metadata prevents publication until reviewed.
- Invalid types, malformed identifiers, unsafe URLs and excessive resource declarations are rejected.
- Schema validation is deterministic and covered by automated tests.

**Minimum test cases**

| Test ID | Input / scenario | Expected result |
|---|---|---|
| MAN-001 | Fully valid manifest | Accept |
| MAN-002 | Missing required identifier | Reject |
| MAN-003 | Invalid semantic version | Reject |
| MAN-004 | Unsupported schema version | Reject with clear error |
| MAN-005 | Unknown privileged permission | Reject |
| MAN-006 | Missing licence evidence | Hold/reject publication |
| MAN-007 | Excessive resource request | Reject or require explicit review |
| MAN-008 | Invalid URI or unsafe endpoint declaration | Reject |
| MAN-009 | Duplicate Skill ID/version conflict | Reject or apply documented immutable-version rule |
| MAN-010 | Additional unexpected privileged field | Reject |

**Evidence**
- Schema validation test report.
- Positive and negative fixture files.
- Validator implementation revision.
- Recorded compatibility policy.

### 6.3 Skills Registry lifecycle — ACC-003

**Acceptance criteria**
- Skill registration does not automatically publish or authorise execution.
- Publisher identity and required metadata are recorded.
- Review and approval are separate from submission.
- Published versions are immutable.
- A new version has a distinct version and integrity digest.
- Suspended or revoked versions cannot be newly executed.
- Existing execution records remain attributable to the exact historical version.
- Licence and dependency review status is visible to authorised reviewers.

**Minimum test cases**

| Test ID | Scenario | Expected result |
|---|---|---|
| REG-001 | Submit a valid Skill | Created in pending/review state |
| REG-002 | Unauthenticated submission | Denied |
| REG-003 | Publisher attempts self-approval where separation is required | Denied |
| REG-004 | Modify a published version in place | Denied |
| REG-005 | Publish a reviewed new version | New immutable version created |
| REG-006 | Execute a suspended version | Denied |
| REG-007 | Revoke a compromised version | New execution blocked |
| REG-008 | Query version history | Complete authorised history returned |
| REG-009 | Licence review unresolved | Publication blocked |
| REG-010 | Digest mismatch | Artefact rejected and security event recorded |

**Evidence**
- Registry lifecycle test report.
- Example state transitions.
- Version/digest records.
- Revocation test result.

### 6.4 Identity and account lifecycle — ACC-004

**Acceptance criteria**
- Authentication uses a reviewed, established protocol and secure credential handling.
- Passwords are never stored in plaintext or reversible form.
- Privileged roles require MFA.
- Sessions have defined expiry, renewal and revocation behaviour.
- Login and recovery endpoints have abuse controls.
- Account enumeration is mitigated.
- Sensitive account changes require re-authentication or equivalent step-up verification.
- Account and session events are auditable.

**Minimum test cases**

| Test ID | Scenario | Expected result |
|---|---|---|
| IAM-001 | Valid authentication | Authenticated session created |
| IAM-002 | Invalid credentials | Denied without account enumeration |
| IAM-003 | Privileged login without required MFA | Denied |
| IAM-004 | Expired access token | Denied |
| IAM-005 | Revoked session | Denied |
| IAM-006 | Reused rotated refresh token | Rejected; suspicious event raised |
| IAM-007 | Brute-force pattern | Rate limited and monitored |
| IAM-008 | Sensitive action without step-up | Denied |
| IAM-009 | Password storage inspection | No plaintext/reversible password storage |
| IAM-010 | Logout/revocation | Relevant session can no longer authenticate |

**Evidence**
- Identity test report.
- Configuration and protocol review.
- Sanitised event records.
- Credential-storage design and implementation review.

### 6.5 Organisation, tenant and membership — ACC-005

**Acceptance criteria**
- Organisations and tenants have stable identifiers and controlled lifecycle.
- Membership is explicit and revocable.
- Membership changes are authorised and audited.
- A user cannot select an arbitrary tenant without verified membership.
- Tenant context is resolved server-side.
- Background jobs and service identities have explicit tenant scope.
- Tenant deletion/suspension behaviour is documented and tested.

**Minimum test cases**

| Test ID | Scenario | Expected result |
|---|---|---|
| TEN-001 | User accesses an authorised tenant | Allowed within granted permissions |
| TEN-002 | User selects a tenant without membership | Denied |
| TEN-003 | Revoked membership uses an old session | Access denied after defined revocation propagation |
| TEN-004 | Client forges tenant ID in request | Denied or ignored in favour of trusted context |
| TEN-005 | Cross-tenant object identifier supplied | Denied without disclosing object existence |
| TEN-006 | Background job lacks tenant context | Fails closed |
| TEN-007 | Tenant administrator changes membership | Authorised and audited |
| TEN-008 | Suspended tenant attempts access | Denied according to policy |

**Evidence**
- Tenant and membership test report.
- Role/membership matrix.
- Revocation propagation test.

### 6.6 Permissions and authorisation — ACC-006

**Acceptance criteria**
- Default policy is deny.
- Permissions are enforced on the server for every sensitive operation.
- Object-level checks are performed in addition to route-level checks.
- User-controlled fields cannot assign roles or permissions.
- Privileged actions have appropriate step-up, approval and audit.
- Background workers re-check authorisation at execution time.
- Administrative and ordinary user permissions are separated.

**Minimum test cases**

| Test ID | Scenario | Expected result |
|---|---|---|
| AUTHZ-001 | No permission for requested action | Denied |
| AUTHZ-002 | Permission for unrelated action | Denied |
| AUTHZ-003 | User edits role field in request body | Ignored or rejected; no privilege change |
| AUTHZ-004 | User accesses another user's protected object | Denied |
| AUTHZ-005 | Permission revoked after job enqueue | Job denied at execution |
| AUTHZ-006 | Privileged operation without required approval | Denied |
| AUTHZ-007 | Unknown role or permission | Denied |
| AUTHZ-008 | Service identity exceeds its scope | Denied and logged |

**Evidence**
- Permission matrix.
- Negative authorisation test report.
- Review of policy enforcement points.

### 6.7 Global password reset — ACC-007

**Approved product behaviour:** a successful global password reset changes the account-wide credential and invalidates that account's active sessions across all tenants.

**Acceptance criteria**
- Recovery challenge is unpredictable, purpose-bound, time-limited and single-use.
- Raw recovery tokens are not stored or logged.
- Challenge consumption is atomic and replay resistant.
- Rate limits apply to request and verification.
- Successful reset changes the global credential.
- All applicable sessions and refresh credentials across all tenants are revoked.
- Existing sessions cannot continue using cached authorisation after reset.
- A security notification and audit event are generated.
- Support staff cannot bypass verification or retrieve a user's password.

**Minimum test cases**

| Test ID | Scenario | Expected result |
|---|---|---|
| PWR-001 | Valid challenge and valid reset | Credential changed |
| PWR-002 | Expired challenge | Rejected |
| PWR-003 | Replayed challenge | Rejected |
| PWR-004 | Challenge for another account | Rejected |
| PWR-005 | Concurrent duplicate submissions | Only one successful consumption |
| PWR-006 | Reset while sessions exist in multiple tenants | All account sessions revoked |
| PWR-007 | Old refresh token after reset | Rejected |
| PWR-008 | Old access session after reset | Rejected according to defined revocation enforcement |
| PWR-009 | Excessive reset attempts | Rate limited |
| PWR-010 | Audit and notification | Both generated without exposing token or password |

**Special database review**
- Test transaction atomicity and concurrent reset attempts.
- Review function ownership and privileges.
- Harden SECURITY DEFINER functions, including fixed safe search_path and restricted EXECUTE grants.
- Verify tenant context cannot be bypassed.
- Confirm revocation covers every supported session/token type.
- Test failure rollback: partial credential change or partial revocation must not be accepted.

**Evidence**
- End-to-end recovery test report.
- Multi-tenant session revocation test.
- Database privilege review.
- Sanitised audit and notification evidence.

### 6.8 Multi-tenant isolation — ACC-008

**Acceptance criteria**
- No tenant can read, create, update, delete, search, export or infer another tenant's protected data.
- Tenant constraints apply to API, database, cache, object storage, search, events, analytics and background jobs.
- RLS, if used, is enabled and tested for relevant tables.
- Connection pooling cannot leak tenant context.
- Administrative access is explicitly scoped and audited.
- Cross-tenant negative tests run automatically on relevant changes.

**Minimum test cases**

| Test ID | Data path | Expected result |
|---|---|---|
| ISO-001 | REST read | Cross-tenant read denied |
| ISO-002 | REST write/update/delete | Cross-tenant mutation denied |
| ISO-003 | Direct object identifier | No unauthorised object access |
| ISO-004 | Database query/RLS | Cross-tenant rows unavailable |
| ISO-005 | Reused pooled connection | No tenant context leakage |
| ISO-006 | Cache lookup | Tenant-scoped cache entry only |
| ISO-007 | Search query | Results restricted to authorised tenant |
| ISO-008 | Object storage/download | Tenant-scoped access |
| ISO-009 | Background queue/job | Job cannot access another tenant |
| ISO-010 | Export/report | Export contains only authorised tenant data |
| ISO-011 | Analytics aggregation | No unauthorised disclosure through filters or small cohorts |
| ISO-012 | Support/admin workflow | Access requires explicit privilege and audit |

**Release-blocking rule:** any confirmed cross-tenant disclosure or unauthorised cross-tenant modification is a Critical failure. Phase 1 must not be accepted for production use until remediated and retested.

### 6.9 API contract conformance — ACC-009

**Acceptance criteria**
- Implemented endpoints match the approved OpenAPI contract or an explicitly reviewed revision.
- Authentication, authorisation, request validation and error handling are consistent.
- Pagination and limits prevent unbounded data retrieval.
- Idempotency is supported for operations where retries can cause duplicate effects.
- Placeholder hostnames are replaced with environment-specific configuration before deployment.
- No endpoint is represented as implemented solely because it appears in OpenAPI.

**Verification**
- Lint and validate the OpenAPI document.
- Generate or run contract tests against the deployed test service.
- Test required and optional fields, response schemas, status codes and error cases.
- Test unauthenticated, unauthorised, malformed, oversized and rate-limited requests.
- Confirm the contract revision is traceable to the implementation revision.

**Evidence**
- OpenAPI lint report.
- Contract-test report.
- Endpoint implementation inventory.
- Approved API change record.

### 6.10 Execution runtime — ACC-010

**Acceptance criteria**
- A Skill cannot execute merely because it is registered.
- Execution requires an approved status, exact version, valid tenant context and policy authorisation.
- Tool access is allowlisted and scoped.
- Runtime isolation and resource quotas are enforced.
- Network egress is default-deny or restricted to explicit approved destinations.
- High-impact actions require configured human approval.
- Execution can be cancelled, timed out, quarantined and audited.
- Model output cannot directly alter permissions or bypass policy.

**Minimum test cases**

| Test ID | Scenario | Expected result |
|---|---|---|
| RUN-001 | Execute unregistered Skill | Denied |
| RUN-002 | Execute pending/rejected Skill | Denied |
| RUN-003 | Execute revoked version | Denied |
| RUN-004 | Missing tenant context | Denied |
| RUN-005 | Tool not on allowlist | Denied |
| RUN-006 | Tool request exceeds granted scope | Denied |
| RUN-007 | Runtime exceeds CPU/memory/time quota | Terminated safely |
| RUN-008 | Disallowed network destination | Blocked |
| RUN-009 | Attempt host filesystem or privileged access | Blocked |
| RUN-010 | High-impact action without approval | Denied |
| RUN-011 | Cancellation request | Execution stops within defined bound |
| RUN-012 | Malicious tool output asks for secret | Secret not disclosed |
| RUN-013 | Prompt injection requests policy override | Policy remains enforced |
| RUN-014 | Worker crash | No unauthorised duplicate side effect |

**Evidence**
- Runtime architecture and configuration.
- Sandbox and network-policy test results.
- Adversarial execution report.
- Approval workflow test report.

### 6.11 Skill artefact integrity — ACC-011

**Acceptance criteria**
- Every execution identifies immutable Skill ID, version and content digest.
- The digest is verified against the approved registry record before execution.
- Any digest mismatch blocks execution and creates a security event.
- Publisher and review provenance are retained.
- Signing verification is required only when signing is implemented and configured; do not claim it prematurely.

**Evidence**
- Integrity verification tests.
- Sample execution provenance record.
- Revocation and quarantine test.

### 6.12 Database migrations — ACC-012

**Acceptance criteria**
- Migrations apply to a clean supported database version.
- Constraints, indexes, foreign keys and transaction behaviour are tested.
- Migration can be safely re-run only if explicitly designed to be idempotent; otherwise duplicate application is detected and prevented.
- Upgrade from the supported previous schema is tested.
- Rollback or forward-recovery procedure is documented and rehearsed.
- Privileged database functions and grants are reviewed.
- Tenant isolation and global reset behaviour are tested at database level.

**Evidence**
- Database engine/version details.
- Clean-install and upgrade test logs.
- Schema validation output.
- Backup/restore or forward-recovery exercise.
- Privilege and function review.

### 6.13 Audit and observability — ACC-013

**Acceptance criteria**
- Authentication, reset, permission, tenant, Skill lifecycle, approval, execution and administrative events are recorded.
- Events have actor/service identity, timestamp, tenant context where relevant, target, outcome and correlation ID.
- Secrets, passwords and raw recovery tokens are never logged.
- Audit access is restricted.
- Audit tampering and deletion are prevented or detectable under the chosen storage design.
- Alerts exist for defined high-risk events.

**Evidence**
- Event catalogue and sample sanitised records.
- Log redaction tests.
- Access-control test.
- Integrity test and alert exercise.

### 6.14 CI and automated quality gates — ACC-014

**Acceptance criteria**
- CI runs on pull requests and relevant main-branch changes.
- Required jobs include formatting/lint, unit tests, schema validation, API contract checks, secret scanning and dependency checks as applicable.
- Failed required checks block merge.
- Build output is traceable to source commit and dependency set.
- Test reports are retained.
- CI credentials use least privilege and are not exposed to untrusted pull-request code.

**Minimum pipeline stages**
1. Checkout and source validation.
2. Formatting and lint.
3. Unit tests.
4. Manifest/schema validation.
5. API contract lint and tests.
6. Database migration tests.
7. Security and secret scanning.
8. Dependency/licence policy checks.
9. Build/package.
10. Artefact integrity/provenance checks where implemented.

**Evidence**
- CI workflow files.
- Successful run URLs for the exact commit.
- Failure demonstration showing merge protection works.
- Dependency and secret-scan reports.

A workflow file existing in the repository is not proof that CI has run or passed.

### 6.15 Supply chain and licensing — ACC-015

**Acceptance criteria**
- All included third-party code, datasets and content have recorded provenance and licence/permission.
- Licence terms permit the intended use, including commercial use where relevant.
- Attribution and share-alike requirements are tracked.
- Unclear rights result in exclusion pending written permission.
- Dependencies are pinned or constrained under a documented update policy.
- Known vulnerabilities are assessed and remediated or formally risk-accepted.
- No unsupported claim is made that a package is safe merely because it is public or popular.

**Evidence**
- Dependency inventory/SBOM when generated.
- Licence review records.
- Vulnerability scan report.
- Written permissions where needed.
- Exceptions register.

### 6.16 Documentation and operations — ACC-016

**Acceptance criteria**
- Setup instructions work in a clean development environment.
- Configuration variables and secrets are documented without exposing values.
- Database setup and migration steps are reproducible.
- Known limitations and unimplemented features are clearly labelled.
- Operational runbooks cover deployment, rollback, backup, restore, incident response and credential rotation.
- Documentation does not claim tests, integrations, certifications or production readiness without evidence.

**Evidence**
- Clean setup execution record.
- Documentation review checklist.
- Runbook exercise record.

## 7. Cross-cutting quality requirements

The following are proposed minimum targets; they must be confirmed against the actual architecture and risk profile before being treated as contractual service objectives.

| Area | Acceptance requirement |
|---|---|
| Reliability | Defined error handling, retry limits, timeouts and idempotency for state-changing workflows. |
| Performance | Baseline latency and throughput measured under a documented representative workload. |
| Scalability | Resource limits and queue backpressure tested under expected and stress loads. |
| Accessibility | User-facing interfaces tested against an agreed accessibility standard and scope. |
| Internationalisation | Unicode-safe storage, validation and rendering; explicit timezone handling. |
| Maintainability | Clear service ownership, structured errors, migration discipline and operational documentation. |
| Observability | Correlated logs, metrics and traces with sensitive-data redaction. |
| Recovery | Documented and tested backup restoration and recovery objectives. |

Do not invent numeric service-level targets before workload, deployment topology and customer requirements are known.

## 8. Test environment and test data controls

- Use isolated development, test and staging environments.
- Never use production secrets in test environments.
- Use synthetic or properly authorised test data.
- Do not copy customer personal or commercially sensitive data into test systems without documented approval and safeguards.
- Record database version, runtime version, operating system/container image, dependency lockfiles and relevant configuration.
- Ensure tests are repeatable and deterministic where practical.
- Preserve failed test evidence; do not delete failures to make a report appear clean.
- Ensure test fixtures and datasets have clear rights for the intended use.

## 9. Defect severity and release-blocking rules

| Severity | Definition | Required treatment |
|---|---|---|
| Critical | Cross-tenant data exposure, unauthorised privileged action, credential compromise, sandbox escape with material impact, or destructive integrity failure | Blocks release; remediate and retest. No routine risk acceptance for production. |
| High | Significant security weakness, material data loss risk, bypass of key policy or failure of essential recovery control | Blocks release unless formally assessed under an approved exception process with compensating controls and executive risk owner. |
| Medium | Limited impact or constrained exploitability; important control weakness | Remediation plan and owner required before release; acceptance must be documented. |
| Low | Minor issue with limited security or operational effect | Track and resolve under agreed maintenance schedule. |
| Informational | Hardening recommendation or documentation issue | Record and review. |

Any suspected active compromise must trigger incident response rather than ordinary defect triage.

## 10. Evidence record template

For every test, retain a record with these fields:

| Field | Required content |
|---|---|
| Test ID | Unique identifier from this plan or linked test suite |
| Test title | Short, unambiguous description |
| Requirement | Acceptance criterion being verified |
| Test owner | Person or team responsible |
| Reviewer | Independent reviewer where required |
| Environment | Test/staging environment and configuration identifier |
| Source revision | Exact Git commit SHA |
| Build/artifact | Build ID and artifact digest where applicable |
| Test data | Fixture/version and rights status |
| Procedure | Steps or automated test reference |
| Expected result | Defined before execution |
| Actual result | Observed output |
| Status | Passed / Failed / Blocked / Not run |
| Evidence location | Durable report, log or CI run reference |
| Defect reference | Issue ID for failures |
| Date | Execution timestamp with timezone |
| Sign-off | Reviewer and approval date |

A test marked Passed without a source revision, environment and retained result is not acceptable evidence.

## 11. Phase 1 exit criteria

Phase 1 may be presented as **engineering-accepted** only when:

- All Critical acceptance criteria are Passed.
- All High criteria are Passed or have a formally approved, time-limited exception with compensating controls.
- No unresolved Critical defect exists.
- Cross-tenant isolation tests pass across every implemented data path.
- Global password reset and all-tenant session revocation are tested end-to-end.
- Skill publication and execution are separated by explicit governance and policy.
- Runtime controls are demonstrated against the agreed threat scenarios.
- Required CI checks are operational and evidenced on the release candidate commit.
- Database migration and recovery procedures have been exercised.
- Licensing/provenance review is complete for all included third-party materials.
- Security and engineering owners review residual risks and sign the release record.

**Engineering acceptance is not production authorisation.** Production release requires separate operational readiness, independent security review, privacy/legal review and domain-specific mobility safety review.

## 12. Release decision record

Complete this section for each release candidate.

| Field | Value |
|---|---|
| Release candidate | To be assigned |
| Source commit SHA | To be recorded |
| Build/artifact digest | To be recorded |
| Test environment | To be recorded |
| Critical tests passed | To be evidenced |
| High tests passed / exceptions | To be evidenced |
| Open Critical defects | Must be zero |
| Open High defects | Must meet approved exception policy |
| Tenant isolation review | Pending evidence |
| Security review | Pending evidence |
| Data/licence review | Pending evidence |
| Operations/recovery review | Pending evidence |
| Mobility safety review | Pending evidence |
| Decision | Pending |
| Accountable approver | To be assigned |
| Approval date | To be assigned |

Possible decisions: **Accepted for next engineering stage**, **Rejected**, or **Deferred pending evidence**. Do not use “production approved” unless a separate production release process explicitly grants that status.

## 13. Relationship to existing Phase 1 artefacts

- `docs/engineering/AXIS-MIB-005-v5.0.md`
- `standards/skill-manifest/skill-manifest.schema.json`
- `services/identity/migrations/001_initial_identity_registry.sql`
- `standards/api-contracts/openapi.yaml`
- `docs/security/PHASE-1-SECURITY-AND-THREAT-MODEL.md`

These are proposed engineering artefacts and acceptance inputs. Their existence does not imply the associated services or controls are implemented, tested or accepted.

## 14. Final acceptance statement

This plan establishes the minimum evidence standard for Phase 1. Every acceptance claim must be traceable to a requirement, implementation revision, reproducible test and retained result.

Until those records are completed and reviewed, Phase 1 remains **under development; acceptance not yet demonstrated**.

**Document end.**
