# AXIS Battery & Energy API Gateway and Live Dashboard v4.0
Document ID: AXIS-BEI-API-004  
Status: API and dashboard reference implementation; host deployment pending  
Date: 23 December 2026

## Endpoints
- GET/PUT /v1/battery/assets/{asset_ref}/passport
- GET/POST /v1/battery/assets/{asset_ref}/evidence
- POST /v1/battery/assets/{asset_ref}/skills/{skill_id}/execute
- GET /v1/battery/regulatory-obligations?jurisdiction={jurisdiction}

All endpoints require a host-validated bearer token and requested tenant context. The injected authentication adapter must verify OIDC/session state and active tenant membership. Tenant IDs and actor IDs in request bodies are never accepted as authority. Permissions:
- battery.passport.read / battery.passport.write
- battery.evidence.read / battery.evidence.register
- battery.skills.execute
- battery.regulatory.read

## Dashboard
A static, responsive dashboard is provided. It uses a short-lived bearer token held only in page memory, calls the API with no-store cache behaviour, and displays passport, evidence, Skill execution and regulatory register data. It is not a deployed frontend; same-origin routing, TLS, CSP, CSRF policy, host authentication, API base URL and operational monitoring must be configured by the deployment owner.

## Evidence boundary
The evidence endpoint registers metadata and an opaque object-store key. It does not upload files, fetch arbitrary URLs, authenticate evidence sources or independently recompute the digest. A separate storage gateway must enforce tenant authorization, encryption, malware scanning, retention, integrity verification and signed access.

## Safety and legal boundary
Skill results remain unverified and require human review. The API cannot certify battery safety, legal compliance, product conformity, warranty entitlement or second-life eligibility. Regulatory data is descriptive and requires qualified legal-owner review.

## Production gates
No OIDC provider, live PostgreSQL, object store, production deployment, TLS, WAF, rate limiting, API gateway policy, monitoring or independent security assessment is claimed. CI tests use injected test doubles. Production release requires real PostgreSQL/RLS integration tests, threat modelling, security review, data protection review, deployment runbook and operational acceptance.

## CI verification
GitHub Actions run 51254601740 completed successfully. The workflow compiled the API and WSGI modules and ran 5 automated API contract tests covering passport read/write, evidence metadata registration, Skill payload validation and execution dispatch, authentication/tenant mismatch rejection, permission denial and unknown routes. The workflow also confirmed the dashboard artifact exists. These tests use injected test doubles; they do not exercise a deployed WSGI server, real OIDC, PostgreSQL, RLS, cloud object storage or browser end-to-end behaviour.
