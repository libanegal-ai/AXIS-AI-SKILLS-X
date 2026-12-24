# AXIS Battery & Energy Skills — Zero-Cost Engineering Track

**Date:** 2026-12-25  
**Repository:** `libanegal-ai/AXIS-AI-SKILLS-X`  
**Branch:** `production-readiness/axis-battery-skills-2026-12-25`  
**Policy:** No paid cloud resources, subscriptions, billing activation or production provisioning.

## 1. Decision

The project will proceed on a zero-cost engineering track. AWS and other paid hosting are not prerequisites for repository hardening, local development, automated tests, documentation, package validation or preparing deployment configuration.

This plan does **not** claim that a free-tier host is suitable for production. A zero-cost track can produce a tested release candidate; it cannot guarantee durable production availability, backups, managed key custody, contractual support or production-grade incident response without suitable infrastructure.

## 2. Work that can proceed at no hosting cost

1. Maintain the 16 Skill packages, manifests, schemas and lifecycle metadata.
2. Run repository CI on GitHub Actions within available account quotas.
3. Run local API, integration and migration tests using a disposable local PostgreSQL instance.
4. Keep provider integrations behind explicit interfaces: OIDC, PostgreSQL, signing/KMS, audit persistence and evidence object storage.
5. Add deterministic test doubles for local tests only; never represent them as production identity, signing or storage.
6. Generate and inspect SPDX SBOMs; audit pinned dependencies and resolve actionable findings.
7. Add unit, contract, negative-path, tenant-isolation and migration tests.
8. Keep infrastructure definitions and deployment instructions documented without applying paid resources.
9. Complete data, code, dependency, content and asset provenance/licence reviews.
10. Complete battery-domain review using lawfully usable test data and qualified reviewers.

## 3. Free local development profile

Recommended developer-only setup:

- Python environment and the repository's pinned requirements.
- Local PostgreSQL container or an already-installed local PostgreSQL instance.
- Disposable database and non-production test credentials.
- Local test OIDC issuer/JWKS fixture or deterministic verifier stub, clearly marked test-only.
- In-memory/test signing adapter, never used for production signatures.
- Local filesystem evidence adapter, never used for production evidence retention.
- GitHub Actions for repeatable CI.

Local secrets must stay in an ignored developer environment file or secret manager. Do not commit credentials, real customer data, private keys or database URLs.

## 4. Existing free hosting boundary

The inspected Render service is a reference dashboard deployment, not a verified AXIS Skills API deployment. Its configured start command points to a placeholder WSGI module, its service environment audit returned no service-level variables, and its health endpoint alone does not verify authentication, tenant isolation, database writes or Skill execution.

The free PostgreSQL instance inspected for staging is temporary and has a stated expiry of 2027-01-23. It must not hold customer data or be treated as durable production storage.

Do not change the Render start command to an assumed entrypoint. The API runtime intentionally fails closed until a trusted host factory and required adapters are configured and tested.

## 5. Free-first implementation order

### Phase A — Repository and test hardening
- Re-run all workflows against the latest branch commit.
- Resolve any CI, CodeQL, dependency or package conformance failures.
- Add tests for each Skill's required inputs, output classification, refusal/block paths and evidence provenance.
- Verify the package registry contains exactly the approved 16 Skills and rejects unknown package identifiers.

### Phase B — Local integrated runtime
- Implement a test-only host composition for local integration tests.
- Exercise API startup, request validation, identity context, tenant isolation, repository transactions, audit writes and evidence references against disposable PostgreSQL.
- Test every migration in sequence on a fresh disposable database.
- Test fail-closed behavior when any trusted adapter is missing or misconfigured.

### Phase C — Rights, safety and release controls
- Review all 16 Skill licences and all bundled materials individually.
- Preserve `draft` lifecycle and disable public commercial distribution until rights are evidenced.
- Add battery-domain review records and chemistry/application-specific validation cases.
- Ensure no Skill claims certification, accredited testing, universal safety thresholds or autonomous battery control.

### Phase D — Deployment readiness without provisioning
- Keep provider-neutral interfaces and deployment manifests in source control.
- Prepare a reproducible container build and health/readiness probes.
- Document required environment-variable names without recording values.
- Create a deployment runbook, rollback plan, backup/restore test plan and security checklist.
- Do not create paid infrastructure or enable public traffic without explicit cost and release approval.

## 6. Acceptance gates

- [ ] All CI workflows pass on the exact release candidate commit.
- [ ] Local integrated runtime tests pass against disposable PostgreSQL.
- [ ] All migrations pass on a clean database and rollback/recovery behavior is documented.
- [ ] Tenant isolation and negative authorization tests pass.
- [ ] Audit and evidence persistence tests pass.
- [ ] All 16 Skills have deterministic conformance tests.
- [ ] Dependency and SBOM review is complete.
- [ ] All 16 Skill and bundled-material rights reviews are documented.
- [ ] Battery-domain reviewers approve the intended informational/human-reviewed boundaries.
- [ ] Independent security review is complete before any production release.
- [ ] A suitable durable hosting, database, key-management and evidence-storage plan is approved before customer data or public production traffic.

## 7. Non-negotiable safety boundary

AXIS is a software intelligence and workflow layer. It does not replace a battery management system, protection electronics, manufacturer safety controls or accredited laboratories. It must not issue universal battery safety thresholds or autonomously control a battery. Outputs remain appropriately classified as informational, estimated, predictive, recommendation, verified, human-approved or blocked.

## 8. Current status

**Engineering can continue at zero hosting cost. Production is not approved.** The next engineering target is Phase A followed by Phase B. Free-tier availability, a green health endpoint or passing repository CI must never be described as production readiness.
