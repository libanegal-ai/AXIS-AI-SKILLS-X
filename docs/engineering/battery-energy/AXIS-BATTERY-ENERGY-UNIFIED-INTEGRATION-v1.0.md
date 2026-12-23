# AXIS Battery & Energy Unified Integration v1.0
Document ID: AXIS-BEI-INT-001  
Status: Proposed reference integration baseline  
Date: 23 December 2026

## Objective
Unify the 16 AX-BAT Skills through a shared tenant-scoped execution envelope, asset reference, evidence references, output state model and audit contract.

## Implemented reference components
- Registry of 16 Skill IDs and package paths.
- Host-injected adapter interface; no arbitrary package execution.
- Tenant and actor context validation and explicit execute permission.
- Asset/request correlation.
- Evidence authorisation before and after adapter execution.
- Request/completion audit callbacks.
- Output-state allowlist, mandatory human review and not_verified status.
- JSON input/output schemas.
- Proposed PostgreSQL asset, evidence, Skill-run and audit tables with tenant RLS policies.

## Execution flow
1. Authenticated host supplies trusted tenant/actor context.
2. Orchestrator checks permission and registered adapter.
3. Evidence references are authorised.
4. Adapter receives a scoped execution envelope.
5. Result tenant, asset and Skill IDs are checked.
6. Returned evidence references are re-authorised.
7. Completion audit event is appended.

## Limitations
This is not yet live end-to-end integration of each Skill's internal domain logic. The 16 packages are registered, but adapters must be implemented and reviewed individually. No production database, RLS runtime validation, OIDC provider, evidence vault, KMS, BMS/OEM integrations, legal source feed or user interface is deployed. SQL is a proposed migration; test doubles do not prove production tenant isolation.

## Safety and legal controls
The integration cannot claim verified evidence, remove human review, certify compliance, authorise battery reuse/recycling, issue safety clearance or replace OEM/BMS protections. Regulatory records remain subject to qualified legal review.

## Rights
Only AXIS-authored reference code and synthetic examples are used. Third-party datasets, standards text, legal databases and connectors require documented permission for intended use.

## Release gates
Implement and test all 16 domain adapters; validate schemas against each Skill; deploy trusted identity and tenant-scoped persistence; test RLS on PostgreSQL; deploy append-only audit and evidence access controls; complete independent security/privacy review; obtain qualified legal approval of the register; validate authorised OEM/BMS/charger/test-lab integrations before enabling them.
