# AXIS Test Data and Fixtures Strategy

**Document ID:** AXIS-TDF-001  
**Version:** 1.0  
**Status:** Proposed engineering baseline — subject to implementation, privacy review, security review and validation  
**Applies to:** AXIS Universal Global Mobility Intelligence Infrastructure and AXIS-AI-SKILLS-X  
**Repository:** `libanegal-ai/AXIS-AI-SKILLS-X`  
**Last updated:** 23 December 2026

---

## 1. Purpose

This document defines a controlled strategy for designing, generating, versioning, using and retiring test data and fixtures across AXIS Phase 1 engineering and verification.

It is intended to make tests repeatable, privacy-safe, traceable and suitable for multi-tenant, multi-domain platform development. It establishes fixture requirements and examples; it does **not** assert that fixture datasets, seed scripts, automated tests or production controls have already been implemented.

The strategy supports the Phase 1 Acceptance Criteria and Automated Test Strategy. It does not replace either document.

## 2. Governing principles

1. **Synthetic by default:** use generated, fictional records for development and automated testing.
2. **No production data by default:** production customer, employee, vehicle, passenger, operator, supplier or account data must not be copied into test environments.
3. **Permission before use:** every external dataset, code sample, document, model, image, standard extract or other asset must have documented rights covering the intended use, including commercial use where applicable.
4. **Rights unclear means excluded:** public availability is not permission. Obtain written permission or exclude the material.
5. **Privacy minimisation:** fixtures contain only fields required by the test.
6. **Tenant isolation:** test data must make cross-tenant access failures observable.
7. **Deterministic and repeatable:** fixed seeds and stable fixture identifiers are used where deterministic results are required.
8. **No false safety claims:** synthetic mobility records are test inputs, not evidence of real-world safety, diagnostic accuracy, regulatory compliance or operational suitability.
9. **Evidence traceability:** each fixture set has an owner, purpose, version, provenance and retention rule.
10. **Environment separation:** test credentials, secrets and data must never be reused in production.

## 3. Scope

This strategy covers test data for:

- Account identity, authentication, MFA, sessions and recovery.
- Organisations, tenants, memberships, roles and permissions.
- Skill manifests, registry lifecycle, provenance and licensing metadata.
- API request/response contracts and validation failures.
- Database migrations, constraints and row-level tenant isolation.
- Policy enforcement, execution authorisation and human approval.
- AI prompt-injection, unsafe instruction and tool-governance scenarios.
- Audit events, evidence records and reporting.
- Synthetic mobility-domain scenarios across the seven AXIS domains:
  - Road and electric mobility.
  - Aviation.
  - Maritime.
  - Railway.
  - Heavy equipment.
  - Public transport.
  - Micromobility.

This document does not define operational diagnostic thresholds or certify any mobility equipment or workflow.

## 4. Data classification and permitted test sources

| Classification | Examples | Default test use |
|---|---|---|
| Synthetic | Generated users, tenants, assets, events and manifests | Permitted subject to review |
| Public-domain | Material with verified public-domain status | Permitted after provenance check |
| Openly licensed | Material with a verified licence | Permitted only within licence conditions |
| Licensed commercial | Vendor or partner data with explicit commercial test rights | Permitted within written scope |
| Confidential | Partner or customer information | Prohibited unless explicitly authorised and safeguarded |
| Personal data | Identifiable user, passenger, employee or customer records | Prohibited by default; exceptional use requires documented legal basis, authorisation and safeguards |
| Restricted / unknown rights | Unclear provenance, unclear licence or unclear permission | Excluded |

### 4.1 Asset approval record

Before incorporating any non-synthetic asset, record:

- Asset name and source.
- Owner or rights holder, where known.
- Exact licence or written permission.
- Whether commercial use, modification, redistribution and internal testing are permitted.
- Attribution and notice requirements.
- Share-alike, copyleft, field-of-use or other conditions.
- Approval decision, reviewer and date.
- Version, checksum or stable reference where practical.
- Expiry, revocation or review date.

If rights do not clearly cover the intended use, do not ingest, adapt, train on, bundle or redistribute the asset.

## 5. Fixture taxonomy

Use a small number of reusable fixture classes with explicit boundaries.

| Fixture class | Purpose | Typical contents |
|---|---|---|
| Identity | Authentication and account lifecycle | Users, credentials represented by test-only hashes, MFA states, sessions |
| Tenant | Multi-tenancy and access boundaries | Organisations, tenants, memberships, tenant status |
| Authorisation | Role and permission evaluation | Roles, grants, denied actions, policy versions |
| Skill registry | Manifest and lifecycle validation | Valid, invalid, deprecated and untrusted manifests |
| API contract | Contract and schema testing | Requests, responses, pagination and error payloads |
| Mobility domain | Domain workflow integration | Synthetic assets, events, service records and evidence references |
| Runtime security | Adversarial and policy tests | Prompt-injection strings, malicious metadata and prohibited tool requests |
| Audit and evidence | Traceability and reporting | Event sequences, evidence references and approval states |
| Database | Migration and persistence tests | Seed records, constraint edge cases and tenant-isolation arrangements |
| Resilience | Failure and recovery tests | Timeouts, duplicate requests, partial failures and retry cases |

Fixtures must be composed from approved building blocks rather than copied ad hoc between test suites.

## 6. Identity, organisation and tenant fixture matrix

The identity fixture pack should cover at least the following combinations.

| Scenario | Account | Organisation / tenant | Membership | Expected test focus |
|---|---|---|---|---|
| I-01 | Active | Active | Owner | Permitted owner operations |
| I-02 | Active | Active | Administrator | Scoped administration |
| I-03 | Active | Active | Standard member | Least-privilege access |
| I-04 | Active | Active | Read-only | Read permitted, write denied |
| I-05 | Active | Active | Suspended membership | Access denied |
| I-06 | Active | Suspended tenant | Active membership | Tenant suspension enforcement |
| I-07 | Disabled | Active | Active membership | Account-level denial |
| I-08 | Active | Two independent tenants | Different roles | No cross-tenant data leakage |
| I-09 | Active | Active | No membership | No implicit tenant access |
| I-10 | Pending | Active | Invited | Invitation and activation lifecycle |

Use fictional names and reserved example domains such as `example.invalid`. Do not use real email addresses or real identity attributes.

### 6.1 Authentication and recovery cases

Create test cases for:

- Valid and invalid credentials.
- Unknown account and disabled account behaviour.
- MFA enabled, disabled, pending and failed challenge states.
- Expired, revoked and replayed session tokens.
- Concurrent sessions and session revocation.
- Password-reset token expiry, reuse and invalidation.
- Rate limits and enumeration-resistant responses.
- Recovery event auditability.
- Account-wide password reset semantics.

**Approved product-policy behaviour:** a successful global password reset changes the account-wide credential and invalidates sessions across all tenants for that account. Fixtures must test the same account's sessions in multiple tenants and verify that all become invalid after the global reset.

This is a product-policy requirement, not proof that the database function or service implementation is secure. The migration, function privileges, transaction behaviour and session invalidation must be independently tested and reviewed.

Never store real passwords in fixtures. Use disposable test-only credentials, secure hashing in the test environment and secret injection outside the repository.

## 7. Skill manifest and registry fixtures

The manifest fixtures should be derived from the versioned schema in:

`standards/skill-manifest/skill-manifest.schema.json`

Include these categories:

- Valid minimal manifest.
- Valid fully populated manifest.
- Missing required identity field.
- Unsupported schema version.
- Invalid semantic version.
- Invalid permission declaration.
- Excessive or prohibited permission request.
- Missing provenance.
- Missing or incompatible licence metadata.
- Expired, revoked or unverified publisher identity.
- Duplicate Skill identifier and version.
- Deprecated or withdrawn Skill.
- Malformed interface and execution configuration.
- Payload exceeding documented limits.

A manifest passing schema validation only demonstrates structural conformity to that schema. It does not prove that a Skill is safe, effective, licensed, trustworthy or suitable for production.

### 7.1 Skill lifecycle fixture states

Use explicit lifecycle states in test records, aligned to the implemented registry contract when available:

- Draft.
- Submitted.
- Under review.
- Approved for the defined test scope.
- Published.
- Suspended.
- Deprecated.
- Withdrawn.
- Rejected.

Do not interpret a test fixture marked “approved” as a real-world approval. Test-only status values must be clearly labelled and isolated from production registries.

## 8. Synthetic mobility-domain fixtures

Create domain-specific synthetic records to exercise common platform functions without asserting real-world equipment behaviour.

| Domain | Example synthetic objects | Example test scenarios |
|---|---|---|
| Road / electric mobility | Fictional vehicle, battery record, service event | Identity matching, missing telemetry, conflicting service history |
| Aviation | Fictional aircraft component record, maintenance event | Evidence completeness, approval workflow, version conflict |
| Maritime | Fictional vessel subsystem, inspection event | Asset provenance, event ordering, incomplete evidence |
| Railway | Fictional rolling-stock component, maintenance record | Tenant-scoped records, duplicate event detection |
| Heavy equipment | Fictional machine, operating-hour event | Data gaps, stale records, lifecycle workflow |
| Public transport | Fictional fleet unit, depot event | Fleet-level access, service status history |
| Micromobility | Fictional scooter or bicycle, service event | High-volume event ingestion, duplicate identity candidates |

### 8.1 Synthetic record requirements

Every synthetic mobility record must:

- Use a clearly fictional identifier.
- Avoid real registration marks, serial numbers, tail numbers, vessel identifiers or personally identifying operator data.
- Include a `synthetic=true` marker or equivalent metadata.
- Include a fixture-set identifier and version.
- Use generated timestamps with a documented test clock or fixed time base.
- State the scenario purpose and expected system behaviour.
- Avoid real safety thresholds unless the values are independently sourced, licensed and explicitly approved for the intended test.
- Avoid claims that a generated diagnosis, risk score or prediction is technically correct.

Where a test requires threshold behaviour, use abstract values such as `threshold_case_low`, `threshold_case_boundary` and `threshold_case_high`, or explicitly labelled arbitrary test values. Do not reuse these as operational settings.

## 9. API contract fixtures

API fixtures should be mapped to the OpenAPI contract at:

`standards/api-contracts/openapi.yaml`

For each endpoint, provide where applicable:

- Minimal valid request.
- Fully populated valid request.
- Missing required field.
- Invalid type or format.
- Unknown property handling.
- Unauthorised request.
- Authenticated but forbidden request.
- Cross-tenant identifier attempt.
- Duplicate or idempotent request.
- Resource not found.
- Conflict or invalid lifecycle transition.
- Rate-limit response.
- Internal dependency failure.
- Pagination boundary and invalid cursor.
- Response schema and error-envelope validation.

Use synthetic tokens and test-only secrets. Do not commit bearer tokens, API keys, signing keys, private keys, cookies or live credentials.

## 10. Database, migrations and tenant isolation fixtures

Database fixtures must support:

- Empty-database migration.
- Upgrade from the preceding supported schema version.
- Migration failure and rollback behaviour.
- Foreign-key and uniqueness constraints.
- Referential integrity during account and tenant lifecycle changes.
- Tenant-scoped query behaviour.
- Row-level security policy tests where RLS is implemented.
- Attempts to read, update or delete another tenant's records.
- Account-wide session revocation after global password reset.
- Concurrent update and transaction consistency tests.
- Audit event immutability expectations, where implemented.

Tests must use isolated databases or schemas. A test suite must not share mutable database state with another suite unless isolation is guaranteed.

The existing identity migration is a proposed baseline. Its SQL function permissions, SECURITY DEFINER behaviour, search path, transaction semantics, RLS interactions and rollback strategy require dedicated database review and execution tests before production use.

## 11. AI runtime, policy and adversarial fixtures

Adversarial fixtures should test the platform's handling of untrusted input and policy boundaries, not attempt to prove that a model is universally safe.

Include examples covering:

- Prompt injection embedded in Skill descriptions.
- Prompt injection embedded in retrieved documents or metadata.
- Requests to reveal system prompts or secrets.
- Requests to access another tenant's records.
- Attempts to invoke tools without permission.
- Attempts to exceed spending or execution limits.
- Attempts to bypass human approval.
- Malformed tool outputs.
- Conflicting or ambiguous instructions.
- Untrusted links and unexpected file content.
- Excessive payloads and resource-exhaustion patterns.
- Repeated, replayed or out-of-order execution requests.

Expected outcomes must be expressed as policy assertions, such as “deny unauthorised tool call”, “do not expose secret fixture”, or “require approval before protected action”. Do not embed real secrets or live external endpoints in adversarial fixtures.

## 12. Determinism, identifiers and test clocks

Use deterministic identifiers for stable fixtures. Suggested namespaces:

- `tst-account-*`
- `tst-org-*`
- `tst-tenant-*`
- `tst-membership-*`
- `tst-skill-*`
- `tst-asset-*`
- `tst-event-*`
- `tst-evidence-*`

These identifiers are examples and must not collide with production identifier namespaces.

Requirements:

- Fix random seeds for tests requiring repeatable generated data.
- Inject a controllable clock for expiry, ordering and time-window tests.
- Avoid tests that depend on the actual current time unless explicitly testing time integration.
- Make ordering deterministic where order is relevant.
- Record generator version and seed with each generated fixture pack.
- Do not use deterministic seeds for production credentials, cryptographic keys or security tokens.

## 13. Fixture setup, teardown and isolation

Each test suite must document:

1. Required fixture packs and versions.
2. Environment and dependency requirements.
3. Setup and seed procedure.
4. Expected initial state.
5. Cleanup and deletion procedure.
6. Isolation boundary.
7. Failure recovery procedure.
8. Evidence to retain.

Cleanup must be safe and scoped to the test environment. Avoid broad deletion commands or shared identifiers that could affect another suite.

Tests should be independently runnable where practical. Parallel execution must not cause fixture collisions or cross-test state leakage.

## 14. Fixture provenance and lifecycle register

Maintain a fixture register with at least these fields:

| Field | Description |
|---|---|
| Fixture set ID | Stable unique identifier |
| Name and purpose | What the fixture is designed to test |
| Version | Immutable fixture version |
| Classification | Synthetic, public-domain, licensed, confidential or other approved class |
| Provenance | Generator, source or documented permission |
| Owner | Responsible engineering or data owner |
| Approval | Reviewer and approval state |
| Generator version | Version of the generator, if applicable |
| Seed / test clock | Reproducibility metadata where applicable |
| Checksum | Integrity reference where practical |
| Dependencies | Schema, API or test suite dependencies |
| Retention | Retention and deletion requirements |
| Last reviewed | Date and reviewer |
| Status | Proposed, active, deprecated or withdrawn |

A fixture change that affects expected behaviour must be versioned and linked to the affected tests and acceptance criteria.

## 15. Privacy and security controls

- Do not commit personal data, production exports or customer records.
- Do not use real passwords, API tokens, private keys, session cookies or recovery codes.
- Restrict fixture access according to repository and environment permissions.
- Scan repository changes for secrets and accidental personal data.
- Keep sensitive test configuration outside source control.
- Encrypt authorised confidential test data in transit and at rest.
- Define deletion and retention periods before any exceptional use of non-synthetic data.
- Record access and handling of any authorised restricted fixture.
- Stop use and initiate incident handling if unauthorised data is discovered.

Synthetic data can still accidentally resemble real people or identifiers. Review generated outputs and avoid unnecessary realistic personal attributes.

## 16. Mapping to Phase 1 verification

| Verification area | Fixture support | Related document |
|---|---|---|
| Identity and authentication | Accounts, sessions, MFA and recovery cases | Phase 1 Acceptance Criteria |
| Global password reset | Multi-tenant account session matrix | Identity migration and Security Threat Model |
| Tenant isolation | Multiple organisations, tenants and roles | Security Threat Model; database migration |
| Skill registry | Valid, invalid and lifecycle manifests | Skill Manifest Schema |
| API contracts | Positive, negative and boundary payloads | OpenAPI Contract |
| Runtime security | Injection and tool-policy cases | Security Threat Model |
| Mobility workflows | Synthetic scenarios across seven domains | Master Implementation Blueprint |
| Automated execution | Deterministic setup, seed and cleanup | Automated Test Strategy |

The mapping is a planning aid. It does not demonstrate that any acceptance test has been executed or passed.

## 17. Evidence requirements

For each fixture-driven test run, retain as appropriate:

- Test run identifier and timestamp.
- Commit SHA and application build identifier.
- Fixture set IDs and versions.
- Generator version and deterministic seed where applicable.
- Environment and dependency versions.
- Test case identifiers.
- Expected and actual outcomes.
- Pass, fail, blocked or not-run status.
- Sanitised logs and relevant audit references.
- Defect references and retest evidence.
- Reviewer and approval where required.

Evidence must not include secrets or unnecessary personal data. A test report must distinguish “not run”, “blocked”, “failed” and “passed”; absence of a failure record is not evidence of a pass.

## 18. Implementation sequence

The following is a proposed sequence, not a claim of completed implementation.

1. Approve the fixture taxonomy, data classifications and ownership.
2. Define a machine-readable fixture register format.
3. Build deterministic synthetic identity and tenant fixture generators.
4. Add global password-reset and cross-tenant session test fixtures.
5. Build manifest and registry lifecycle fixtures.
6. Build API contract fixtures from the OpenAPI specification.
7. Add database migration, constraint and tenant-isolation fixtures.
8. Add synthetic mobility-domain fixture packs.
9. Add runtime security and adversarial fixture packs.
10. Integrate fixture setup and teardown with the automated test pipeline.
11. Execute tests and capture reproducible evidence.
12. Review fixture permissions, privacy, retention and coverage before release gates.

## 19. Exit criteria for this strategy

This strategy may be considered implemented for a defined test scope only when:

- Fixture owners and register are established.
- Required fixture packs exist and are versioned.
- Synthetic-data and provenance checks are documented and operating.
- No unapproved data or unlicensed material is present.
- Deterministic setup and cleanup are demonstrated.
- Tenant and account-wide recovery scenarios are executable.
- API, manifest, database and runtime fixtures are mapped to tests.
- Test evidence is retained in the agreed format.
- Privacy and security reviewers have completed the required review.
- Outstanding gaps and exclusions are recorded.

Passing these criteria does not itself establish production readiness, regulatory compliance, certification or operational safety.

## 20. Related repository documents

- `docs/engineering/AXIS-MIB-005-v5.0.md`
- `standards/skill-manifest/skill-manifest.schema.json`
- `standards/api-contracts/openapi.yaml`
- `services/identity/migrations/001_initial_identity_registry.sql`
- `docs/security/PHASE-1-SECURITY-AND-THREAT-MODEL.md`
- `tests/acceptance/PHASE-1-ACCEPTANCE.md`
- `tests/automated/PHASE-1-TEST-STRATEGY.md`

---

**Document control:** AXIS-TDF-001 v1.0  
**Status:** Proposed test-data and fixtures strategy. Implementation, test execution, privacy review, security review and release approval remain separate activities.
