# ADR-002: Zero-cost engineering and no paid provisioning

- **Status:** Accepted for the current engineering phase
- **Date:** 2026-12-25
- **Scope:** AXIS Battery & Energy Skills repository engineering and staging preparation
- **Supersedes:** Any implication in ADR-001 that AWS provisioning is authorised for this phase

## Context

The product owner has instructed that remaining work should use free options only. The repository can be hardened and tested without purchasing cloud infrastructure. A free-tier service does not, however, provide a reliable basis for production availability, durable customer data, managed key custody or contractual incident response.

## Decision

1. No AWS, paid cloud resource, paid subscription, billing activation or paid production provisioning is authorised by this decision.
2. Continue repository engineering, local tests, documentation, SBOM and dependency review, and GitHub Actions within available quotas.
3. Use local disposable PostgreSQL for integration testing. Any free hosted database is temporary staging only and must contain no customer or sensitive production data.
4. Do not switch a deployed service to the AXIS API entrypoint until a real trusted host factory and all required adapters have been implemented and tested.
5. Keep all 16 Skills in draft and block public commercial distribution until package and bundled-material rights are documented and cleared.
6. Production remains blocked until identity, KMS, durable database, tenant isolation, audit/evidence storage, independent security review, battery-domain validation and operations gates are evidenced.

## Consequences

- The team may complete substantial engineering work without spending money.
- Production service availability and production data handling cannot be promised under this zero-cost decision.
- ADR-001 remains historical architecture planning only; it is not authority to purchase or provision AWS.
