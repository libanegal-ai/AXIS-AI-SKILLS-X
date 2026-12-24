# AXIS Battery & Energy MVP Dashboard

This browser dashboard is a same-origin API client for the Battery & Energy MVP.

## Run behind an API host

Serve this directory from the same HTTPS origin as the reverse-proxied API. The
API path is deliberately locked to /v1/battery so the browser cannot be induced
to send its bearer token to an arbitrary URL.

The operator supplies:
- a short-lived OIDC access token issued for the AXIS Battery API audience;
- a tenant UUID that the API independently validates against active membership;
- a battery asset reference.

The UI exposes all 16 Battery Skills using their AX-BAT-01 through AX-BAT-16 IDs.
Passport, evidence metadata, Skill execution and regulatory-register operations
are routed through the authenticated API.

## MVP boundaries

- No password collection or token issuance occurs in this dashboard.
- Tokens are held in page memory only and are not written to local storage.
- API calls use no-store caching and same-origin paths.
- Evidence registration is metadata-only; it does not upload evidence bytes.
- A supplied SHA-256 value is metadata and is not proof that an object was fetched
  or independently hashed by AXIS.
- Skill outputs remain informational/draft and require human review.
- The dashboard does not control a BMS, charger, vehicle, inverter or battery
  protection system.
- Serve only over HTTPS in a real hosted environment; localhost is for development.
