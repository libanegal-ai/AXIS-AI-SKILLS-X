# AXIS Request Actor Context

Concurrency-safe request-scoped actor binding for PostgreSQL signed tenant context.
Uses Python ContextVar so concurrent requests and nested scopes do not share actor
identity. The actor must be supplied only after the trusted OIDC request gateway
has authenticated and authorised the request. The transaction factory receives
the actor through RequestActorContext.current_actor_id.

This is an application adapter, not an identity provider, KMS, connection pool,
or production deployment. Bind the context only around the authenticated request
operation; never derive actor identity from a body, query parameter, or caller-
controlled database setting.
