# AXIS Tenant Catalogue API

Framework-neutral read-only API for the universal Asset Registry and Skills Catalogue. The host must authenticate OIDC, resolve authoritative active tenant membership and permissions, bind the actor context, and inject stores backed by signed tenant transactions.

Routes intended for the authenticated HTTP host:
- `GET /v1/assets?limit=50&offset=0&mobility_domain=aviation` requires `assets:read`.
- `GET /v1/skills?limit=50&offset=0&lifecycle_status=draft` requires `skills:catalogue:read`.

Responses contain only the selected tenant's records. Pagination is bounded (1-100 records; offset up to 100,000). The API is read-only. Asset creation, Skill registration and lifecycle transitions remain separate governed workflows.
