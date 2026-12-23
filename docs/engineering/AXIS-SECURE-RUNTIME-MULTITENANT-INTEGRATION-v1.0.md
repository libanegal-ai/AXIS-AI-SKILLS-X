# AXIS Secure Runtime Integration & Multi-Tenant Isolation v1.0

**Document ID:** AXIS-SRMTI-001  
**Version:** 1.0  
**Date:** 23 December 2026  
**Status:** Integrated reference gateway; CI validation required; production deployment not approved

## 1. Purpose

Route every Foundational 10 Skill call in the existing End-to-End workflow through SecureSkillRuntime. Bind execution and audit events to one host-authenticated tenant/actor/request context and fail closed when descriptors, contracts, grants or required approval controls are missing.

## 2. Invocation flow

1. Trusted host authenticates the caller and resolves tenant membership.
2. Host constructs an immutable ExecutionContext with tenant, actor, request, correlation, scopes, data grants and environment.
3. Gateway verifies request-context binding and exact registered sets of ten Skills, descriptors and schemas.
4. Each Skill adapter calls SecureSkillRuntime.
5. Runtime validates lifecycle, commercial rights, permissions, data classes, environment, network policy, input/output schema callback and payload bounds.
6. Runtime emits start/completion/failure audit records containing hashes rather than raw payloads.
7. Approval/rejection decisions call a host authorizer with the host context; caller-supplied approver ID/role are not treated as authenticated claims.
8. Approval decision audit must be confirmed by the host approval audit sink; otherwise approval is denied.
9. Workflow aggregates outputs and retains human-review requirements.

## 3. Multi-tenant isolation model

Tenant identity is supplied by trusted host middleware, never inferred from payload fields. Every Skill call and audit event receives the same ExecutionContext for that workflow request. The gateway verifies request ID consistency.

This reference does not implement tenant storage isolation. Production host services must enforce tenant scoping independently across:
- API authorization and service-to-service identity;
- database row-level policies and transaction context;
- object storage buckets/prefixes and encryption keys;
- cache keys and invalidation;
- message queues, topics, subscriptions and dead-letter queues;
- audit partitions and administrative access;
- backup, export, analytics and support tooling.

A tenant identifier in an untrusted request body is not authority.

## 4. Approval model

For approve/reject decisions, the host callback must authenticate the approver, confirm active tenant membership, resolve role from authoritative IAM, enforce required role and maker-checker separation, validate the target request/version and return exactly True only when authorised. The approval audit sink must confirm both request and outcome events. The Foundational Skill's own validation remains an additional control, not an identity provider.

## 5. Test evidence and limits

The integration test suite uses the actual ten Skill functions with synthetic demo input. Test schema validation is a stub accepting object values; it proves that the gateway calls the injected validator and blocks on rejection, not that the production Skill schemas are fully validated. Tenant tests prove context attribution in audit records, not database isolation.

The gateway invokes Python callables in-process. It does not provide sandbox isolation, authentication, persistent storage, OIDC, durable audit, distributed rate limiting or production observability.

## 6. Release gates

- Integrate a reviewed, pinned JSON Schema 2020-12 validator after licence and dependency review.
- Implement authenticated OIDC/OAuth2 middleware and authoritative tenant membership.
- Implement database RLS and storage/cache/queue isolation with cross-tenant negative tests.
- Deploy isolated workers with default-deny network and filesystem policies plus CPU/memory/time limits.
- Implement durable append-only audit storage and managed signing keys.
- Integrate host approval authorisation and durable approval records.
- Complete independent security review, penetration tests, domain validation and rights clearance.
- Keep production release disabled until formal approval.

No production readiness, security assurance, regulatory compliance or certification is claimed.


## 7. CI execution evidence

GitHub Actions run `51236824584` tested commit `ae1f7717a26731279c1633612806958a599a0a84` and completed with **15/15 jobs successful**, including the new `secure-e2e-gateway-tests` job.

The secure gateway test module contains 10 test methods. The gateway suite exercised the actual ten Foundational Skill functions through the SecureSkillRuntime wrapper, including tenant audit attribution, missing-scope denial, request-context binding, descriptor identity, schema rejection and approval authorization/audit gates.

Run: https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51236824584

The tests use synthetic input and a lightweight schema-validator test double. They do not prove production JSON Schema conformance, authenticated identity integration, database/storage tenant isolation, external process sandboxing, durable audit deployment or production readiness.
