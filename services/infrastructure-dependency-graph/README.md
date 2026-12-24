# AXIS Infrastructure Dependency Graph

Tenant-scoped, deterministic, read-only dependency graph analysis for authorised infrastructure asset records.

## Capabilities
- Validates tenant-bound asset nodes, declared dependency edges and evidence references.
- Rejects duplicate assets/edges, unknown targets, unlinked evidence and cross-tenant records.
- Produces a canonical SHA-256 graph digest independent of input record order.
- Traverses reverse dependency edges to list declared dependent assets for a selected dependency.
- Reports single-provider groups, multiple declared providers, dependency fan-out and recovery-evidence reference coverage.
- Returns explicit limitations, human-review requirement and no-actuation marker.

## Semantics and limitations
An edge means **dependent asset -> dependency asset**. Impact traversal starts at a dependency and returns assets that declare a dependency chain on it. This is a structural dependency analysis only. It does not estimate failure probability, outage duration, safety, financial loss or actual operational impact. Incomplete, stale or incorrect source records can make results incomplete. Human review and source-owner validation are required.

## Run tests
`python -m unittest discover -s services/infrastructure-dependency-graph/tests -v`

No database, live connector, network client, control-plane API, actuation, third-party package or commercial licence is included.
