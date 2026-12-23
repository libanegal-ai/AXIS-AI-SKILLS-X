# AXIS Production Runtime & Security Foundation v1.0

**Document ID:** AXIS-PRSF-001  
**Version:** 1.0  
**Date:** 23 December 2026  
**Status:** Security enforcement reference implementation; 14/14 CI jobs passed; production deployment not approved  
**Owner:** Axis Ledger Lab Ltd

## 1. Objective

Add a fail-closed policy gate around host-injected Skill callables. The design separates authentication, tenant authority, permission policy, schema validation, execution, audit and external isolation boundaries.

## 2. Runtime controls implemented in this reference

1. Required tenant, actor, request and correlation identifiers.
2. Exact environment binding (test, staging or production).
3. Per-Skill required permission scopes.
4. Per-Skill data classification grants.
5. Denial of network-enabled Skill descriptors.
6. Mandatory host-supplied input and output JSON Schema validator.
7. Bounded canonical JSON input/output size and nesting depth.
8. Production release gate: explicit release approval, published lifecycle and commercial-use permission.
9. Human-approval-required Skills are denied by this invocation layer.
10. Audit events with tenant/actor/request metadata and SHA-256 payload digests; raw payloads are not copied to audit records.
11. In-memory hash-chain audit helper with optional HMAC integrity check.

## 3. Production licence and lifecycle gate

The current ten Foundational Skills have draft lifecycle and commercial use not approved. Therefore production mode must reject them. This is intentional fail-closed behaviour, not an operational defect. A Skill cannot be promoted without rights clearance, domain review, security review and authorised lifecycle change.

## 4. Trust boundaries and threat coverage

| Threat | Reference control | Remaining host control |
|---|---|---|
| Cross-tenant access | Tenant-bound execution context; no shared tenant cache | Authenticate tenant and isolate DB/object storage/queues |
| Privilege escalation | Required scopes and data classes checked | Issue grants from authoritative IAM, never caller claims |
| Malformed payload | JSON depth/size bounds and mandatory schema callback | Use full JSON Schema 2020-12 validator |
| Network exfiltration | Network-enabled descriptor denied | OS/container egress deny policy |
| Draft/unlicensed execution | Production lifecycle and licence gate | Legal evidence and controlled release approval |
| Audit tampering | Hash chain and optional HMAC helper | Durable append-only storage, external key management |
| Sensitive log leakage | Hash-only payload evidence | Log redaction, retention and access policy |
| Unapproved safety action | Human-approval-required descriptor blocked | Domain-specific human authority and OEM/system controls |

## 5. Explicit limitations

- The Python handler runs in the current process. This is not a sandbox and cannot contain malicious code.
- The in-memory hash chain is not durable, immutable or independently witnessed.
- HMAC key storage and rotation are external responsibilities.
- The runtime cannot authenticate the actor or prove the tenant identity; those are host responsibilities.
- The runtime trusts the host-provided schema validator and audit sink interfaces.
- This reference does not implement database row-level security, queue isolation, API authentication, rate limiting, secrets management, distributed tracing or deployment.
- No network access is granted by this runtime profile, but OS-level egress restrictions are still required.
- Timeout/CPU/memory enforcement requires an external worker/container boundary.

## 6. CI acceptance tests

The test suite covers valid invocation, scope denial, data-class denial, environment mismatch, network denial, production release/lifecycle/licence gates, schema failure, malformed output, size and depth limits, human approval block and hash-chain mutation detection.

## 7. Release gates

1. Integrate a reviewed JSON Schema 2020-12 validator.
2. Implement authenticated OIDC/OAuth2 identity and tenant-scoped authorisation.
3. Deploy external sandboxed workers with default-deny network egress and resource limits.
4. Implement durable append-only audit storage and managed signing keys.
5. Validate tenant isolation across APIs, databases, object storage, caches and event queues.
6. Perform independent threat modelling, SAST/DAST, dependency review and penetration testing.
7. Obtain data/IP licensing clearance and domain-specific safety validation.
8. Require explicit owner and security release approval.

A passing CI suite validates only the tested reference controls. It does not establish production readiness, regulatory compliance, certification or security assurance.


## 8. CI evidence

GitHub Actions run `51236352099` completed successfully at commit `bd0cc73463786a37ea3e4de15d7e41bd396c2b9c` with **14/14 jobs successful**. This includes the dedicated secure-runtime test job, all ten Foundational Skill unit-test jobs, the Foundational Integration Runtime tests, the end-to-end integration tests and the static audit.

The secure-runtime test module contains 13 test methods. The invocation schema JSON was re-fetched from GitHub and parsed successfully.

Run URL: https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51236352099

The result validates only the reference policy code and its test cases. It does not prove external sandbox isolation, durable audit infrastructure, identity-provider integration, tenant database isolation, independent security assurance or production readiness.
