"""Battery API authenticator backed by AXIS OIDC validation and active tenant membership."""
from __future__ import annotations
from typing import Callable
from oidc_context import OIDCConfig, authenticate_bearer_token
from battery_api import BatteryPrincipal

class BatteryOIDCAuthenticator:
    """Validate JWT, issuer/audience/time, account mapping and active tenant membership.

    JWKS cryptography and authoritative identity stores are injected by the host.
    Client-supplied tenant headers are only selectors; membership is independently
    checked by authenticate_bearer_token before a principal is returned.
    """
    def __init__(self, *, config: OIDCConfig, verifier: Callable,
                 account_lookup: Callable, membership_lookup: Callable,
                 permission_lookup: Callable, environment: str = "production",
                 clock: Callable | None = None):
        if not isinstance(config, OIDCConfig):
            raise TypeError("AXIS OIDCConfig required")
        for fn in (verifier, account_lookup, membership_lookup, permission_lookup):
            if not callable(fn):
                raise TypeError("trusted OIDC and identity-store adapters required")
        self.config=config
        self.verifier=verifier
        self.account_lookup=account_lookup
        self.membership_lookup=membership_lookup
        self.permission_lookup=permission_lookup
        self.environment=environment
        self.clock=clock

    def __call__(self, bearer_token: str, requested_tenant: str, request_id: str):
        kwargs={}
        if self.clock is not None:
            kwargs["now"]=int(self.clock())
        principal=authenticate_bearer_token(
            token=bearer_token,
            verifier=self.verifier,
            config=self.config,
            requested_tenant_id=requested_tenant,
            request_id=request_id,
            correlation_id=request_id,
            environment=self.environment,
            account_lookup=self.account_lookup,
            membership_lookup=self.membership_lookup,
            permission_lookup=self.permission_lookup,
            **kwargs,
        )
        if "internal" not in principal.context.granted_data_classes:
            raise PermissionError("internal data classification grant required")
        return BatteryPrincipal(
            tenant_id=principal.tenant_id,
            actor_id=principal.account_id,
            permissions=frozenset(principal.permissions),
        )
