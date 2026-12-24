# AXIS Battery runtime dependency licence inventory

This is a preliminary inventory of direct runtime dependencies selected for the
staging bootstrap. It is not a complete transitive dependency audit or legal
opinion. Verify the exact resolved distributions, licence texts, notices and
transitive dependency graph in each release SBOM before distribution.

| Distribution | Pinned version | Declared upstream licence | Use |
|---|---:|---|---|
| psycopg | 3.2.9 | LGPL-3.0-only | PostgreSQL DB-API driver |
| psycopg-pool | 3.2.8 | LGPL-3.0-only | PostgreSQL connection pool |
| gunicorn | 23.0.0 | MIT | WSGI HTTP server |
| jsonschema | 4.23.0 | MIT | Skill input schema validation |
| cryptography | 44.0.2 | Apache-2.0 OR BSD-3-Clause | Cryptographic primitives used by existing identity/security components |

The Psycopg packages are dynamically linked Python packages; LGPL obligations
and distribution implications must be reviewed for the actual packaging model.
Do not assume that this direct-dependency table is a substitute for collecting
upstream licence texts, notices and all transitive package licences.

The selected packages are pinned exactly to make staging builds reproducible.
A lockfile with hashes and a complete generated SBOM are still required before
a production release. The PostgreSQL driver and pool must be installed only
from the approved package source and verified against the release SBOM.
