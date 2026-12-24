# AXIS Runtime Signed Receipt Contract v1.0

**Status:** Proposed integration contract; not evidence of a deployed issuer  
**Audience:** Skills Runtime, Identity, Platform Security, SRE and Finance engineering

## 1. Purpose

The recovery worker must determine the outcome of an already-submitted Skill execution without submitting it again. The runtime therefore exposes a read-only operation lookup and issues a short-lived signed receipt for terminal outcomes.

The receipt is an attestation from the trusted runtime service. A client response, application log, unsigned JSON document or caller-supplied verified=true flag is not an acceptable receipt.

## 2. Read-only lookup contract

The inspector calls an injected HTTPS GET-only transport using tenant ID, actor ID and the original idempotency key. The endpoint must look up the existing operation. It must not create, retry, resume, re-dispatch or mutate execution state.

Transport requirements:

- TLS certificate and hostname verification enabled.
- Explicit egress allow-list and expected host.
- Bounded connect/read/overall timeouts.
- Response body size limit (recommended maximum 64 KiB).
- Redirects disabled, or restricted to an explicitly approved same-origin target.
- No automatic retries that can mutate server state; GET retries may be bounded.
- Authentication through workload identity or mTLS where supported.
- No tokens, receipts or raw payloads in logs.
- Rate limits, circuit breaker, metrics and credential/key revocation.

The response contains only a compact signed receipt token. Unsigned response fields are ignored.

## 3. Signed token profile

The proposed token is a compact JWS/JWT signed with RS256 and verified against the runtime issuer's HTTPS JWKS endpoint. The verifier must reject the none algorithm, HMAC downgrade, unknown algorithms, missing/duplicate kid, undersized RSA keys, unsupported critical headers and invalid signatures.

Header:
- alg: RS256
- kid: active signing key identifier
- typ: JWT

Required claims:

| Claim | Requirement |
|---|---|
| iss | Exact configured HTTPS runtime issuer |
| aud | Exact AXIS recovery audience, or a string array containing it |
| iat | Issued-at Unix timestamp; no more than configured clock skew in future |
| exp | Expiry timestamp; short-lived, maximum token lifetime configured by verifier |
| jti | Unique receipt identifier |
| typ | axis-runtime-receipt |
| tenant_id | Canonical tenant UUID from original operation |
| actor_id | Canonical actor UUID from original operation |
| idempotency_key | Exact original idempotency key |
| execution_id | Stable runtime operation identifier |
| status | Terminal succeeded or failed only |
| actual_cost_minor | Non-negative integer in the reservation currency's minor units |
| result_sha256 | Lowercase SHA-256 digest of the canonical result/evidence reference |

The runtime must not issue a terminal receipt for queued, running, cancelled-but-uncertain or otherwise ambiguous work. Missing/ambiguous operations return no receipt and remain under manual review.

## 4. Signing-key lifecycle

- Keep private signing keys in a managed KMS/HSM; never in source code, environment dumps, database rows or model context.
- Publish only active and verification keys in JWKS.
- Rotate by publishing the new public key before signing with the new kid.
- Retain old public keys for at least the maximum receipt lifetime plus clock skew and operational propagation margin.
- Revoke compromised keys promptly; verifier must fail closed for revoked/unknown keys.
- Restrict key signing permissions to the runtime receipt issuer workload.
- Audit key creation, rotation, activation and revocation.

## 5. Verification and settlement

The repository's SignedRuntimeReceiptInspector composes with RS256JWKSVerifier and validates signature-verifier output, issuer, audience, token lifetime, token type, tenant, actor, idempotency key and receipt field types. It returns a narrow allow-listed mapping only after all checks pass.

The recovery coordinator then submits the verified terminal status, actual cost, result digest and execution ID to the lease-fenced database finalizer. PostgreSQL independently checks that the cost does not exceed the reserved estimate and settles the quota in the same transaction as recovery state/evidence.

A verified receipt whose cost exceeds the reservation, an invalid signature, binding mismatch, unavailable lookup, malformed claims or ambiguous runtime state must go to needs_review. Never redispatch to resolve uncertainty.

## 6. Required contract tests before integration

The runtime issuer and AXIS inspector must jointly demonstrate:

1. Correctly signed success and failure receipts.
2. Invalid signature, unknown/revoked kid, unsupported algorithm and key-rotation behavior.
3. Wrong issuer, audience, tenant, actor and idempotency key rejected.
4. Expired, future-issued, overlong and malformed receipts rejected.
5. Non-terminal states never produce terminal receipts.
6. Duplicate lookup is read-only and returns the same operation identity.
7. Receipt lookup cannot create or execute an operation.
8. Actual cost and result digest are bound to the same execution ID.
9. Key revocation and issuer outage fail closed.
10. End-to-end settlement and crash recovery do not produce duplicate execution or double charging.

## 7. Implementation boundary

The AXIS repository contains the verifier adapter and tests for claim validation. It does not yet contain the runtime issuer, production KMS/HSM key, live JWKS endpoint, authenticated transport, or deployed runtime lookup endpoint. Those are explicit integration and production-release gates, not capabilities to infer from the verifier module alone.
