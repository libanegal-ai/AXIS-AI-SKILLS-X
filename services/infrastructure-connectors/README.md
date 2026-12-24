# AXIS Authorised Infrastructure Connector Framework

Transport-neutral, read-only ingestion contracts for pre-authorised infrastructure sources.

## Included
- Source grant contract scoped to tenant, source, connector type, asset allowlist and event-type allowlist.
- Injected signature verifier; this repository does not implement key storage or cryptography.
- Strict event-envelope validation and timezone-aware observation timestamps.
- Canonical payload SHA-256 digest.
- Injected atomic persistence/idempotency adapter.
- Explicit review-only receipt; no operational action field can be enabled.

## Connector families (contracts only)
| Family | Intended read-only records | Not implemented |
|---|---|---|
| BMS | Approved asset metadata and selected building telemetry | Setpoints, HVAC commands, alarms or overrides |
| CMMS/EAM | Asset, inspection and maintenance evidence | Work-order creation, dispatch or maintenance execution |
| IoT gateway | Approved telemetry snapshots and quality metadata | Device control, firmware changes or arbitrary network access |
| GIS | Approved site/asset references and geometry metadata | Public exposure of sensitive topology or person tracking |

## Host integration requirements
Production hosts must provide authenticated OIDC tenant context, a signed source registry, KMS/HSM-backed signature verification, transactional unique-key persistence, append-only audit, encryption, retention and deletion controls, connector-specific allowlists, rate limits, revocation propagation, monitoring and incident response. Never trust tenant IDs supplied only by the event body.

## Tests
`python -m unittest discover -s services/infrastructure-connectors/tests -v`

No live connectors, external network clients, credentials, database adapters, write scopes or actuator/control-plane calls are included. Test signatures are fixtures only and are not cryptographic evidence.
