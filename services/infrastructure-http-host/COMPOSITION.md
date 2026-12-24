# Infrastructure HTTP composition root

The composition root builds a single WSGI application from:
- the same trusted OIDC principal resolver for HTTP, ingestion and read API;
- a request-scoped ContextVar actor binding;
- SignedContextTransactionFactory wrapping the host's transaction factory;
- tenant-scoped PostgreSQL graph persistence;
- the existing authorised connector gateway and tenant UUID resolver.

The host must supply a transaction factory that starts a database transaction
before yielding its connection. The signer must use a KMS/HSM-backed active-key
provider. The principal resolver must use a production OIDC verifier and
authoritative account, membership and permission stores.

This composition is not deployed and does not provision KMS keys, OIDC clients,
database credentials/grants, TLS, network policy, monitoring or secrets.
