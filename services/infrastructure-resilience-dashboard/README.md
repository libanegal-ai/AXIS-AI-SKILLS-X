# AXIS Infrastructure Resilience Dashboard

Static, dependency-free dashboard interface for the AXIS Infrastructure Resilience Read API.

The dashboard expects same-origin authenticated GET routes:
- `/v1/infrastructure/resilience/summary`
- `/v1/infrastructure/resilience/impact?asset_ref=...`

It does not embed credentials, tenant identifiers or API keys. Deploy behind the approved authenticated host. This is a reference UI, not a production deployment.
