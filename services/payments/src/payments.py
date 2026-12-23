"""AXIS provider-neutral payment and payout reference contracts."""
from __future__ import annotations
import hashlib, hmac, json, re, time
from dataclasses import dataclass
from typing import Any, Callable, Mapping

_ID=re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")
_HEX=re.compile(r"^[0-9a-f]{64}$")
_SUBS={"trialing","active","past_due","paused","cancelled","expired"}
class PaymentPolicyError(Exception): pass
@dataclass(frozen=True)
class VerifiedProviderEvent:
    provider:str; provider_event_id:str; event_type:str; payload_sha256:str; created_at:int; data:Mapping[str,Any]
@dataclass(frozen=True)
class LedgerEntry:
    tenant_id:str; transaction_id:str; account:str; direction:str; amount_minor:int; currency:str; entry_type:str
@dataclass(frozen=True)
class PayoutRequest:
    payout_id:str; publisher_id:str; amount_minor:int; currency:str; destination_ref:str; status:str

def ident(v,field):
    if not isinstance(v,str) or not _ID.fullmatch(v): raise PaymentPolicyError("invalid "+field)
    return v
def money(a,c):
    if type(a) is not int or a<=0: raise PaymentPolicyError("amount must be positive integer minor units")
    if not isinstance(c,str) or not re.fullmatch(r"[A-Z]{3}",c): raise PaymentPolicyError("invalid ISO currency")
    return a,c
def verify_webhook(*,raw_body:bytes,signature_header:str,secret:bytes,provider:str,now:int|None=None,tolerance_seconds:int=300):
    if not isinstance(raw_body,bytes) or not raw_body or len(raw_body)>1_000_000: raise PaymentPolicyError("invalid webhook body")
    if not isinstance(secret,bytes) or len(secret)<32: raise PaymentPolicyError("webhook secret must be at least 32 bytes")
    ident(provider,"provider")
    if not isinstance(signature_header,str) or len(signature_header)>256: raise PaymentPolicyError("invalid signature header")
    fields={}
    for part in signature_header.split(","):
        if "=" not in part: raise PaymentPolicyError("malformed signature")
        k,v=part.split("=",1)
        if k in fields: raise PaymentPolicyError("duplicate signature field")
        fields[k]=v
    if set(fields)!={"t","v1"} or not fields["t"].isdigit() or not _HEX.fullmatch(fields["v1"]): raise PaymentPolicyError("malformed signature fields")
    ts=int(fields["t"]); current=int(time.time()) if now is None else now
    if type(current) is not int or abs(current-ts)>tolerance_seconds: raise PaymentPolicyError("webhook timestamp outside tolerance")
    expected=hmac.new(secret,str(ts).encode()+b"."+raw_body,hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected,fields["v1"]): raise PaymentPolicyError("signature mismatch")
    try: payload=json.loads(raw_body.decode("utf-8"))
    except (UnicodeDecodeError,json.JSONDecodeError) as e: raise PaymentPolicyError("invalid webhook JSON") from e
    if not isinstance(payload,dict) or not isinstance(payload.get("data"),dict): raise PaymentPolicyError("invalid event shape")
    event_id=ident(payload.get("id"),"provider event id"); typ=payload.get("type")
    if not isinstance(typ,str) or not re.fullmatch(r"[a-z][a-z0-9_.-]{1,127}",typ): raise PaymentPolicyError("invalid event type")
    return VerifiedProviderEvent(provider,event_id,typ,hashlib.sha256(raw_body).hexdigest(),ts,payload["data"])
def balanced_entries(entries):
    if not entries: return False
    sums={}
    for e in entries:
        if e.direction not in {"debit","credit"} or type(e.amount_minor) is not int or e.amount_minor<=0 or not re.fullmatch(r"[A-Z]{3}",e.currency): return False
        k=(e.transaction_id,e.currency); sums.setdefault(k,{"debit":0,"credit":0})[e.direction]+=e.amount_minor
    return all(v["debit"]==v["credit"] and v["debit"]>0 for v in sums.values())

class PaymentSettlementService:
    def __init__(self,*,webhook_secrets:Mapping[str,bytes],event_get:Callable,commit_event_bundle:Callable,
                 subscription_get:Callable,commit_subscription_bundle:Callable,publisher_balance:Callable,
                 publisher_eligible:Callable,commit_payout_bundle:Callable):
        self.secrets=dict(webhook_secrets); self.event_get=event_get; self.commit_event_bundle=commit_event_bundle
        self.subscription_get=subscription_get; self.commit_subscription_bundle=commit_subscription_bundle
        self.publisher_balance=publisher_balance; self.publisher_eligible=publisher_eligible; self.commit_payout_bundle=commit_payout_bundle
    def ingest_webhook(self,*,provider,raw_body,signature_header,now=None):
        secret=self.secrets.get(provider)
        if secret is None: raise PaymentPolicyError("provider not configured")
        event=verify_webhook(raw_body=raw_body,signature_header=signature_header,secret=secret,provider=provider,now=now)
        old=self.event_get(provider,event.provider_event_id)
        if old is not None:
            if getattr(old,"payload_sha256",None)!=event.payload_sha256: raise PaymentPolicyError("event ID reused with different payload")
            return event,False
        entries=self._entries(event)
        audit={"event":"payments.provider_event.accepted","provider":provider,"provider_event_id":event.provider_event_id,"event_type":event.event_type,"payload_sha256":event.payload_sha256}
        if self.commit_event_bundle(event,entries,audit) is not True: raise PaymentPolicyError("atomic event, ledger and audit commit failed")
        return event,True
    def _entries(self,event):
        if event.event_type not in {"payment.succeeded","payment.refunded","payment.chargeback"}: return []
        d=event.data; tenant=ident(d.get("tenant_id"),"tenant id"); tx=ident(d.get("transaction_id"),"transaction id")
        amount,currency=money(d.get("amount_minor"),d.get("currency"))
        if event.event_type=="payment.succeeded":
            entries=[LedgerEntry(tenant,tx,"provider_clearing","debit",amount,currency,"payment"),LedgerEntry(tenant,tx,"customer_receivable","credit",amount,currency,"payment")]
        else:
            entries=[LedgerEntry(tenant,tx,"refund_chargeback_expense","debit",amount,currency,event.event_type),LedgerEntry(tenant,tx,"provider_clearing","credit",amount,currency,event.event_type)]
        if not balanced_entries(entries): raise PaymentPolicyError("unbalanced journal")
        return entries
    def update_subscription(self,*,tenant_id,subscription_id,target,provider_event_id,period_start,period_end):
        tenant=ident(tenant_id,"tenant id"); sid=ident(subscription_id,"subscription id"); ident(provider_event_id,"provider event id")
        if target not in _SUBS: raise PaymentPolicyError("invalid subscription state")
        if type(period_start) is not int or (period_end is not None and (type(period_end) is not int or period_end<=period_start)): raise PaymentPolicyError("invalid billing period")
        old=self.subscription_get(tenant,sid); previous=getattr(old,"status",None) if old is not None else None
        if previous in {"cancelled","expired"} and target not in {"cancelled","expired"}: raise PaymentPolicyError("terminal subscription cannot reactivate; create a new subscription")
        record={"tenant_id":tenant,"subscription_id":sid,"status":target,"provider_event_id":provider_event_id,"period_start":period_start,"period_end":period_end}
        audit={"event":"payments.subscription.status_changed","tenant_id":tenant,"subscription_id":sid,"from":previous,"to":target,"provider_event_id":provider_event_id}
        if self.commit_subscription_bundle(record,audit) is not True: raise PaymentPolicyError("atomic subscription and audit commit failed")
        return record
    def request_payout(self,*,payout_id,publisher_id,amount_minor,currency,destination_ref):
        pid=ident(payout_id,"payout id"); publisher=ident(publisher_id,"publisher id"); dest=ident(destination_ref,"destination reference")
        amount,ccy=money(amount_minor,currency)
        if self.publisher_eligible(publisher) is not True: raise PaymentPolicyError("publisher not eligible")
        available=self.publisher_balance(publisher,ccy)
        if type(available) is not int or available<amount: raise PaymentPolicyError("insufficient settled publisher balance")
        request=PayoutRequest(pid,publisher,amount,ccy,dest,"requested")
        audit={"event":"payments.publisher_payout.requested","payout_id":pid,"publisher_id":publisher,"amount_minor":amount,"currency":ccy}
        if self.commit_payout_bundle(request,audit) is not True: raise PaymentPolicyError("atomic payout request and audit commit failed")
        return request
