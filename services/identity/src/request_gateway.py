"""HTTP request-to-principal gateway for AXIS infrastructure routes.

JWT cryptography, authoritative identity/membership stores and permissions are
host-injected. No unverified JWT decoding or request-body identity is accepted.
"""
from __future__ import annotations
import uuid
from typing import Callable, Mapping, Any
from oidc_context import OIDCConfig, authenticate_bearer_token
from authorization import AuthorizationRequest, authorize
from security import PolicyDenied

ROUTES={
 "/v1/infrastructure/events":("POST","infrastructure:ingest","infrastructure:ingest",False,900),
 "/v1/infrastructure/graph-snapshots":("POST","infrastructure:publish","infrastructure:publish",True,300),
 "/v1/infrastructure/resilience/summary":("GET","infrastructure:read","infrastructure:read",False,3600),
 "/v1/infrastructure/resilience/impact":("GET","infrastructure:read","infrastructure:read",False,3600),
 "/v1/assets":("GET","assets:read","assets:read",False,3600),
 "/v1/skills":("GET","skills:catalogue:read","skills:catalogue:read",False,3600),
 "/v1/evidence":("GET","evidence:read","evidence:read",False,3600),
}

class OIDCRequestPrincipalResolver:
 def __init__(self,*,config:OIDCConfig,verifier:Callable,account_lookup:Callable,
              membership_lookup:Callable,permission_lookup:Callable,environment:str="production",
              clock:Callable|None=None,request_id_factory:Callable|None=None):
  self.config=config;self.verifier=verifier;self.account_lookup=account_lookup
  self.membership_lookup=membership_lookup;self.permission_lookup=permission_lookup
  self.environment=environment;self.clock=clock;self.request_id_factory=request_id_factory or (lambda:str(uuid.uuid4()))

 def __call__(self,request:Mapping[str,Any])->dict:
  if not isinstance(request,Mapping): raise PolicyDenied("request required")
  environ=request.get("environ")
  if not isinstance(environ,Mapping): raise PolicyDenied("trusted HTTP environment required")
  method=request.get("method");path=request.get("path")
  route=ROUTES.get(path)
  if route is None or method!=route[0]: raise PolicyDenied("route not authorised")
  headers=environ
  auth=headers.get("HTTP_AUTHORIZATION","")
  if not isinstance(auth,str) or not auth.startswith("Bearer "):
   raise PolicyDenied("bearer authentication required")
  token=auth[7:].strip()
  tenant=headers.get("HTTP_X_AXIS_TENANT_ID")
  if not isinstance(tenant,str) or not tenant.strip(): raise PolicyDenied("tenant selection required")
  request_id=headers.get("HTTP_X_REQUEST_ID") or self.request_id_factory()
  correlation_id=headers.get("HTTP_X_CORRELATION_ID") or request_id
  if not isinstance(request_id,str) or len(request_id)>128 or not isinstance(correlation_id,str) or len(correlation_id)>128:
   raise PolicyDenied("invalid request correlation")
  kwargs={}
  if self.clock is not None: kwargs["now"]=int(self.clock())
  principal=authenticate_bearer_token(token=token,verifier=self.verifier,config=self.config,
   requested_tenant_id=tenant,request_id=request_id,correlation_id=correlation_id,
   environment=self.environment,account_lookup=self.account_lookup,
   membership_lookup=self.membership_lookup,permission_lookup=self.permission_lookup,**kwargs)
  _,action,permission,require_mfa,max_age=route
  classes=principal.context.granted_data_classes
  if "internal" not in classes:
   raise PolicyDenied("internal data classification grant required")
  now=int(self.clock()) if self.clock is not None else __import__("time").time()
  authorize(principal,AuthorizationRequest(action,tenant,permission,"internal",self.environment,
      require_mfa,max_age),now=int(now))
  # tenant_ref is the authoritative tenant selected and checked against active membership.
  return {"tenant_ref":principal.tenant_id,"tenant_id":principal.tenant_id,
          "actor_id":principal.account_id,"account_id":principal.account_id,
          "roles":list(principal.roles),"scopes":list(principal.context.granted_scopes),
          "permissions":list(principal.permissions),"request_id":request_id,
          "correlation_id":correlation_id,"mfa_authenticated":principal.mfa_authenticated}
