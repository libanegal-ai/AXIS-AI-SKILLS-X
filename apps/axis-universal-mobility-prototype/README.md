# AXIS Universal Mobility Prototype

Static interactive product prototype for the AXIS Universal Mobility Intelligence Infrastructure.

## Open locally

Serve this directory from a local static HTTP server or GitHub Pages. Open `index.html`. The page uses synthetic demo records by default.

## Authenticated API bridge

The local `axis-api.js` client is loaded by `index.html`. The dashboard's Connected Infrastructure Services panel activates only when the trusted host injects:

```javascript
window.AXIS_AUTH = {
  getAccessToken: async () => oidcClient.getAccessToken(),
  getTenantId: async () => activeTenant.id
};
```

This is an integration contract example, not an OIDC implementation. The host must:
- authenticate through the organisation's approved OIDC provider;
- validate issuer, audience, expiry, token signature and MFA where required;
- obtain tenant membership and permissions from the authoritative AXIS identity service;
- return short-lived access tokens without storing them in browser localStorage/sessionStorage;
- ensure active tenant selection is checked against the authenticated membership list;
- serve the UI and API under one origin or a tightly controlled reverse proxy.

The browser sends `Authorization: Bearer` and `X-Axis-Tenant-ID`. This matches the identity gateway's `HTTP_X_AXIS_TENANT_ID` contract. The client calls only:
- `GET /healthz`
- `GET /v1/assets?limit=50&offset=0` — requires `assets:read`
- `GET /v1/skills?limit=50&offset=0` — requires `skills:catalogue:read`
- `GET /v1/evidence?limit=50&offset=0` — requires `evidence:read`
- `GET /v1/infrastructure/resilience/summary`
- `GET /v1/infrastructure/resilience/impact?asset_ref=...`
- `POST /v1/infrastructure/events`
- `POST /v1/infrastructure/graph-snapshots`

## Important boundaries

- The Asset, Skills and Evidence pages can load their respective tenant-scoped read APIs when the host, API and database are configured. The demo create action still writes only to browser memory. Marketplace, finance and Skill execution remain demo-only.
- The execution studio is a simulation. It must not be represented as executing an actual Skill.
- Do not connect live actuation or safety-critical control systems.
- Never put client secrets, signing keys, database credentials or long-lived tokens in this static application.
- The API bridge is not a replacement for server-side authentication, authorisation, tenant isolation, signed database context, audit or rate limiting.
- A successful `/healthz` response means process liveness only, not database, identity, upstream or production readiness.

## Conformance

Run:
```sh
node --test tests/mvp-api/*.test.cjs
python -m unittest discover -s tests/prototype -p 'test_*.py' -v
```

See `docs/engineering/AXIS-FUNCTIONAL-MVP-INTEGRATION-BOUNDARY-v0.1.md` for integration status and release gates.
