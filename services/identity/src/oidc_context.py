"""OIDC verifier adapter; cryptographic JWT validation is injected by the host."""
from dataclasses import dataclass
from typing import Any, Callable, Mapping, Sequence
import time
from security import ExecutionContext, PolicyDenied

@dataclass(frozen=True)
class OIDCConfig:
    issuer: str
    audience: str
    allowed_algorithms: tuple[str, ...]
    clock_skew_seconds: int = 60
    max_token_age_seconds: int = 3600
    authorized_party: str | None = None

@dataclass(frozen=True)
class AuthenticatedPrincipal:
    account_id: str
    tenant_id: str
    context: ExecutionContext
    roles: tuple[str, ...]
    permissions: tuple[str, ...]
    authentication_time: int
    mfa_authenticated: bool

def authenticate_bearer_token(*, token: str, verifier: Callable[[str, tuple[str, ...]], Mapping[str, Any]],
 config: OIDCConfig, requested_tenant_id: str, request_id: str, correlation_id: str,
 environment: str, account_lookup: Callable[[str, str], Mapping[str, Any] | None],
 membership_lookup: Callable[[str, str], Mapping[str, Any] | None],
 permission_lookup: Callable[[str, str], Sequence[str]], now: int | None = None) -> AuthenticatedPrincipal:
    """Verifier MUST validate signature/JWKS rotation, alg, issuer, audience, token type and exp."""
    if not isinstance(token,str) or not token or len(token)>16384: raise PolicyDenied("invalid bearer token")
    if not callable(verifier) or not callable(account_lookup) or not callable(membership_lookup) or not callable(permission_lookup):
        raise PolicyDenied("trusted identity adapters required")
    if not config.issuer or not config.audience or not config.allowed_algorithms:
        raise PolicyDenied("OIDC configuration incomplete")
    try: claims=verifier(token,config.allowed_algorithms)
    except Exception: raise PolicyDenied("token verification failed") from None
    if not isinstance(claims,Mapping): raise PolicyDenied("verified claims mapping required")
    def required(name):
        value=claims.get(name)
        if not isinstance(value,str) or not value.strip(): raise PolicyDenied("invalid "+name)
        return value.strip()
    if required("iss") != config.issuer: raise PolicyDenied("issuer mismatch")
    aud=claims.get("aud"); audiences=[aud] if isinstance(aud,str) else aud
    if not isinstance(audiences,(list,tuple)) or config.audience not in audiences: raise PolicyDenied("audience mismatch")
    if len(audiences)>1 and claims.get("azp") is None: raise PolicyDenied("authorized party required for multiple audiences")
    subject=required("sub"); tenant=requested_tenant_id
    if not isinstance(tenant,str) or not tenant.strip(): raise PolicyDenied("tenant required")
    if "exp" not in claims or "iat" not in claims: raise PolicyDenied("exp and iat required")
    current=int(time.time()) if now is None else int(now)
    try: exp,iat=int(claims["exp"]),int(claims["iat"]); nbf=int(claims.get("nbf",0)); auth_time=int(claims.get("auth_time",iat))
    except (ValueError,TypeError): raise PolicyDenied("invalid token time claims") from None
    if exp <= current-config.clock_skew_seconds: raise PolicyDenied("token expired")
    if iat > current+config.clock_skew_seconds or iat < current-config.max_token_age_seconds: raise PolicyDenied("token age outside policy")
    if nbf and nbf > current+config.clock_skew_seconds: raise PolicyDenied("token not yet valid")
    if exp <= iat: raise PolicyDenied("invalid token lifetime")
    if claims.get("azp") is not None and (not config.authorized_party or claims.get("azp") != config.authorized_party): raise PolicyDenied("authorized party mismatch")
    external=account_lookup(config.issuer,subject)
    if not isinstance(external,Mapping) or external.get("status")!="active": raise PolicyDenied("active external identity mapping required")
    account_id=external.get("account_id")
    if not isinstance(account_id,str) or not account_id.strip(): raise PolicyDenied("local AXIS account mapping required")
    if external.get("issuer")!=config.issuer or external.get("subject")!=subject: raise PolicyDenied("external identity binding mismatch")
    membership=membership_lookup(account_id,tenant)
    if not isinstance(membership,Mapping) or membership.get("status")!="active" or membership.get("tenant_status")!="active" or membership.get("account_status")!="active": raise PolicyDenied("active account and tenant membership required")
    if membership.get("account_id")!=account_id or membership.get("tenant_id")!=tenant: raise PolicyDenied("membership binding mismatch")
    roles=membership.get("roles",()); data_classes=membership.get("data_classes",())
    perms=permission_lookup(account_id,tenant); raw_scopes=claims.get("scope","")
    if not isinstance(roles,(list,tuple)) or any(not isinstance(x,str) for x in roles): raise PolicyDenied("invalid roles")
    if not isinstance(data_classes,(list,tuple)) or any(not isinstance(x,str) for x in data_classes): raise PolicyDenied("invalid data grants")
    if not isinstance(perms,(list,tuple)) or any(not isinstance(x,str) for x in perms): raise PolicyDenied("invalid permissions")
    if not isinstance(raw_scopes,str) or not raw_scopes.strip(): raise PolicyDenied("token scopes missing")
    amr=claims.get("amr",()); mfa=isinstance(amr,(list,tuple)) and any(x == "mfa" for x in amr)
    context=ExecutionContext(tenant_id=tenant,actor_id=account_id,request_id=request_id,correlation_id=correlation_id,
      granted_scopes=tuple(sorted(set(raw_scopes.split()))),granted_data_classes=tuple(sorted(set(data_classes))),environment=environment)
    return AuthenticatedPrincipal(account_id,tenant,context,tuple(sorted(set(roles))),tuple(sorted(set(perms))),auth_time,mfa)
