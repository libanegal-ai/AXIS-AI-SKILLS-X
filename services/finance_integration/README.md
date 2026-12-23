# AXIS Live Finance Integration Foundation v1.0

## Included
- WSGI HTTP hosting adapter for the existing unified finance facade.
- Mandatory injected authentication adapter; intended to call AXIS OIDC verification and active tenant membership lookup.
- Request body size/content-type validation, JSON parsing, request IDs, no-store and nosniff headers.
- PostgreSQL transaction boundary that installs signed tenant/actor/context values transaction-locally using parameterised set_config calls, then commits or rolls back.
- Conformance tests using fake host adapters; no live secrets, network services or external test data.

## Test
```sh
python -m unittest discover -s tests -p "test_*.py" -v
```

## Host deployment
1. Install a supported PostgreSQL driver such as psycopg 3 in the host environment; pin and scan its version.
2. Provision a least-privilege connection pool and workload identity.
3. Implement signed_context using the AXIS identity context signing process and KMS-backed key; never hardcode keys.
4. Implement authenticate by calling the AXIS OIDC verifier, account mapping, tenant membership and server-side permission resolver. Validate issuer, audience, JWKS rotation, token type, expiry and MFA policy.
5. Construct existing publisher reporting and finance operations services with durable adapters; inject them into UnifiedFinanceAPI.
6. Run all reviewed migrations in a disposable PostgreSQL environment first, including RLS policies, then run cross-tenant adversarial tests under the actual non-owner runtime role.
7. Mount FinanceWSGIApplication behind TLS-terminating reverse proxy, rate limiting, request timeout, trusted host filtering and security headers. Use a production WSGI server, not wsgiref development server.
8. Configure dashboard same-origin API path and a tested CSP. Never expose DB credentials, signing keys or provider secrets to browser code.

## Explicit exclusions
No production OIDC verifier, JWKS fetcher, KMS, database driver, live DB, connection pool, payout provider or bank connection is bundled. No migration is applied. The tests prove adapter contract behavior only, not production security or financial assurance.
