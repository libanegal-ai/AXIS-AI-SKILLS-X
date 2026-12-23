# AXIS Battery & Energy API

Framework-neutral API facade plus WSGI adapter. All authentication and tenant membership are delegated to an injected trusted host callback. Endpoints are defined in the v4.0 engineering report. Evidence registration is metadata-only; it does not upload or authenticate evidence bytes. Deploy behind TLS and a reviewed OIDC/session provider; no server or identity provider is included in this package.
