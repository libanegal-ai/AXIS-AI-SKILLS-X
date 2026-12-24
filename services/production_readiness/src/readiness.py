"""Fail-closed production readiness probe from injected dependency checks."""
from __future__ import annotations
from typing import Callable,Mapping
REQUIRED_DEPENDENCIES=("database","oidc_jwks","kms_hsm","signed_tenant_context","audit_store","queue")
class ReadinessProbe:
 def __init__(self,*,checks:Mapping[str,Callable[[],bool]]):
  if not isinstance(checks,Mapping) or set(checks)!=set(REQUIRED_DEPENDENCIES) or any(not callable(x) for x in checks.values()):
   raise ValueError("all six production dependency checks are mandatory")
  self.checks=dict(checks)
 def __call__(self):
  results={}
  for name,check in self.checks.items():
   try:results[name]=check() is True
   except Exception:results[name]=False
  return all(results.values())
 def details(self):
  results={}
  for name,check in self.checks.items():
   try:results[name]=check() is True
   except Exception:results[name]=False
  return {"ready":all(results.values()),"dependencies":results}
