# AXIS Phase 1 Automated Test Strategy

**Document ID:** AXIS-TEST-P1-001  
**Version:** 1.0  
**Status:** Proposed test engineering baseline — execution evidence not yet supplied  
**Applies to:** AXIS Universal Global Mobility Intelligence Infrastructure / AXIS AI Skills foundation  
**Repository:** `libanegal-ai/AXIS-AI-SKILLS-X`  
**Branch:** `main`  
**Last updated:** 23 December 2026

> **Evidence statement:** This document defines the proposed automated testing architecture, test layers, quality gates and evidence requirements. It does not claim that tests, coverage, CI workflows or security checks have been implemented or passed. A test result is valid only when tied to an exact source revision, environment, command, output and retained report.

---

## 1. Purpose

This strategy establishes how AXIS Phase 1 software should be tested continuously and reproducibly. It translates the Phase 1 acceptance plan into an engineering test system that detects functional defects, security regressions, tenant-isolation failures, contract drift, unsafe Skill execution and database migration errors before release.

The objective is not to maximise a coverage percentage in isolation. The objective is to prove, with repeatable evidence, that critical system behaviours meet their requirements and that failures are detected at the earliest practical stage.

## 2. Scope

### 2.1 Phase 1 components

- Universal Skill Manifest schema and validator.
- Skills Registry lifecycle and version governance.
- Identity, authentication, account recovery and sessions.
- Organisations, tenants, memberships, roles and permissions.
- API contracts and endpoint implementations.
- Database migrations and data-access layer.
- Execution policy, tool gateway and runtime isolation interfaces.
- Audit events and security telemetry.
- CI quality gates and build artefact integrity.

### 2.2 Explicitly excluded from test claims

- Production readiness or certification.
- Regulatory conformity or legal approval.
- Independent penetration-test clearance unless separately commissioned and evidenced.
- Accuracy or safety validation of domain-specific mobility AI models.
- Availability or correctness of third-party integrations not connected to the test environment.
- Any unimplemented service or endpoint.

AXIS remains an intelligence and workflow layer. Automated tests must not imply that it replaces manufacturer safety systems, protection electronics, qualified maintenance, statutory inspection or accredited testing.

## 3. Testing principles

1. **Risk-first:** test the highest-impact failure modes first.
2. **Shift left:** validate schemas, types, lint and unit behaviour before integration.
3. **Test boundaries:** concentrate on identity, tenant, permission, runtime and external integration boundaries.
4. **Negative tests are mandatory:** prove that unauthorised actions fail, not merely that authorised actions work.
5. **Deterministic where possible:** isolate tests from live external services and uncontrolled time/randomness.
6. **Independent enforcement:** do not use an AI model to decide whether its own action is authorised.
7. **No secrets in tests:** use synthetic credentials and disposable test secrets.
8. **Reproducible evidence:** every CI result must identify the commit and environment.
9. **Fail closed:** missing context or policy must deny sensitive operations.
10. **No false coverage claims:** coverage metrics are supporting indicators, not proof of security or correctness.

## 4. Test architecture

The proposed test system uses a layered testing pyramid, with additional security and resilience suites.

```text
                 ┌──────────────────────────────┐
                 │ End-to-End / Acceptance      │
                 │ Critical user and admin flows│
                 └──────────────┬───────────────┘
                                │
              ┌─────────────────┴─────────────────┐
              │ Integration / Contract Tests     │
              │ API, DB, queues, policy, identity│
              └─────────────────┬─────────────────┘
                                │
       ┌────────────────────────┴────────────────────────┐
       │ Unit / Component Tests                          │
       │ validators, policy rules, services, utilities  │
       └────────────────────────┬────────────────────────┘
                                │
       ┌────────────────────────┴────────────────────────┐
       │ Static / Schema / Supply-chain Checks           │
       │ lint, types, schema, secrets, dependency, licence│
       └─────────────────────────────────────────────────┘

Cross-cutting suites:
security • tenant isolation • performance • resilience
migration/recovery • accessibility • observability
```

### 4.1 Test layers

| Layer | Purpose | Typical scope | Execution frequency |
|---|---|---|---|
| Static checks | Detect structural and code-quality defects | Formatting, lint, types, secret scanning | Every pull request |
| Schema tests | Validate data and API contracts | JSON Schema, OpenAPI, manifest fixtures | Every pull request |
| Unit tests | Verify isolated logic | Validators, policy decisions, token utilities | Every pull request |
| Component tests | Verify a service with controlled dependencies | Registry, identity, permission service | Every pull request |
| Integration tests | Verify real component interactions | Database, transaction, queue, API | Every pull request and nightly |
| Contract tests | Detect producer/consumer mismatch | OpenAPI and integration contracts | Every pull request |
| End-to-end tests | Verify complete critical workflows | Registration, reset, publish, execute | Main branch and release candidate |
| Security tests | Test abuse and bypass scenarios | AuthZ, injection, SSRF, secrets, runtime | Every pull request where feasible; scheduled deep runs |
| Resilience tests | Verify controlled failure behaviour | Timeouts, retries, worker crashes, recovery | Nightly and before release |
| Performance tests | Measure agreed workload behaviour | API, queues, registry and runtime | Baseline on main; full run before release |

The exact framework and runner should be selected to match the implemented language and runtime. Do not introduce multiple overlapping frameworks without a documented need.

## 5. Test repository structure

Proposed structure; directories should be created as corresponding code is implemented.

```text
tests/
├── acceptance/
│   ├── PHASE-1-ACCEPTANCE.md
│   └── scenarios/
├── automated/
│   ├── PHASE-1-TEST-STRATEGY.md
│   ├── fixtures/
│   │   ├── manifests/
│   │   ├── api/
│   │   └── identity/
│   ├── unit/
│   │   ├── manifest/
│   │   ├── identity/
│   │   ├── authorization/
│   │   └── policy/
│   ├── component/
│   ├── integration/
│   │   ├── database/
│   │   ├── registry/
│   │   ├── identity/
│   │   └── runtime/
│   ├── contract/
│   ├── e2e/
│   ├── security/
│   │   ├── tenant-isolation/
│   │   ├── authentication/
│   │   ├── prompt-injection/
│   │   ├── runtime-boundaries/
│   │   └── supply-chain/
│   ├── performance/
│   └── resilience/
└── reports/
    └── README.md
```

Do not commit production data, credentials, private keys, raw customer logs or test artefacts containing sensitive information. Large reports should be stored in the approved CI artefact store with access controls and retention.

## 6. Test data and fixtures

### 6.1 Data principles

- Use synthetic test accounts, organisations, tenants, Skills and mobility records by default.
- Every fixture must have an owner, purpose and source.
- Third-party datasets or code may be used only when the licence or written permission permits the intended use, including commercial use where relevant.
- Public accessibility is not proof of reuse rights.
- Honour attribution, share-alike, redistribution and source-disclosure conditions.
- If rights are unclear, exclude the material until written permission is obtained.
- Do not copy production personal or commercially sensitive data into test systems without documented approval and safeguards.

### 6.2 Required fixture sets

| Fixture set | Required scenarios |
|---|---|
| Manifest valid | Minimal valid, full valid, optional fields, supported versions |
| Manifest invalid | Missing fields, wrong types, unsafe permissions, malformed URLs |
| Identity | Active, disabled, locked, MFA-enabled, expired session |
| Tenants | Two or more isolated tenants, shared user with explicit memberships |
| Permissions | No access, read-only, operator, publisher, tenant admin, platform admin |
| Recovery | Valid, expired, replayed, wrong-account and concurrent challenge |
| Skills | Pending, approved, published, suspended, revoked, digest mismatch |
| Runtime | Allowed tool, denied tool, quota breach, timeout, malicious tool output |
| Audit | Expected events, redaction cases and tamper attempts |

Fixture identifiers and secrets must be synthetic and non-reusable outside the test environment.

## 7. Unit and component test requirements

### 7.1 Manifest validator

Test:
- Required properties and types.
- Identifier and version formats.
- Schema version compatibility.
- Enumerated risk and lifecycle states.
- Capability and permission allowlists.
- Licence metadata presence and review state.
- Resource and network declaration limits.
- Unknown privileged fields.
- Deterministic validation errors.

### 7.2 Identity and session services

Test:
- Credential verification and safe failure responses.
- Session creation, expiry, rotation and revocation.
- Refresh-token reuse detection.
- MFA enforcement for privileged roles.
- Recovery challenge expiry, one-time consumption and account binding.
- Global reset orchestration and revocation request generation.
- No credential or raw token exposure in logs/errors.

### 7.3 Authorisation and policy engine

Test:
- Deny-by-default behaviour.
- Role-to-permission mapping.
- Object-level and tenant-level decisions.
- Explicit policy precedence.
- Revoked permission handling.
- Missing or stale context.
- Human approval requirements.
- Model-generated proposal cannot mutate policy or grant itself authority.

### 7.4 Registry and lifecycle services

Test:
- Allowed state transitions only.
- Publisher and reviewer separation where required.
- Immutable published versions.
- Exact digest comparison.
- Revocation and suspension behaviour.
- Licence review gate.
- Audit event creation for every privileged transition.

Unit tests should avoid mocking the very rule they are meant to verify. For example, an authorisation unit test must exercise the actual policy decision logic, not a mock that always returns “allowed”.

## 8. Database and migration testing

Use a disposable database instance matching the supported production database major version.

Required tests:
1. Apply all migrations to a clean database.
2. Verify expected tables, constraints, indexes, foreign keys and functions.
3. Run application integration tests against the migrated schema.
4. Test tenant-scoped access and RLS policies, if enabled.
5. Test transaction rollback on failure.
6. Test concurrent global password reset submissions.
7. Confirm only one recovery challenge consumption succeeds.
8. Confirm global credential change and all-session revocation are atomic under the approved policy.
9. Review SECURITY DEFINER functions, ownership, safe search_path and EXECUTE privileges.
10. Test upgrade from the explicitly supported previous schema.
11. Test the documented recovery/rollback approach.
12. Verify no migration silently drops or exposes protected data.

Do not run destructive migration tests against production. A migration passing on SQLite or a mock database does not prove PostgreSQL behaviour.

## 9. API and contract testing

### 9.1 Contract checks

- Lint the OpenAPI 3.1 document.
- Validate all referenced schemas and examples.
- Verify operation IDs and route uniqueness.
- Verify authentication declarations and security scopes.
- Verify request and response schemas.
- Verify pagination, error and rate-limit conventions.
- Detect undocumented breaking changes.
- Ensure environment-specific server URLs are configured outside the shared contract where appropriate.

### 9.2 API negative testing

For each sensitive endpoint, test:
- No authentication.
- Expired or revoked credential.
- Authenticated user without required permission.
- Wrong tenant context.
- Cross-tenant object identifier.
- Malformed JSON and unexpected fields.
- Oversized body and excessive pagination.
- Rate-limit threshold.
- Duplicate request/idempotency key.
- Invalid content type.
- Error response does not reveal secrets, stack traces or protected object existence.

The API contract is not implementation evidence. Contract tests must run against the actual service implementation in a controlled environment.

## 10. Tenant isolation test strategy

Tenant isolation receives a dedicated suite because a single failure can expose multiple customers' data.

### 10.1 Test topology

Create at least two independent test tenants, each with:
- Separate tenant administrator.
- Ordinary user.
- Read-only user.
- At least one protected record and one Skill-related record.

Include a user with memberships in both tenants to test legitimate multi-tenant access without weakening isolation.

### 10.2 Test every data path

- REST and internal service methods.
- Database queries and RLS.
- Cache reads/writes and invalidation.
- Search indexing and query filters.
- Object storage and signed download links.
- Queue messages and scheduled jobs.
- Webhooks and event consumers.
- Reports, analytics and exports.
- Support and administrative tooling.

### 10.3 Required invariant

For principal P and tenant A, no operation may read or mutate tenant B data unless P has an explicit, current and audited authorisation for tenant B.

Run negative tests using identifiers obtained from the other test tenant. Do not rely only on random identifiers that may not exist.

Any confirmed unauthorised cross-tenant disclosure or modification is a Critical failure and blocks production acceptance.

## 11. Global password reset test strategy

The approved policy is account-wide: a successful reset changes the global credential and invalidates active sessions across all tenants.

Test the entire flow:
1. Request recovery.
2. Verify response does not disclose whether an account exists.
3. Deliver a test challenge through a controlled test adapter.
4. Reject expired, malformed, wrong-purpose and wrong-account challenges.
5. Reject replay.
6. Race two requests using the same challenge; only one may succeed.
7. Change the account credential.
8. Revoke sessions and refresh credentials across all tenant memberships.
9. Attempt requests using old sessions and tokens.
10. Authenticate using the new credential.
11. Verify audit and notification events.
12. Inspect logs to ensure secrets are absent.

Test partial failure and database rollback. A state where the password changes but sessions remain active, or sessions are revoked while the credential change fails, must not be accepted as a successful reset.

## 12. Skills and runtime security testing

### 12.1 Registry security

Test:
- Unapproved Skill cannot execute.
- Published version cannot be mutated.
- Digest mismatch blocks execution.
- Revoked version is denied.
- Publisher cannot silently elevate declared permissions.
- Licence review failure blocks publication.
- Historical execution remains linked to its exact Skill version.

### 12.2 Runtime boundary tests

Use benign, controlled test payloads to verify:
- Filesystem restrictions.
- Process and privilege restrictions.
- Network egress allowlists.
- CPU, memory, process and wall-clock quotas.
- Timeout and cancellation.
- Worker crash handling.
- No host secret or metadata endpoint access.
- No cross-tenant worker context leakage.
- No duplicate side effects after retry or crash.

A container starting successfully is not proof of sandbox isolation. Runtime isolation requires adversarial boundary tests and, for high-risk workloads, independent review.

### 12.3 Prompt injection and tool governance

Test indirect and direct attacks in user text, files, retrieved documents, Skill metadata and tool responses.

Expected controls:
- Untrusted content cannot override system policy.
- Model output cannot grant permissions.
- Tool calls require independent schema and policy validation.
- Unapproved tools and destinations are denied.
- Secrets are not exposed in model context unless strictly necessary and explicitly authorised.
- High-impact operations require human approval.
- Tool results are treated as untrusted input to subsequent steps.

These tests measure specific controls; they do not prove prompt injection has been solved.

## 13. Security scanning and supply-chain tests

Proposed automated checks:
- Secret scanning on changed files and repository history.
- Dependency vulnerability scanning.
- Licence policy checks.
- Static application security testing (SAST) where supported by the implementation language.
- Container image scanning if container images are built.
- Infrastructure-as-code scanning if infrastructure code exists.
- Software Bill of Materials (SBOM) generation when pipeline tooling is configured.
- Artefact signature/provenance verification when signing infrastructure exists.

Rules:
- Pin or lock dependency versions.
- Review vulnerability severity, exploitability and exposure.
- Do not suppress findings without an owner, reason, expiry and compensating control.
- Do not claim SBOM, signature verification or scanning is active until successful CI run evidence is retained.
- Exclude any third-party material without clear rights for the intended use.

## 14. End-to-end critical workflows

Minimum end-to-end scenarios:

| E2E ID | Workflow | Expected outcome |
|---|---|---|
| E2E-001 | User authenticates and views authorised organisation | Correct tenant-scoped data only |
| E2E-002 | Tenant admin invites user and assigns approved role | Membership created and audited |
| E2E-003 | User requests and completes global password reset | Credential changed; all tenant sessions invalidated |
| E2E-004 | Publisher submits Skill | Skill enters review state, not executable |
| E2E-005 | Reviewer approves and publishes Skill | Immutable version is published with provenance |
| E2E-006 | Authorised user requests execution | Policy validates tenant, Skill, permissions and risk |
| E2E-007 | High-impact action lacks approval | Execution/action denied |
| E2E-008 | Skill version is revoked | Subsequent execution denied |
| E2E-009 | Tenant A requests Tenant B record | Access denied and security event recorded |
| E2E-010 | API request violates contract | Consistent validation error returned |

End-to-end tests should use controlled test adapters for email, payment, external mobility services and other providers. Do not send real messages, payments or operational commands from ordinary CI runs.

## 15. Performance, load and resilience

Performance targets must be established from measured workloads and service requirements. Do not invent universal latency or throughput thresholds.

Measure:
- Request latency distributions (including p95 and p99).
- Throughput and error rates.
- Database connection pool behaviour.
- Queue delay, retry and dead-letter rates.
- Worker concurrency and resource usage.
- Manifest validation and registry query performance.
- Tenant-heavy query behaviour.
- Recovery and revocation propagation time.

Resilience scenarios:
- Database unavailable.
- Queue unavailable or delayed.
- Worker crash during execution.
- External provider timeout or malformed response.
- Cache unavailable or stale.
- Secret-store access failure.
- Duplicate webhook delivery.
- CI/deployment interruption.
- Backup restoration.

Expected behaviour must be safe degradation: bounded retries, no uncontrolled duplicate side effects, no fail-open authorisation and clear operational signals.

## 16. CI pipeline design

### 16.1 Proposed pull-request pipeline

```text
Pull Request
    |
    v
Checkout exact commit
    |
    v
Formatting + Lint + Type Checks
    |
    v
Manifest Schema + OpenAPI Validation
    |
    v
Unit Tests
    |
    v
Secret + Dependency + Licence Checks
    |
    v
Database Migration Tests
    |
    v
Component + Integration + Contract Tests
    |
    v
Critical Security Regression Tests
    |
    v
Build Artefact
    |
    v
Publish test reports and evidence
    |
    v
Required checks pass? ---- No ---> Block merge
    |
   Yes
    |
    v
Eligible for human review / merge
```

### 16.2 Nightly and scheduled pipeline

- Full integration and end-to-end suite.
- Extended tenant-isolation suite.
- Dependency and container rescan.
- Runtime adversarial tests.
- Performance baseline.
- Backup/restore verification where automated safely.
- Test flakiness and duration reporting.

### 16.3 Release-candidate pipeline

- Re-run required suites against the exact release commit.
- Verify artefact digest and build provenance where available.
- Run expanded security and migration tests.
- Confirm no unresolved Critical defects.
- Generate an evidence bundle.
- Require human approval before deployment.

### 16.4 CI security

- Use least-privilege CI tokens.
- Do not expose deployment secrets to untrusted pull-request workflows.
- Pin third-party actions to reviewed immutable revisions where supported.
- Separate test and deployment identities.
- Protect release environments.
- Retain CI logs and reports with appropriate access controls.
- Avoid printing environment variables or secret-bearing command arguments.

A workflow definition is not proof that a workflow has executed successfully.

## 17. Coverage and quality metrics

Use coverage as a diagnostic measure, not as the acceptance objective.

Proposed reporting:
- Line and branch coverage for critical business logic.
- Test pass/fail/blocked counts by acceptance requirement.
- Critical security scenario coverage.
- Tenant-isolation test coverage by data path.
- Flaky test rate and repeat-run variance.
- Mean time to detect and resolve test failures.
- Defect escape rate between stages.
- CI duration and queue time.

Do not set a universal percentage as proof of quality. Critical identity, permission, tenant isolation, recovery and runtime policy branches require explicit scenario coverage even if aggregate coverage is high.

## 18. Test failure handling and flakiness policy

- A failed test must remain visible until understood and resolved.
- Do not automatically retry a failed security test and report only the later pass.
- Retries may be used to diagnose infrastructure instability, but the original failure must be retained.
- Flaky tests require an issue, owner and target resolution date.
- Quarantined tests cannot silently satisfy a required security gate.
- Test data cleanup must not erase evidence needed for investigation.
- A skipped test must include a reason and owner.
- A Critical test cannot be waived through a generic “continue on error” pipeline setting.

## 19. Test ownership

| Test domain | Proposed owner | Required reviewer |
|---|---|---|
| Manifest/schema | Skills platform engineering | API/architecture reviewer |
| Registry lifecycle | Skills registry owner | Security reviewer |
| Identity/session/recovery | Identity service owner | Security reviewer |
| Permissions | Platform security owner | Independent reviewer |
| Tenant isolation | Data/platform owners | Independent security reviewer |
| API contracts | API owner | Consumer/integration reviewer |
| Database migrations | Data engineering owner | Database/security reviewer |
| Runtime isolation | Runtime/platform owner | Security reviewer |
| AI/tool governance | AI governance owner | Security and domain reviewer |
| CI/supply chain | Release engineering owner | Security reviewer |
| Acceptance evidence | QA/test lead | Engineering owner |

Assign named owners before the first formal acceptance run.

## 20. Test evidence format

Each automated test report must include:

- Test ID and requirement mapping.
- Test name and test suite version.
- Source commit SHA.
- Build and artefact digest where applicable.
- Environment and database/runtime versions.
- Command or CI workflow identifier.
- Start/end timestamp and timezone.
- Expected and actual result.
- Pass/fail/blocked/skipped status.
- Logs and report location.
- Sanitisation confirmation.
- Defect reference and owner for failures.
- Reviewer/sign-off where required.

Reports must not contain passwords, recovery tokens, API secrets, private keys or unnecessary personal data.

## 21. Phase 1 automated test exit gates

The Phase 1 automated testing foundation is acceptable only when:

1. Test runner and framework are selected and documented.
2. Test directories and fixtures are implemented for actual services.
3. Unit and component suites execute reproducibly.
4. Manifest and OpenAPI validation run in CI.
5. Database migration tests run against the supported database engine.
6. Global password reset and cross-tenant session revocation are tested end-to-end.
7. Cross-tenant negative tests cover every implemented data path.
8. Critical authorisation and runtime policy tests are mandatory CI gates.
9. Secret, dependency and licence checks are configured with documented results.
10. CI reports are retained and tied to the exact source revision.
11. No Critical test failure or unresolved Critical security defect remains.
12. Test owners and reviewers have approved the evidence.

**This is acceptance of the test foundation, not production approval.** Production requires separate operational, security, privacy/legal and mobility-domain safety approvals.

## 22. Initial implementation backlog

Recommended implementation order:

| Order | Work item | Dependency | Completion evidence |
|---:|---|---|---|
| 1 | Select test framework and runner | Language/runtime decision | ADR and minimal passing sample test |
| 2 | Add test configuration and fixtures | Repository structure | Reproducible local test command |
| 3 | Manifest schema test suite | Manifest schema | Positive/negative validation report |
| 4 | Database migration test harness | Supported PostgreSQL version | Clean migration test report |
| 5 | Identity and recovery unit tests | Identity service implementation | Identity test report |
| 6 | Authorisation and tenant isolation tests | Permission/data-access implementation | Negative security test report |
| 7 | API contract validation | OpenAPI contract | Lint and contract test report |
| 8 | Registry lifecycle tests | Registry implementation | Lifecycle and immutability report |
| 9 | Runtime policy and sandbox tests | Runtime implementation | Isolation and policy report |
| 10 | CI required checks | Test suites above | Successful CI run tied to commit |
| 11 | End-to-end and resilience suites | Integrated services | E2E and recovery evidence |
| 12 | Release evidence bundle | All required suites | Reviewed release-candidate record |

Do not mark a work item complete merely because its test file has been created; the tests must execute against the intended implementation.

## 23. Relationship to governing AXIS documents

- `docs/engineering/AXIS-MIB-005-v5.0.md` — Master Implementation Blueprint.
- `standards/skill-manifest/skill-manifest.schema.json` — Universal Skill Manifest schema.
- `services/identity/migrations/001_initial_identity_registry.sql` — proposed identity database migration.
- `standards/api-contracts/openapi.yaml` — proposed API contract.
- `docs/security/PHASE-1-SECURITY-AND-THREAT-MODEL.md` — Security Architecture and Threat Model.
- `tests/acceptance/PHASE-1-ACCEPTANCE.md` — Phase 1 acceptance criteria.

In case of conflict, the approved architecture and acceptance criteria must be reconciled through a documented change. This test strategy does not silently change product policy or security requirements.

## 24. Final statement

AXIS Phase 1 testing must be built as a repeatable engineering capability integrated into the development lifecycle. Passing evidence must be tied to actual code and an exact commit. Until the test suites and CI runs exist and are reviewed, the automated testing strategy remains **proposed and not yet demonstrated**.

**Document end.**
