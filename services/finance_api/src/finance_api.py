"""Unified, framework-neutral AXIS finance API facade."""
from __future__ import annotations
import re
from dataclasses import dataclass
from typing import Any,Callable,Mapping
_ID=re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")
_CCY=re.compile(r"^[A-Z]{3}$")
@dataclass(frozen=True)
class FinancePrincipal:
    actor_id:str
    tenant_id:str
    permissions:frozenset[str]
@dataclass(frozen=True)
class FinanceAPIResponse:
    status:int
    body:Mapping[str,Any]
    headers:Mapping[str,str]
class UnifiedFinanceAPI:
    def __init__(self,*,earnings:Callable,payout_history:Callable,exception_queue:Callable,
                 approve_payout:Callable,authorize_release:Callable,confirm_settlement:Callable,
                 confirm_paid:Callable,audit_denial:Callable):
        self.earnings=earnings; self.payout_history=payout_history; self.exception_queue=exception_queue
        self.approve_payout=approve_payout; self.authorize_release=authorize_release
        self.confirm_settlement=confirm_settlement; self.confirm_paid=confirm_paid; self.audit_denial=audit_denial
    def _response(self,status,body,request_id):
        return FinanceAPIResponse(status,body,{"Content-Type":"application/json","Cache-Control":"no-store","X-Request-ID":request_id})
    def dispatch(self,*,principal:FinancePrincipal,method:str,path:str,query:Mapping[str,str]|None=None,
                 body:Mapping[str,Any]|None=None,request_id:str="finance-request")->FinanceAPIResponse:
        if not isinstance(principal,FinancePrincipal) or not _ID.fullmatch(principal.actor_id) or not _ID.fullmatch(principal.tenant_id):
            return self._response(401,{"error":{"code":"unauthenticated","message":"Authenticated finance principal required"}},request_id)
        if not isinstance(request_id,str) or not _ID.fullmatch(request_id):
            return self._response(400,{"error":{"code":"invalid_request_id","message":"Valid request ID required"}},"unknown")
        if method not in {"GET","POST"} or not isinstance(path,str) or len(path)>512:
            return self._response(400,{"error":{"code":"invalid_request","message":"Unsupported request"}},request_id)
        q=dict(query or {}); b=dict(body or {})
        try:
            parts=[p for p in path.split("?")[0].strip("/").split("/") if p]
            if len(parts)>=2 and parts[:2]==["v1","finance"]:
                tail=parts[2:]
                if method=="GET" and len(tail)==3 and tail[0]=="publishers" and tail[2]=="earnings":
                    self._require(principal,"publisher.finance.read"); c=q.get("currency","USD")
                    if not _CCY.fullmatch(c): return self._response(400,{"error":{"code":"invalid_currency","message":"Three-letter currency required"}},request_id)
                    return self._response(200,{"data":self._plain(self.earnings(tenant_id=principal.tenant_id,actor_id=principal.actor_id,publisher_id=tail[1],currency=c))},request_id)
                if method=="GET" and len(tail)==3 and tail[0]=="publishers" and tail[2]=="payouts":
                    self._require(principal,"publisher.finance.read"); c=q.get("currency","USD")
                    if not _CCY.fullmatch(c): return self._response(400,{"error":{"code":"invalid_currency","message":"Three-letter currency required"}},request_id)
                    return self._response(200,{"data":self._plain(self.payout_history(tenant_id=principal.tenant_id,actor_id=principal.actor_id,publisher_id=tail[1],currency=c))},request_id)
                if method=="GET" and tail==["operations","exceptions"]:
                    self._require(principal,"finance.exceptions.read"); rows=self.exception_queue(principal.tenant_id)
                    if not isinstance(rows,(list,tuple)): raise ValueError("invalid exception adapter response")
                    if any(not isinstance(x,Mapping) or x.get("tenant_id")!=principal.tenant_id for x in rows): raise ValueError("out of tenant exception")
                    return self._response(200,{"data":self._plain(rows)},request_id)
                if method=="POST" and len(tail)==3 and tail[0]=="payouts" and tail[2]=="approve":
                    self._require(principal,"finance.payout.approve")
                    v=self.approve_payout(tenant_id=principal.tenant_id,actor_id=principal.actor_id,payout_id=tail[1])
                    return self._response(200,{"data":self._plain(v)},request_id)
                if method=="POST" and len(tail)==3 and tail[0]=="payouts" and tail[2]=="authorize-release":
                    self._require(principal,"finance.payout.release")
                    v=self.authorize_release(tenant_id=principal.tenant_id,actor_id=principal.actor_id,payout_id=tail[1])
                    return self._response(200,{"data":self._plain(v)},request_id)
                if method=="POST" and len(tail)==3 and tail[0]=="settlements" and tail[2]=="confirm":
                    self._require(principal,"finance.settlement.confirm")
                    from finance_ops import SettlementEvidence
                    if not isinstance(b.get("evidence"),Mapping): return self._response(400,{"error":{"code":"evidence_required","message":"Provider evidence object required"}},request_id)
                    v=self.confirm_settlement(tenant_id=principal.tenant_id,actor_id=principal.actor_id,payout_id=tail[1],reconciliation_id=b.get("reconciliation_id"),evidence=SettlementEvidence(**b["evidence"]))
                    return self._response(200,{"data":self._plain(v)},request_id)
                if method=="POST" and len(tail)==3 and tail[0]=="payouts" and tail[2]=="confirm-paid":
                    self._require(principal,"finance.payout.confirm")
                    from finance_ops import PayoutEvidence
                    if not isinstance(b.get("evidence"),Mapping): return self._response(400,{"error":{"code":"evidence_required","message":"Provider payout evidence object required"}},request_id)
                    v=self.confirm_paid(tenant_id=principal.tenant_id,actor_id=principal.actor_id,payout_id=tail[1],evidence=PayoutEvidence(**b["evidence"]))
                    return self._response(200,{"data":self._plain(v)},request_id)
            return self._response(404,{"error":{"code":"not_found","message":"Finance endpoint not found"}},request_id)
        except PermissionError:
            try: self.audit_denial({"event":"finance.api.access_denied","tenant_id":principal.tenant_id,"actor_id":principal.actor_id,"request_id":request_id})
            except Exception: pass
            return self._response(403,{"error":{"code":"forbidden","message":"Finance permission denied"}},request_id)
        except (ValueError,TypeError,KeyError):
            return self._response(400,{"error":{"code":"invalid_request","message":"Request fields are invalid"}},request_id)
        except Exception:
            return self._response(409,{"error":{"code":"finance_operation_rejected","message":"Finance operation could not be completed under current controls"}},request_id)
    @staticmethod
    def _require(principal,permission):
        if permission not in principal.permissions: raise PermissionError(permission)
    @staticmethod
    def _plain(value):
        from dataclasses import asdict,is_dataclass
        if is_dataclass(value): return asdict(value)
        if isinstance(value,(list,tuple)): return [UnifiedFinanceAPI._plain(x) for x in value]
        if isinstance(value,Mapping): return {str(k):UnifiedFinanceAPI._plain(v) for k,v in value.items()}
        return value
