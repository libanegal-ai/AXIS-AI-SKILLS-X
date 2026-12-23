"""AXIS finance operations, settlement controls and maker-checker payout authorisation."""
from __future__ import annotations
import hashlib,json,re
from dataclasses import dataclass,asdict
from typing import Any,Callable,Mapping

_ID=re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")
_HEX=re.compile(r"^[0-9a-f]{64}$")
_CCY=re.compile(r"^[A-Z]{3}$")
class FinanceOpsError(Exception): pass

@dataclass(frozen=True)
class PayoutCase:
    tenant_id:str
    payout_id:str
    publisher_id:str
    amount_minor:int
    currency:str
    status:str
    requested_by:str
@dataclass(frozen=True)
class ReconciliationCase:
    tenant_id:str
    reconciliation_id:str
    provider:str
    matched_count:int
    exception_count:int
    status:str
@dataclass(frozen=True)
class SettlementEvidence:
    provider:str
    provider_account_ref:str
    settlement_reference:str
    amount_minor:int
    currency:str
    evidence_sha256:str
    confirmed_at:str
@dataclass(frozen=True)
class PayoutEvidence:
    provider:str
    provider_reference:str
    payout_id:str
    amount_minor:int
    currency:str
    evidence_sha256:str
    confirmed_at:str
@dataclass(frozen=True)
class FinanceOpsState:
    tenant_id:str
    payout_id:str
    reconciliation_id:str|None
    settlement_reference:str|None
    settlement_evidence_sha256:str|None
    settlement_confirmed:bool
    approved_by:str|None
    release_authorized_by:str|None
    payout_paid:bool
    payout_evidence_sha256:str|None
    version:int

def _id(v,n):
    if not isinstance(v,str) or not _ID.fullmatch(v): raise FinanceOpsError("invalid "+n)
    return v
def _money(v):
    if type(v) is not int or v<=0: raise FinanceOpsError("amount must be positive integer minor units")
    return v
def _currency(v):
    if not isinstance(v,str) or not _CCY.fullmatch(v): raise FinanceOpsError("invalid currency")
    return v
def _sha(v):
    if not isinstance(v,str) or not _HEX.fullmatch(v): raise FinanceOpsError("invalid evidence SHA-256")
    return v
def _digest(v):
    return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()

class FinanceOperationsService:
    """Control plane only. Host adapters own durable storage, authorization and provider verification."""
    def __init__(self,*,authorize:Callable[[str,str,str],bool],
                 payout_get:Callable[[str,str],PayoutCase|None],
                 reconciliation_get:Callable[[str,str],ReconciliationCase|None],
                 state_get:Callable[[str,str],FinanceOpsState|None],
                 publisher_balance:Callable[[str,str,str],int],
                 publisher_eligible:Callable[[str,str],bool],
                 verify_settlement_evidence:Callable[[SettlementEvidence],bool],
                 verify_payout_evidence:Callable[[PayoutEvidence],bool],
                 commit_transition_bundle:Callable[[FinanceOpsState,Mapping[str,Any]],bool]):
        self.authorize=authorize; self.payout_get=payout_get; self.reconciliation_get=reconciliation_get
        self.state_get=state_get; self.publisher_balance=publisher_balance
        self.publisher_eligible=publisher_eligible; self.verify_settlement_evidence=verify_settlement_evidence
        self.verify_payout_evidence=verify_payout_evidence; self.commit_transition_bundle=commit_transition_bundle
    def _actor(self,tenant,actor,permission):
        t=_id(tenant,"tenant id"); a=_id(actor,"actor id")
        if self.authorize(a,t,permission) is not True: raise FinanceOpsError("finance permission denied")
        return t,a
    def _payout(self,tenant,payout_id):
        p=self.payout_get(tenant,payout_id)
        if not isinstance(p,PayoutCase) or p.tenant_id!=tenant or p.payout_id!=payout_id:
            raise FinanceOpsError("payout not found in tenant scope")
        _id(p.publisher_id,"publisher id"); _id(p.requested_by,"requesting actor")
        _money(p.amount_minor); _currency(p.currency)
        if p.status not in {"requested","approved","release_authorized","submitted","paid","failed","cancelled"}:
            raise FinanceOpsError("unknown payout state")
        return p
    def _state(self,tenant,payout_id):
        s=self.state_get(tenant,payout_id)
        if s is None:
            return FinanceOpsState(tenant,payout_id,None,None,None,False,None,None,False,None,0)
        if not isinstance(s,FinanceOpsState) or s.tenant_id!=tenant or s.payout_id!=payout_id:
            raise FinanceOpsError("invalid or out-of-scope finance operations state")
        return s
    def _commit(self,state,event,actor,details):
        audit={"event":event,"tenant_id":state.tenant_id,"payout_id":state.payout_id,
               "actor_id":actor,"state_version":state.version,"details":dict(details)}
        if self.commit_transition_bundle(state,audit) is not True:
            raise FinanceOpsError("atomic finance state and audit commit failed")
        return state
    def confirm_provider_settlement(self,*,tenant_id:str,actor_id:str,payout_id:str,
                                    reconciliation_id:str,evidence:SettlementEvidence)->FinanceOpsState:
        tenant,actor=self._actor(tenant_id,actor_id,"finance.settlement.confirm")
        pid=_id(payout_id,"payout id"); rid=_id(reconciliation_id,"reconciliation id")
        p=self._payout(tenant,pid); old=self._state(tenant,pid)
        if old.settlement_confirmed: raise FinanceOpsError("provider settlement already confirmed")
        r=self.reconciliation_get(tenant,rid)
        if not isinstance(r,ReconciliationCase) or r.tenant_id!=tenant or r.reconciliation_id!=rid:
            raise FinanceOpsError("reconciliation not found in tenant scope")
        if r.exception_count!=0 or r.matched_count<1 or r.status!="completed":
            raise FinanceOpsError("settlement requires completed exception-free reconciliation")
        if not isinstance(evidence,SettlementEvidence): raise FinanceOpsError("settlement evidence required")
        _id(evidence.provider,"provider"); _id(evidence.provider_account_ref,"provider account")
        _id(evidence.settlement_reference,"settlement reference"); _money(evidence.amount_minor)
        _currency(evidence.currency); _sha(evidence.evidence_sha256)
        if evidence.amount_minor!=p.amount_minor or evidence.currency!=p.currency:
            raise FinanceOpsError("settlement evidence amount or currency mismatch")
        if self.verify_settlement_evidence(evidence) is not True:
            raise FinanceOpsError("provider settlement evidence verification failed")
        new=FinanceOpsState(tenant,pid,rid,evidence.settlement_reference,evidence.evidence_sha256,
            True,old.approved_by,old.release_authorized_by,old.payout_paid,old.payout_evidence_sha256,old.version+1)
        return self._commit(new,"finance.provider_settlement.confirmed",actor,
            {"reconciliation_id":rid,"provider":evidence.provider,"settlement_reference":evidence.settlement_reference,
             "amount_minor":evidence.amount_minor,"currency":evidence.currency,"evidence_sha256":evidence.evidence_sha256})
    def approve_payout(self,*,tenant_id:str,actor_id:str,payout_id:str)->FinanceOpsState:
        tenant,actor=self._actor(tenant_id,actor_id,"finance.payout.approve")
        pid=_id(payout_id,"payout id"); p=self._payout(tenant,pid); old=self._state(tenant,pid)
        if p.status!="requested" or old.approved_by is not None: raise FinanceOpsError("payout is not awaiting approval")
        if actor==p.requested_by: raise FinanceOpsError("requester cannot approve own payout")
        if not self.publisher_eligible(tenant,p.publisher_id): raise FinanceOpsError("publisher is not payout eligible")
        available=self.publisher_balance(tenant,p.publisher_id,p.currency)
        if type(available) is not int or available<p.amount_minor: raise FinanceOpsError("insufficient reconciled settled balance")
        new=FinanceOpsState(tenant,pid,old.reconciliation_id,old.settlement_reference,
            old.settlement_evidence_sha256,old.settlement_confirmed,actor,None,False,None,old.version+1)
        return self._commit(new,"finance.payout.approved",actor,
            {"publisher_id":p.publisher_id,"amount_minor":p.amount_minor,"currency":p.currency,
             "requester_id":p.requested_by,"available_balance_minor":available})
    def authorize_payout_release(self,*,tenant_id:str,actor_id:str,payout_id:str)->FinanceOpsState:
        tenant,actor=self._actor(tenant_id,actor_id,"finance.payout.release")
        pid=_id(payout_id,"payout id"); p=self._payout(tenant,pid); old=self._state(tenant,pid)
        if p.status!="requested" or old.approved_by is None or old.release_authorized_by is not None:
            raise FinanceOpsError("payout is not ready for release authorisation")
        if actor in {p.requested_by,old.approved_by}:
            raise FinanceOpsError("release authoriser must be independent of requester and approver")
        if not self.publisher_eligible(tenant,p.publisher_id): raise FinanceOpsError("publisher is not payout eligible")
        available=self.publisher_balance(tenant,p.publisher_id,p.currency)
        if type(available) is not int or available<p.amount_minor: raise FinanceOpsError("settled balance changed or insufficient")
        new=FinanceOpsState(tenant,pid,old.reconciliation_id,old.settlement_reference,
            old.settlement_evidence_sha256,old.settlement_confirmed,old.approved_by,actor,
            False,None,old.version+1)
        return self._commit(new,"finance.payout.release_authorized",actor,
            {"publisher_id":p.publisher_id,"amount_minor":p.amount_minor,"currency":p.currency,
             "approved_by":old.approved_by,"available_balance_minor":available,
             "instruction_only":True,"money_moved":False})
    def confirm_payout_paid(self,*,tenant_id:str,actor_id:str,payout_id:str,
                            evidence:PayoutEvidence)->FinanceOpsState:
        tenant,actor=self._actor(tenant_id,actor_id,"finance.payout.confirm")
        pid=_id(payout_id,"payout id"); p=self._payout(tenant,pid); old=self._state(tenant,pid)
        if old.release_authorized_by is None or p.status in {"paid","failed","cancelled"}:
            raise FinanceOpsError("payout has no authorised release or is terminal")
        if old.payout_paid: raise FinanceOpsError("payout already marked paid")
        if not isinstance(evidence,PayoutEvidence): raise FinanceOpsError("provider payout evidence required")
        _id(evidence.provider,"provider"); _id(evidence.provider_reference,"provider reference")
        if evidence.payout_id!=pid: raise FinanceOpsError("payout evidence reference mismatch")
        _money(evidence.amount_minor); _currency(evidence.currency); _sha(evidence.evidence_sha256)
        if evidence.amount_minor!=p.amount_minor or evidence.currency!=p.currency:
            raise FinanceOpsError("payout evidence amount or currency mismatch")
        if self.verify_payout_evidence(evidence) is not True: raise FinanceOpsError("provider payout evidence verification failed")
        new=FinanceOpsState(tenant,pid,old.reconciliation_id,old.settlement_reference,
            old.settlement_evidence_sha256,old.settlement_confirmed,old.approved_by,
            old.release_authorized_by,True,evidence.evidence_sha256,old.version+1)
        return self._commit(new,"finance.payout.provider_confirmed_paid",actor,
            {"provider":evidence.provider,"provider_reference":evidence.provider_reference,
             "amount_minor":evidence.amount_minor,"currency":evidence.currency,
             "evidence_sha256":evidence.evidence_sha256,"provider_confirmation":True})
