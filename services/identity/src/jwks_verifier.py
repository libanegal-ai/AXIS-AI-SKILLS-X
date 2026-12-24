"""Strict RS256 JWT/JWKS verifier for AXIS OIDC access tokens.

JWKS transport is injected so the deployment controls TLS, egress allow-list,
timeouts, redirect policy and observability. The verifier caches validated
keys for a bounded TTL and supports kid-based key rotation.
"""
from __future__ import annotations
import base64,json,threading,time
from typing import Callable,Mapping,Any
from cryptography.hazmat.primitives.asymmetric import rsa,padding
from cryptography.hazmat.primitives import hashes
from security import PolicyDenied

class JWKSVerificationError(PolicyDenied):
 pass

def _b64url_decode(value:str)->bytes:
 if not isinstance(value,str) or not value or len(value)>32768:
  raise JWKSVerificationError("invalid JWT segment")
 try:return base64.urlsafe_b64decode(value+"="*((4-len(value)%4)%4))
 except Exception:raise JWKSVerificationError("invalid base64url segment") from None

def _json_segment(value:str)->dict:
 try:
  parsed=json.loads(_b64url_decode(value).decode("utf-8"))
 except Exception:raise JWKSVerificationError("invalid JWT JSON segment") from None
 if not isinstance(parsed,dict):raise JWKSVerificationError("JWT JSON object required")
 return parsed

class RS256JWKSVerifier:
 def __init__(self,*,jwks_uri:str,fetch_json:Callable[[str],Mapping[str,Any]],
              cache_ttl_seconds:int=300,max_jwks_bytes:int=262144,
              clock:Callable[[],float]=time.time,allowed_types:tuple[str,...]=("at+jwt","JWT")):
  if not isinstance(jwks_uri,str) or not jwks_uri.startswith("https://"):
   raise ValueError("HTTPS JWKS URI required")
  if not callable(fetch_json):raise ValueError("trusted bounded JWKS fetcher required")
  if not 30<=cache_ttl_seconds<=3600:raise ValueError("JWKS cache TTL must be 30..3600 seconds")
  if not 1024<=max_jwks_bytes<=1048576:raise ValueError("JWKS response bound invalid")
  self._uri=jwks_uri;self._fetch=fetch_json;self._ttl=cache_ttl_seconds
  self._max=max_jwks_bytes;self._clock=clock;self._types=frozenset(allowed_types)
  self._lock=threading.RLock();self._keys={};self._expires=0.0

 def _load(self,force=False):
  with self._lock:
   now=self._clock()
   if not force and self._keys and now<self._expires:return self._keys
   try:doc=self._fetch(self._uri)
   except Exception:raise JWKSVerificationError("JWKS retrieval failed") from None
   if not isinstance(doc,Mapping) or not isinstance(doc.get("keys"),list):
    raise JWKSVerificationError("invalid JWKS document")
   try:
    if len(json.dumps(doc,separators=(",",":")).encode("utf-8"))>self._max:
     raise JWKSVerificationError("JWKS document too large")
   except (TypeError,ValueError):raise JWKSVerificationError("invalid JWKS encoding") from None
   keys={}
   for item in doc["keys"]:
    if not isinstance(item,Mapping):raise JWKSVerificationError("invalid JWK entry")
    kid=item.get("kid")
    if item.get("kty")!="RSA" or item.get("use","sig")!="sig" or item.get("alg","RS256")!="RS256":
     continue
    if not isinstance(kid,str) or not kid or len(kid)>256 or kid in keys:
     raise JWKSVerificationError("invalid or duplicate JWK key id")
    n=_b64url_decode(item.get("n",""));e=_b64url_decode(item.get("e",""))
    modulus=int.from_bytes(n,"big");exponent=int.from_bytes(e,"big")
    if modulus.bit_length()<2048 or modulus.bit_length()>8192 or exponent<3 or exponent%2==0:
     raise JWKSVerificationError("RSA JWK parameters outside policy")
    keys[kid]=rsa.RSAPublicNumbers(exponent,modulus).public_key()
   if not keys:raise JWKSVerificationError("no supported signing keys in JWKS")
   self._keys=keys;self._expires=now+self._ttl
   return keys

 def __call__(self,token:str,allowed_algorithms:tuple[str,...])->Mapping[str,Any]:
  if not isinstance(token,str) or len(token)>16384:raise JWKSVerificationError("invalid token size")
  parts=token.split(".")
  if len(parts)!=3:raise JWKSVerificationError("JWT compact serialization required")
  header=_json_segment(parts[0]);claims=_json_segment(parts[1])
  if header.get("alg")!="RS256" or "RS256" not in allowed_algorithms:
   raise JWKSVerificationError("JWT algorithm rejected")
  if header.get("crit"):raise JWKSVerificationError("critical JWT headers unsupported")
  typ=header.get("typ")
  if typ is not None and typ not in self._types:raise JWKSVerificationError("JWT type rejected")
  kid=header.get("kid")
  if not isinstance(kid,str) or not kid:raise JWKSVerificationError("JWT key id required")
  keys=self._load()
  key=keys.get(kid)
  if key is None:
   keys=self._load(force=True);key=keys.get(kid)
  if key is None:raise JWKSVerificationError("JWT signing key not found")
  signature=_b64url_decode(parts[2])
  try:key.verify(signature,(parts[0]+"."+parts[1]).encode("ascii"),padding.PKCS1v15(),hashes.SHA256())
  except Exception:raise JWKSVerificationError("JWT signature invalid") from None
  return claims
