"""Opaque session lifecycle policy; persistence is provided by trusted host adapters.

Raw bearer secrets are returned once and never passed to storage callbacks.
Every authentication checks current account credential_version so global password
recovery invalidates sessions across all tenants.
"""
from __future__ import annotations
import hashlib, re, secrets, time
from dataclasses import dataclass
from typing import Any, Callable, Mapping
from security import PolicyDenied

_ID=re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")
@dataclass(frozen=True)
class SessionPrincipal:
    session_id:str
    account_id:str
    tenant_id:str|None
    credential_version:int
    expires_at:int

def token_digest(token:str)->str:
    if not isinstance(token,str) or len(token)<32 or len(token)>256:
        raise PolicyDenied("invalid session token")
    return hashlib.sha256(token.encode("utf-8")).hexdigest()

def create_session(*,account_id:str,tenant_id:str|None,credential_version:int,expires_at:int,
                   insert_session:Callable[[Mapping[str,Any]],Mapping[str,Any]],now:int|None=None)->tuple[str,Mapping[str,Any]]:
    current=int(time.time()) if now is None else int(now)
    if not isinstance(account_id,str) or not _ID.fullmatch(account_id): raise PolicyDenied("invalid account")
    if tenant_id is not None and (not isinstance(tenant_id,str) or not _ID.fullmatch(tenant_id)): raise PolicyDenied("invalid tenant")
    if not isinstance(credential_version,int) or credential_version<1: raise PolicyDenied("invalid credential version")
    if not isinstance(expires_at,int) or expires_at<=current or expires_at>current+86400*90: raise PolicyDenied("session expiry outside policy")
    raw=secrets.token_urlsafe(48)
    record={"account_id":account_id,"tenant_id":tenant_id,"token_hash":token_digest(raw),
            "credential_version":credential_version,"expires_at":expires_at}
    stored=insert_session(record)
    if not isinstance(stored,Mapping) or not isinstance(stored.get("id"),str): raise PolicyDenied("session persistence failed")
    return raw,dict(stored)

def authenticate_session(*,token:str,lookup_by_hash:Callable[[str],Mapping[str,Any]|None],
                          account_version_lookup:Callable[[str],int|None],now:int|None=None)->SessionPrincipal:
    current=int(time.time()) if now is None else int(now)
    digest=token_digest(token)
    row=lookup_by_hash(digest)
    if not isinstance(row,Mapping): raise PolicyDenied("session not found")
    if row.get("revoked_at") is not None or row.get("status","active")!="active": raise PolicyDenied("session revoked")
    if not isinstance(row.get("expires_at"),int) or row["expires_at"]<=current: raise PolicyDenied("session expired")
    account_id=row.get("account_id"); session_id=row.get("id")
    if not isinstance(account_id,str) or not _ID.fullmatch(account_id) or not isinstance(session_id,str): raise PolicyDenied("invalid session record")
    version=account_version_lookup(account_id)
    if not isinstance(version,int) or version<1 or row.get("credential_version")!=version:
        raise PolicyDenied("session invalidated by credential change")
    tenant=row.get("tenant_id")
    if tenant is not None and (not isinstance(tenant,str) or not _ID.fullmatch(tenant)): raise PolicyDenied("invalid session tenant")
    return SessionPrincipal(session_id,account_id,tenant,version,row["expires_at"])

def revoke_session(*,session_id:str,account_id:str,revoke_one:Callable[[str,str,str],bool],reason:str="user_logout")->bool:
    if not _ID.fullmatch(session_id) or not _ID.fullmatch(account_id): raise PolicyDenied("invalid session identity")
    if not isinstance(reason,str) or not re.fullmatch(r"[a-z][a-z0-9_:-]{1,63}",reason): raise PolicyDenied("invalid revocation reason")
    return revoke_one(session_id,account_id,reason) is True

def revoke_all_account_sessions(*,account_id:str,revoke_all:Callable[[str,str],int],reason:str="global_credential_reset")->int:
    """Host callback must revoke every active session for account across all tenants."""
    if not _ID.fullmatch(account_id): raise PolicyDenied("invalid account")
    count=revoke_all(account_id,reason)
    if not isinstance(count,int) or count<0: raise PolicyDenied("session revocation persistence failed")
    return count
