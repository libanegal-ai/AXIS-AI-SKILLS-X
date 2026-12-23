# AXIS Real Infrastructure Test Report v0.1.0

**Date:** 23 December 2026  
**Status:** Partial real-infrastructure verification — NOT full system, production, safety, or hardware approval.

## Executive result

AXIS has now passed two real-infrastructure checks on GitHub-hosted Linux runners:

1. A real Docker daemon built the trusted runner image from an immutable Python base-image digest and executed a Skill inside a restricted container.
2. A real PostgreSQL 16 server applied sandbox migrations 005–008 and verified the tenant Row-Level Security (RLS) boundaries using a non-owner, non-superuser, non-BYPASSRLS application role.

The repository's unit and adapter-conformance workflows also passed on the tested commit. These results do not prove every AXIS service, every database adapter, every domain integration, or physical mobility equipment.

## Real Docker execution

Workflow: `.github/workflows/axis-trusted-runner-image.yml`  
Successful run: https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51270998023

Observed evidence:
- Docker image built from `python@sha256:d348349087e79cfc52b4a3eda389c62ff9cee8f71f01cafb9e0f4e3e7eb70c14`.
- Container executed on a real Docker daemon.
- Network disabled; read-only root filesystem; non-root UID/GID 10001; all Linux capabilities dropped; no-new-privileges; PID, memory and CPU limits; bounded writable tmpfs.
- Test Skill package and input were staged into the writable tmpfs and executed by the AXIS runner.
- Runner returned the expected JSON result: `{"received":"runner-smoke-ok"}`.
- Workflow log reported: `real Docker runner smoke test passed`.

This is a real runner/container smoke test, not a complete test of the durable backend controller, hardened host configuration, production worker, or crash recovery.

## Real PostgreSQL execution

Workflow: `.github/workflows/axis-live-postgres-integration.yml`  
Successful run: https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51270961484

Observed evidence:
- PostgreSQL 16.16 service started and accepted connections.
- Migrations 005–008 applied: durable sandbox jobs, dispatch outbox, backend execution ledger, container identity, worker leases.
- Inserted and updated real job, outbox and backend execution rows.
- Verified tenant A can read its own rows.
- Switched to tenant B and verified it cannot read tenant A's rows.
- Verified FORCE ROW LEVEL SECURITY on all three tables.
- Verified the application role is neither superuser nor BYPASSRLS.
- Workflow log reported: `LIVE POSTGRES MIGRATION, CONSTRAINT, ROLE AND TENANT-RLS TESTS PASSED`.

This validates the tested sandbox schema and RLS behaviour. It does not validate all AXIS database migrations, production grants, connection-pool context reset, high-concurrency races, backup/restore, encryption, or all Python database adapters against a live server.

## Safety correction found during real-test preparation

The Docker backend lookup previously removed a stopped container before the reconciler had durably stored its output. That could destroy the only recoverable result after a worker interruption.

The lookup now preserves stopped containers and returns `cleanup_pending`; reconciliation leaves that state unresolved rather than claiming success or deleting the evidence. The following workflows passed after the correction:

- Docker backend: https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51270998112
- Sandbox reconciliation: https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51270998123
- Sandbox broker: https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51270998228
- Trusted runner plus real Docker smoke: https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51270998023

## Not yet tested on real equipment or production infrastructure

No physical equipment or external production environment was attached to these tests. The following remain unverified:

- Vehicle OBD-II/CAN adapters, EV/Hybrid BMS interfaces, battery packs, chargers and battery test benches.
- Cameras, traffic sensors, road-sign detection equipment, parking sensors and edge gateways.
- Fleet telematics, OEM systems, workshop management systems and live third-party APIs.
- Aviation, maritime, railway, heavy-equipment, public-transport and micromobility hardware.
- Live PostgreSQL integration for every road, Skills Registry and other AXIS service adapter.
- Real crash/fault injection against a persistent Docker controller and a deployed recovery worker.
- Production host isolation, rootless Docker/VM or microVM, seccomp/AppArmor/SELinux, secrets isolation, encryption, monitoring and incident response.
- Independent security, safety, regulatory, licensing and domain engineering review.

## Release boundary

**No production-readiness, safety, certification, compliance, or security-assurance claim is made.** The sandbox remains test-only. Physical battery and vehicle testing requires authorised equipment, manufacturer-approved interfaces, qualified operators, safe test procedures and recorded device/calibration details.

## Next verification stages

1. Run live PostgreSQL integration tests for the road identity, road data repository and Skills Registry migrations/adapters.
2. Add a real Docker-controller end-to-end test with persistent PostgreSQL ledger, durable backend result capture and crash/fault injection.
3. Run hardware-in-the-loop tests using authorised OBD-II/CAN, EV/Hybrid BMS simulators or approved test assets, battery analysers, cameras and edge devices.
4. Record each hardware make/model, firmware, calibration state, test fixture, operator, test data provenance, expected result, observed result and safety approval.
5. Obtain independent security and domain-specific safety reviews before any production deployment.


## Rights-aware test boundary

The repository metadata currently reports no recognised repository-level licence. Public visibility alone does not grant permission to reuse or commercially exploit unlicensed code; see GitHub's licensing guidance and the no-licence explanation: https://choosealicense.com/no-permission/.

The individual Skill package `LICENSE` files in the Battery, Foundational and Road catalogues are rights-status notices, not open-source licences. They explicitly withhold permission for copying, modification, redistribution, marketplace publication, commercial exploitation or production deployment unless the relevant rights holder provides written permission. Those Skill packages were therefore excluded from execution, packaging, adaptation and commercial-use tests in this verification.

Testing in this report is limited to AXIS service implementation and migration files maintained in this repository, with synthetic fixtures and no third-party datasets, OEM documents, vehicle records or external proprietary code. This is internal engineering evaluation only; it is not a legal opinion or a determination of ownership. The documented pg8000 BSD-3-Clause and nats-py Apache-2.0 notices permit use subject to their conditions, but those dependencies were not needed for the PostgreSQL migration/RLS test workflows described above.

Before using any Skill package beyond the rights already documented, obtain and record written permission from the relevant rights holder. Keep attribution, notices, share-alike and other licence obligations with the material where applicable.
