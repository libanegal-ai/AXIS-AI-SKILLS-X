"""Deny-by-default RBAC + ABAC authorization policy."""
from dataclasses import dataclass
from oidc_context import AuthenticatedPrincipal
from security import PolicyDenied

@dataclass(frozen=True)
class AuthorizationRequest:
    action: str
    resource_tenant_id: str
    required_permission: str
    data_classification: str
    environment: str
    require_mfa: bool = False
    max_authentication_age_seconds: int = 3600

def authorize(principal: AuthenticatedPrincipal, request: AuthorizationRequest, *, now: int) -> bool:
    if not principal.account_id or not principal.tenant_id: raise PolicyDenied("authenticated principal required")
    if request.resource_tenant_id != principal.tenant_id: raise PolicyDenied("cross-tenant access denied")
    if not request.action or not request.required_permission: raise PolicyDenied("action and permission required")
    if request.required_permission not in principal.permissions: raise PolicyDenied("permission not granted")
    if request.data_classification not in principal.context.granted_data_classes: raise PolicyDenied("data class not granted")
    if request.environment != principal.context.environment: raise PolicyDenied("environment mismatch")
    if request.require_mfa and not principal.mfa_authenticated: raise PolicyDenied("MFA required")
    if principal.authentication_time > now + 60: raise PolicyDenied("invalid authentication time")
    if now - principal.authentication_time > request.max_authentication_age_seconds: raise PolicyDenied("step-up authentication required")
    return True
