"""Strict production OIDC endpoint configuration; no secrets or tokens."""
from __future__ import annotations
import re
from dataclasses import dataclass
from urllib.parse import urlparse
class OIDCConfigurationError(ValueError):pass
@dataclass(frozen=True)
class OIDCProductionConfig:
 issuer:str
 jwks_url:str
 audience:str
 allowed_algorithms:tuple[str,...]=("RS256",)
 require_https:bool=True
 @classmethod
 def from_mapping(cls,value):
  if not isinstance(value,dict):raise OIDCConfigurationError("OIDC configuration object required")
  issuer=value.get("issuer");jwks=value.get("jwks_url");aud=value.get("audience")
  for name,url in (("issuer",issuer),("jwks_url",jwks)):
   if not isinstance(url,str) or len(url)>2048:raise OIDCConfigurationError(name+" URL required")
   p=urlparse(url)
   if p.scheme!="https" or not p.hostname or p.username or p.password or p.fragment:
    raise OIDCConfigurationError(name+" must be an absolute HTTPS URL without credentials or fragment")
  if not isinstance(aud,str) or not re.fullmatch(r"[A-Za-z0-9._:-]{2,256}",aud):raise OIDCConfigurationError("valid OIDC audience required")
  algorithms=value.get("allowed_algorithms",["RS256"])
  if algorithms!=["RS256"] and algorithms!=("RS256",):raise OIDCConfigurationError("production only permits RS256")
  return cls(issuer.rstrip("/"),jwks,aud,("RS256",),True)
