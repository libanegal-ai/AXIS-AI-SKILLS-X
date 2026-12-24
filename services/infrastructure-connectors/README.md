# AXIS Authorised Infrastructure Connector Framework

Transport-neutral, read-only ingestion contracts for pre-authorised infrastructure sources.

## Included
- Tenant/source/asset/event allowlists and injected signature verification.
- Strict event-envelope validation, timezone-aware timestamps and canonical SHA-256.
- Injected atomic persistence/idempotency adapter.\n- PostgreSQL persistence adapter package in `services/infrastructure-persistence/` for tenant-scoped graph snapshots and source events.
- Telemetry quality assessment: field allowlisting, timestamp sanity, freshness flags and deterministic payload digest.
- Explicit review-only outputs; no operational action or control-plane calls.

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
- `python -m unittest discover -s services/infrastructure-connectors/tests -v`
- `python -m unittest discover -s services/infrastructure-digital-twin/tests -v`

No live vendor connectors, external network clients, credentials, database adapters, write scopes or actuator/control-plane calls are included. Test signatures are fixtures only and are not cryptographic evidence. Freshness is a data-quality flag, not a safety judgement; thresholds must be configured for each approved data feed.
