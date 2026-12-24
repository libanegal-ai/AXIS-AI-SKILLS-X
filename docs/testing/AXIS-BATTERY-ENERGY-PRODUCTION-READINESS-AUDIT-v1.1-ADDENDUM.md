# AXIS Battery & Energy — Production Readiness Audit v1.1 Addendum

- Date: 24 December 2026
- Applies to: [Production Readiness Audit v1.0](./AXIS-BATTERY-ENERGY-PRODUCTION-READINESS-AUDIT-v1.0.md)
- Repository: `libanegal-ai/AXIS-AI-SKILLS-X`
- Status: internal engineering authorisation recorded as user-declared; production approval remains blocked.

## 1. Ownership and engineering authorisation

The project owner has explicitly stated in the project conversation that they and/or Axis Ledger Lab Ltd own the intellectual-property rights to the 16 AXIS Battery & Energy Skills and authorise internal engineering work.

This addendum records that statement as a **user-declared ownership and internal engineering authorisation**. It is not an independent legal verification, chain-of-title review, assignment record, or licence opinion.

Accordingly:
- Internal inspection, testing, refactoring and engineering work on the 16 Skills may proceed under the project owner's stated authorisation.
- The repository's existing rights notices and manifest flags are not silently changed by this declaration.
- Public release, marketplace listing, sublicensing, customer delivery and other external commercial distribution remain gated on an appropriate written rights record being placed in the repository and reviewed.
- Third-party dependencies, datasets, standards-derived material, OEM specifications and externally sourced examples require their own documented rights basis; project ownership does not automatically confer rights over third-party material.

## 2. Engineering verification workflow added

A unified GitHub Actions matrix has been added at:

`.github/workflows/axis-battery-skills-production-matrix.yml`

It is configured to run each of the 16 package test suites independently on Python 3.12, and to parse each package's manifest, input schema, output schema and synthetic example as JSON. The workflow uses read-only repository permissions and does not require secrets.

Important scope limitation: JSON parsing does **not** validate JSON Schema semantics against a formal schema dialect. The workflow also does not establish test coverage, predictive accuracy, battery safety, hardware interoperability, security assurance or production readiness. Those require separate gates and evidence.

## 3. Revised gate interpretation

| Gate | Updated status |
|---|---|
| Owner-declared authority for internal engineering | **RECORDED — user-declared** |
| Independent verification of ownership / chain of title | Not performed |
| Third-party rights and dependency clearance | Not yet evidenced for every artefact |
| External commercial distribution rights record | **BLOCKED pending documented rights record** |
| 16-package automated test execution | **PASSED — 16/16** on run `51628307745` (exact run evidence linked below) |
| JSON Schema dialect validation | Validator and repository-wide CI gate added; execution result for the new gate still pending |
| Chemistry/application and laboratory validation | **BLOCKED** |
| Hardware/BMS/OEM/charger interoperability | **BLOCKED** |
| Independent security and privacy review | **BLOCKED** |
| Staging acceptance and production operations | **BLOCKED** |
| Production release approval | **BLOCKED — 0/16 approved** |

## 4. Safety and claims boundary

The 16 Skills remain decision-support and evidence-workflow components. They do not replace a BMS, battery protection electronics, OEM safety controls, charger safeguards, certified test equipment or qualified human judgement. No generic universal battery safety threshold or unvalidated predictive-accuracy claim may be introduced.

## 5. Evidence discipline

A successful matrix run will demonstrate only that the selected JSON files parse and the 16 package Python unit-test commands complete successfully on that commit. It will not, by itself, promote any package to production-grade status.

## 6. CI evidence recorded

The following GitHub Actions runs were inspected:

- **16/16 package matrix:** run [51628307745](https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51628307745) — all 16 package jobs completed successfully.
- **Battery package conformance:** run [51628672289](https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51628672289) — conformance job completed successfully.
- **All-16 matrix:** run [51628679557](https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51628679557) — completed successfully.

These are automated repository checks only. They are not independent domain validation, cybersecurity assurance, regulatory approval or operational production acceptance.

## 7. Additional repository-wide validation gate

The CI workflow now includes a separate repository-wide conformance job that installs the pinned JSON Schema validator from `requirements-battery-ci.txt` and runs `scripts/validate_battery_energy.py`. The validator checks:
- expected package count and required package artefacts;
- supported manifest structures, execution restrictions and callable entrypoints;
- JSON Schema Draft 2020-12 schema validity;
- the Python unit-test suite for each package.

The expanded job was added after the successful runs listed above. Its own execution result has not yet been verified; therefore schema validation is not marked passed.

## 8. Production release gate checklist

No package may be promoted to production-approved until its evidence pack includes, at minimum:

1. **Rights and supply chain:** documented chain of title or owner authorisation suitable for the release, third-party licence inventory, dependency review and SBOM.
2. **Engineering quality:** all package tests, schema validation, static analysis, type checks where applicable, coverage thresholds and reproducible build evidence.
3. **Security:** threat model, tenant-isolation tests, secrets handling, dependency vulnerability review, signed build artefacts, independent penetration test and remediation closure.
4. **Battery-domain validation:** chemistry- and application-specific requirements, representative datasets with documented rights, measurement traceability, calibrated test equipment, qualified laboratory/engineering review and documented limitations.
5. **Interoperability:** controlled tests against authorised BMS, OEM, charger and fleet interfaces; no bypass or replacement of protective controls.
6. **Operational readiness:** staging acceptance, monitoring and alerting, incident response, backup/restore and disaster-recovery rehearsal, rollback plan and support ownership.
7. **Release governance:** named accountable approvers, exact immutable release commit/image digest, signed evidence records and change-control approval.

The above gates must be evaluated per Skill and per supported battery chemistry/application where relevant. A shared CI pass cannot substitute for a domain-specific acceptance record.

## 9. Security automation added

A dedicated workflow has been added at `.github/workflows/axis-battery-security.yml`:

- **Dependency audit:** runs `pip-audit` against the declared CI requirements file. This covers only the dependencies declared in that file; it is not a complete software bill of materials or audit of every runtime/transitive dependency used by every service.
- **CodeQL:** runs GitHub CodeQL Python static analysis in no-build mode. Findings require triage and remediation; a clean scan is not a penetration test or security certification.

The workflow has been committed, but its execution result has not yet been verified. Security approval remains blocked pending completed scans, full dependency/SBOM inventory, threat modelling, tenant-isolation testing, secrets review and independent penetration testing.


## 10. SBOM automation added

A repository workflow has been added at `.github/workflows/axis-battery-sbom.yml`. It invokes Syft through the Anchore SBOM Action to generate an SPDX JSON inventory and upload it as a workflow artifact when relevant Battery & Energy source or dependency files change, or when manually dispatched.

**Evidence status:** workflow committed in `6c2e3fc68a9f583a134f12dc9da83ca37a11975b`. An SBOM artifact has not yet been generated and inspected at the time of this update. The workflow's successful execution, completeness of detected packages, licence interpretation and provenance still require review. This automation is not a legal licence opinion or proof of chain of title.

Security workflow evidence: the earlier run [51629097778](https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51629097778) completed successfully for both the declared CI dependency audit and CodeQL Python analysis. A later run [51629203338](https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51629203338) was still in progress at the last check; do not treat that later commit as security-cleared until its run completes and is reviewed.


## 11. SBOM generation result and tenant-isolation code review

The SBOM workflow completed successfully on run [51629469660](https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51629469660). GitHub reports one artifact:

- Artifact: `axis-battery-sbom-spdx`
- Format: SPDX JSON
- Artifact ID: `17786380375`
- Size: 18,557 bytes
- SHA-256 digest reported by GitHub: `7bdf34e97f49cc2de9e6e6741a2139899836581701ebccb11b141cd8e2589d60`
- Expiry: 2027-03-24

The workflow result and artifact existence are verified. The SPDX document still requires content review, reconciliation against all deployable/runtime dependency sources, licence/notice review and retention in the release evidence pack. A generated inventory is not proof of complete dependency discovery or licence rights.

The latest security workflow for commit `f1e701756c8aebe2d6024c27c210cda7ceb7c647`, run [51629203338](https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51629203338), completed successfully: CodeQL Python analysis and the declared CI dependency audit both passed.

A source review of the Battery API and PostgreSQL repository found tenant identifiers passed from the authenticated principal into repository calls; repository reads and writes shown in the reviewed implementation include tenant predicates, and the transaction adapter is required to establish trusted tenant context. Existing unit tests exercise tenant mismatch rejection, invalid tenant rejection, tenant-scoped SQL and audit append behaviour. These are useful code-level controls and unit-test evidence only. They do not demonstrate real PostgreSQL row-level security, concurrent cross-tenant isolation, connection-pool context reset, deployment IAM configuration or an independent penetration test. Those remain open acceptance tests.

## 12. Evidence reconciliation — 24 December 2026

This section supersedes the earlier pending-status statements in Sections 9 and 10 where later workflow evidence is now available.

### 12.1 Security workflow status

The dedicated security workflow run [51629203338](https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51629203338) completed successfully on commit `f1e701756c8aebe2d6024c27c210cda7ceb7c647`. Both jobs passed: the declared CI dependency audit and CodeQL Python static analysis. This result does not expand the dependency-audit scope beyond `requirements-battery-ci.txt`, and does not constitute a penetration test or independent security assurance.

### 12.2 SBOM artifact access and review boundary

The SBOM workflow [51629469660](https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51629469660) completed successfully and GitHub reports the SPDX artifact and digest recorded in Section 11. The artifact-list metadata was independently retrieved. The available GitHub connector can return UTF-8 text but does not provide binary artifact download/content extraction; consequently the SPDX JSON payload itself has not been parsed in this review. Do not describe its package entries, licence expressions, dependency completeness or vulnerability status as inspected.

The workflow scans the repository root, so its output is a repository-wide SBOM rather than a battery-only dependency inventory. Before release, download and inspect the artifact, validate SPDX structure, reconcile package entries against every deployable service and runtime lock/requirements file, and record package URLs, versions, declared/concluded licence fields and provenance. Resolve unknown or conflicting licence expressions manually.

### 12.3 Battery Skill licence-file inventory

The repository tree contains a `LICENSE` file in each of the 16 Battery & Energy Skill directories. This confirms file presence only. The legal identity of each licence, consistency between each file and its manifest metadata, copyright/author provenance, third-party notices, compatibility with the intended distribution model and chain-of-title evidence have not yet been legally reviewed. File presence is not proof that the content is an appropriate licence or that all embedded materials are distributable.

### 12.4 Remaining acceptance work

- Parse and review the SPDX artifact and reconcile all runtime dependency sources.
- Review all 16 Battery Skill licence texts and manifests, plus third-party notices and source provenance.
- Run live PostgreSQL RLS tests covering cross-tenant reads/writes, transaction rollback, connection-pool reuse and tenant-context reset under concurrent sessions.
- Complete OIDC/KMS or HSM configuration review, secrets rotation and production IAM checks.
- Complete independent penetration testing and close findings.
- Complete chemistry/application-specific laboratory validation and authorised BMS/OEM/charger interoperability testing.
- Complete staging acceptance, backup/restore and disaster-recovery rehearsal, monitoring, alerting and rollback validation.

**Release decision remains unchanged:** no Battery & Energy Skill is production-approved on the basis of the evidence in this addendum. Automated CI success and SBOM artifact generation are necessary evidence inputs, not production release approval.

## 13. Live PostgreSQL tenant-isolation CI gate added

A dedicated workflow was added at `.github/workflows/axis-battery-live-tenant-isolation.yml`. It provisions an ephemeral PostgreSQL 16 service in GitHub Actions and executes `services/infrastructure-persistence/tests/integration/live_signed_two_tenant_rls.sql` with `ON_ERROR_STOP`. The test script exercises signed tenant contexts, tenant A/B row visibility, cross-tenant write rejection, invalid-signature fail-closed behaviour, FORCE ROW LEVEL SECURITY and application-role RLS bypass restrictions.

Workflow run [51629792938](https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51629792938) was created by commit `755384f9bca4a91179093c48bd13708dbea7123b`. At the time of this audit update, GitHub reported the run as queued; no pass/fail result is claimed. Inspect the run and remediate any SQL or migration failures before relying on this gate.

This is an isolated CI database test, not a production database deployment, independent penetration test, full identity-platform RLS certification, or concurrent connection-pool isolation assessment.

## 14. Live tenant-isolation result and release-evidence automation

### 14.1 Live PostgreSQL CI result

The dedicated PostgreSQL 16 workflow [51629792938](https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51629792938) has now completed successfully. GitHub reports the job `Real PostgreSQL signed-context two-tenant RLS` as `success`. The executed SQL test covers signed tenant A/B contexts, tenant-scoped row visibility, cross-tenant insert rejection, invalid-signature fail-closed behaviour, FORCE RLS and a non-superuser/non-BYPASSRLS application role.

This is meaningful live-database CI evidence for the two infrastructure-persistence tables covered by that SQL test. It is not proof that every AXIS table/service has equivalent policies, nor a test of production IAM, OIDC provider integration, connection-pool concurrency, independent penetration testing or deployed runtime configuration.

### 14.2 Rights inventory and SBOM validation automation added

Added `scripts/audit_battery_release_evidence.py` to inventory all 16 Battery Skill manifests and rights notices. It requires explicit pending rights status and `commercialUseAllowed=false` until formal release approval. The output is an evidence inventory, not a legal opinion and not a licence grant.

Updated `.github/workflows/axis-battery-sbom.yml` to validate the generated SPDX JSON syntax and upload a separate `axis-battery-release-rights-inventory` artifact. The workflow change is committed, but its new run must complete before the new validation and inventory artifact are considered passed/available.

### 14.3 Release decision and external dependencies

The repository intentionally retains draft status and commercial-use prohibition while rights are pending. A source-code change cannot create missing legal permissions, independent laboratory evidence, hardware access, production credentials, a real OIDC/KMS deployment, or third-party assurance. These must be supplied and accepted through controlled release governance.

**Current decision: NOT APPROVED FOR PRODUCTION OR COMMERCIAL DISTRIBUTION.** The live PostgreSQL CI gate is passed for its stated scope; the full production release gates remain open until evidence listed in Sections 12 and 13 and the per-Skill release checklist are completed.

## 15. Local 16-Skill prototype

A local-only developer prototype has been added under `prototype/`. It exposes all 16 existing Battery & Energy package entrypoints through a browser interface and local JSON API. Requests are validated against each package's Draft 2020-12 input schema before execution. The prototype registry/import/schema CI workflow completed successfully:

- Prototype conformance run: [51630273263](https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51630273263) — success.
- Battery 16-Skill prototype workflow: [51630278828](https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51630278828) — success.

Run instructions and limitations are in `prototype/README.md`. The prototype binds to `127.0.0.1` only, has no authentication, persistence, external network access, hardware control or production deployment. It is suitable for local demonstration and synthetic/authorised test inputs only.

The prototype CI result confirms registry coverage, importability and input-schema validity. It does not demonstrate that every Skill has been functionally exercised against representative battery datasets or validated by qualified laboratories. Each Skill remains draft and not approved for commercial distribution or production.

Additional end-to-end prototype smoke-test result: [run 51630615167](https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51630615167) completed successfully after installing the pinned CI schema-validation dependency. The test executes each of the 16 package-provided synthetic fixtures through its registered entrypoint and asserts a structured result. This is functional smoke coverage on synthetic fixtures, not chemistry-specific field validation, independent lab validation, hardware integration or production approval.

## 16. Battery & Energy MVP composition baseline

### 16.1 Delivered repository components

The MVP foundation now includes:
- a same-origin browser dashboard listing all 16 Battery Skills with descriptive labels;
- a WSGI API facade with per-operation permission checks and no-store responses;
- an OIDC authenticator adapter that delegates JWT/JWKS cryptography and authoritative account, tenant-membership and permission lookups to trusted host providers;
- a host composition root that wires the fixed 16 Skill adapters, service, orchestrator and API;
- Draft 2020-12 input-schema validation before every runtime Skill invocation;
- a PostgreSQL pool transaction adapter, signed tenant/actor transaction context, durable audit writer and tenant-scoped evidence-reference authorizer;
- a database migration that changes all five battery data tables to use the cryptographically verified axis_current_tenant_id() RLS context;
- an Nginx same-origin gateway template with request-size and rate limits.

The dashboard restricts the API base to the same-origin /v1/battery path so it cannot forward a bearer token to an arbitrary origin. The browser keeps the short-lived token in page memory rather than local storage.

### 16.2 Verified CI evidence

- Battery API, OIDC authentication, host composition, repository adapter and signed transaction context tests: [51631991492](https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51631991492) — success.
- Ordered identity and battery PostgreSQL migrations, signed-context policy inspection, and live two-tenant battery row-isolation/cross-tenant-write tests: [51631951076](https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51631951076) — success.
- Battery integration and schema-validated 16-Skill adapter tests: [51631405199](https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51631405199) — success.
- Local 16-Skill prototype synthetic-example smoke tests: [51630615167](https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51630615167) — success.

The PostgreSQL live test runs on an ephemeral PostgreSQL 16 instance and proves the stated tenant-row isolation behaviour for the tested battery tables and role. It is not a full production IAM assessment or an independent penetration test.

### 16.3 Deployment status and open host dependencies

**MVP composition code and CI baseline: implemented. Public or production deployment: not performed.**

The repository still needs deployment-specific provision and acceptance of:
1. a real OIDC issuer, audience, JWKS transport and authoritative account/membership/permission data stores;
2. a real KMS-backed HMAC key provider and rotation/revocation procedure;
3. a PostgreSQL pool/driver, restricted runtime database role and DBA-approved migration execution;
4. controlled object storage and independently computed evidence digests (the current API registers metadata only);
5. HTTPS termination, DNS, secrets management, monitoring, backup/restore, incident response and operational ownership;
6. representative authorised battery datasets, chemistry/application validation, calibrated equipment and qualified engineering/laboratory review;
7. independent security review and penetration testing.

No credentials, production key, real issuer, database DSN, storage account, cloud environment or hardware access have been invented or committed. The gateway file is a template, not a running service.

**Release decision remains NOT APPROVED FOR PRODUCTION OR COMMERCIAL DISTRIBUTION.** The MVP code can be exercised in a controlled developer/staging environment once the host dependencies above are provisioned and reviewed.

## 17. Latest 16-Skill conformance and release-evidence artifacts

The repository-wide Battery Skills production matrix run [51629203328](https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51629203328) completed successfully: all 16 named Skill package jobs and the repository-wide manifest/schema validator passed.

The latest Battery API/dashboard conformance run [51631991492](https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51631991492) completed successfully. The live PostgreSQL two-tenant RLS run [51631951076](https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51631951076) completed successfully.

The latest SBOM workflow run [51631991413](https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51631991413) completed successfully and uploaded:
- `axis-battery-sbom-spdx`: 19,320 bytes; artifact SHA-256 `c35f124b7f29f391301225270cccc834f7d4130d774e982325f9e2f6fd46806a`.
- `axis-battery-release-rights-inventory`: 926 bytes; artifact SHA-256 `df8471cb24eb5376bf3dc2675afe8fe15a40fd2e01d562110108c482dae64c19`.

The workflow runs JSON syntax validation on both generated files. The SPDX SBOM is generated with `path: .`, so it is a repository-wide SBOM, not a battery-only dependency SBOM. Artifact metadata and successful generation are confirmed; the artifact payloads have not been independently downloaded, parsed or reviewed in this audit.

The rights inventory script explicitly labels itself as an evidence inventory, not a legal opinion. It records the 16 manifest rights markers, whether a LICENSE notice exists, and whether commercial use remains explicitly disabled. A present LICENSE file or rights marker is not proof of ownership, chain of title, third-party licence compatibility or permission for commercial distribution. Legal review and documented rights approval remain release gates.

The release state is unchanged: prototype/MVP code and specified automated tests are implemented; production deployment and commercial release remain blocked pending the host, legal, security, operational and battery-domain gates in Section 16.
