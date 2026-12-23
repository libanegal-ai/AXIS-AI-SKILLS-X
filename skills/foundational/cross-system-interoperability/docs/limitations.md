# FND-009 Limitations

- Offline transformation only; no endpoint discovery, network transport, protocol handshake or live compatibility check.
- Contract IDs, versions, supported-version lists and field declarations are supplied by the caller and are not authenticated.
- Mapping supports explicit top-level field names only; nested paths, arrays of objects, units, enums, code lists and semantic transformations are out of scope.
- Primitive type compatibility does not prove semantic equivalence (for example, two numeric fields may use different units).
- No silent coercion is performed. Incompatible data is reported for review.
- Unmapped source fields are listed separately; no target write occurs.
- Authentication, authorisation, tenant isolation, encryption, rate limiting, retries, idempotency across distributed systems, persistence and monitoring belong to the host.
- A successful mapping does not prove live interoperability, security, safety or regulatory compliance.
