"""Amazon Cognito access-token profile adapter for the AXIS OIDC validator.

Signature/JWKS verification is delegated to the existing strict RS256 verifier.
This adapter enforces Cognito's access-token profile and maps its verified
client_id to the generic AXIS audience field; it never accepts ID tokens.
"""
from __future__ import annotations

from typing import Any, Callable, Mapping
from security import PolicyDenied


class CognitoAccessTokenVerifier:
    def __init__(
        self,
        *,
        issuer: str,
        app_client_id: str,
        jwks_verifier: Callable[[str, tuple[str, ...]], Mapping[str, Any]],
        required_scopes: tuple[str, ...] = (),
    ):
        if not isinstance(issuer, str) or not issuer.startswith("https://"):
            raise ValueError("exact HTTPS Cognito issuer required")
        if not isinstance(app_client_id, str) or not app_client_id.strip():
            raise ValueError("Cognito app client ID required")
        if not callable(jwks_verifier):
            raise ValueError("strict RS256 JWKS verifier required")
        if not isinstance(required_scopes, tuple) or any(
            not isinstance(scope, str) or not scope.strip()
            for scope in required_scopes
        ):
            raise ValueError("required scopes must be a tuple of non-empty strings")
        self._issuer = issuer.rstrip("/")
        self._client_id = app_client_id
        self._jwks = jwks_verifier
        self._required_scopes = frozenset(required_scopes)

    def __call__(
        self, token: str, allowed_algorithms: tuple[str, ...]
    ) -> Mapping[str, Any]:
        if not isinstance(allowed_algorithms, (tuple, list)) or "RS256" not in allowed_algorithms:
            raise PolicyDenied("Cognito token algorithm rejected")
        try:
            claims = self._jwks(token, ("RS256",))
        except Exception:
            raise PolicyDenied("Cognito token signature verification failed") from None
        if not isinstance(claims, Mapping):
            raise PolicyDenied("verified Cognito claims required")
        if claims.get("iss") != self._issuer:
            raise PolicyDenied("Cognito issuer mismatch")
        if claims.get("token_use") != "access":
            raise PolicyDenied("Cognito access token required")
        if claims.get("client_id") != self._client_id:
            raise PolicyDenied("Cognito app client mismatch")
        subject = claims.get("sub")
        if not isinstance(subject, str) or not subject.strip():
            raise PolicyDenied("Cognito subject required")
        scope_claim = claims.get("scope")
        if not isinstance(scope_claim, str) or not scope_claim.strip():
            raise PolicyDenied("Cognito API scope required")
        scopes = frozenset(scope_claim.split())
        if not self._required_scopes.issubset(scopes):
            raise PolicyDenied("required Cognito API scope missing")
        # AXIS authenticate_bearer_token expects an audience field. For Cognito
        # access tokens, the verified client_id + token_use=access pair is the
        # provider-specific audience binding. Do not apply this mapping to ID tokens.
        mapped = dict(claims)
        mapped["aud"] = self._client_id
        return mapped
