# AXIS Mobility Domain Integration Adapter

Read-only catalog validation and deterministic package construction for the six additional mobility domains. It validates the canonical AXIS manifest schema, checks schema references, creates in-memory ZIP packages and hands them to the existing offline package verifier.

## Boundaries
- Does not register into PostgreSQL or write tenant data.
- Does not publish, grant a licence, approve commercial use or change lifecycle from draft.
- Does not execute Skill code; package verifier confirms archive integrity only.
- Runtime execution still requires authenticated tenant context, policy approval, a trusted package store, independently operated sandbox, approval adapter and durable audit.
- No live database, API, sandbox or production deployment is tested here.

## Test
`python -m unittest discover -s services/mobility-domain-integration/tests -v`
