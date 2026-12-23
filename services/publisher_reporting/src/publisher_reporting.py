"""Publisher-scoped earnings, financial reports and payout control reference."""
from __future__ import annotations
import hashlib,json,re
from dataclasses import dataclass,asdict
from typing import Any,Callable,Mapping,Sequence

_ID=re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")
_CCY=re.compile(r"^[A-Z]{3}$")
class ReportingPolicyError(Exception): pass
@dataclass(frozen=True)
class LedgerActivity:
    tenant_id:str
    publisher_id:str
    event_id:str
    account_code:str
    direction:str
    amount_minor:int
    currency:str
    settlement_status:str
    occurred_at:str
@dataclass(frozen=True)
class PayoutActivity:
    payout_id:str
    publisher_id:str
    amount_minor:int
    currency:str
    status:str
    requested_at:str
    settled_at:str|None=None
    provider_reference:str|None=None
@dataclass(frozen=True)
class EarningsSnapshot:
    tenant_id:str
    publisher_id:str
    currency:str
    gross_earned_minor:int
    refunds_minor:int
    chargebacks_minor:int
    tax_withheld_minor:int
    processor_fees_minor:int
    net_revenue_minor:int
    paid_out_minor:int
    pending_payout_minor:int
    available_balance_minor:int
    reserved_or_disputed_minor:int
    unsettled_minor:int
    generated_at:str
    payload_sha256:str

def _id(v,n):
    if not isinstance(v,str) or not _ID.fullmatch(v): raise ReportingPolicyError("invalid "+n)
    return v
def _money(v):
    if type(v) is not int or v<0: raise ReportingPolicyError("amount must be non-negative integer minor units")
    return v
def _ccy(v):
    if not isinstance(v,str) or not _CCY.fullmatch(v): raise ReportingPolicyError("invalid currency")
    return v

class PublisherFinanceReporting:
    """Read-only report service; all data access and authorization are host injected."""
    def __init__(self,*,authorize:Callable[[str,str,str],bool],
                 ledger_read:Callable[[str,str,str],Sequence[LedgerActivity]],
                 payouts_read:Callable[[str,str,str],Sequence[PayoutActivity]],
                 generated_at:Callable[[],str],
                 commit_report_audit:Callable[[Mapping[str,Any]],bool]):
        self.authorize=authorize; self.ledger_read=ledger_read; self.payouts_read=payouts_read
        self.generated_at=generated_at; self.commit_report_audit=commit_report_audit
    def earnings(self,*,tenant_id:str,actor_id:str,publisher_id:str,currency:str)->EarningsSnapshot:
        tenant=_id(tenant_id,"tenant id"); actor=_id(actor_id,"actor id")
        publisher=_id(publisher_id,"publisher id"); ccy=_ccy(currency)
        if self.authorize(actor,tenant,"publisher.finance.read:"+publisher) is not True:
            raise ReportingPolicyError("publisher finance access denied")
        ledger=self.ledger_read(tenant,publisher,ccy); payouts=self.payouts_read(tenant,publisher,ccy)
        totals={"gross":0,"refund":0,"chargeback":0,"tax":0,"fee":0,"publisher_credit":0,
                "unsettled":0,"held":0}
        for x in ledger:
            if not isinstance(x,LedgerActivity) or x.tenant_id!=tenant or x.publisher_id!=publisher or x.currency!=ccy:
                raise ReportingPolicyError("ledger adapter returned out-of-scope row")
            _id(x.event_id,"ledger event"); _money(x.amount_minor)
            if x.direction not in {"debit","credit"}: raise ReportingPolicyError("invalid ledger direction")
            if x.account_code=="publisher_payable" and x.direction=="credit":
                totals["publisher_credit"]+=x.amount_minor
                if x.settlement_status=="unsettled": totals["unsettled"]+=x.amount_minor
                elif x.settlement_status in {"reserved","disputed","compliance_hold"}: totals["held"]+=x.amount_minor
                elif x.settlement_status=="settled": pass
                else: raise ReportingPolicyError("unknown publisher ledger settlement status")
            elif x.account_code in {"refund_expense","publisher_refund"} and x.direction=="debit":
                totals["refund"]+=x.amount_minor
            elif x.account_code in {"chargeback_expense","publisher_chargeback"} and x.direction=="debit":
                totals["chargeback"]+=x.amount_minor
            elif x.account_code=="tax_payable" and x.direction=="credit": totals["tax"]+=x.amount_minor
            elif x.account_code=="processor_fee_payable" and x.direction=="credit": totals["fee"]+=x.amount_minor
            elif x.account_code=="publisher_gross" and x.direction=="credit": totals["gross"]+=x.amount_minor
        paid=0; pending=0
        for p in payouts:
            if not isinstance(p,PayoutActivity) or p.publisher_id!=publisher or p.currency!=ccy:
                raise ReportingPolicyError("payout adapter returned out-of-scope row")
            _id(p.payout_id,"payout id"); _money(p.amount_minor)
            if p.status in {"paid","settled"}: paid+=p.amount_minor
            elif p.status in {"requested","approved","processing","submitted"}: pending+=p.amount_minor
            elif p.status in {"rejected","cancelled","failed"}: pass
            else: raise ReportingPolicyError("unknown payout status")
        net=max(0,totals["publisher_credit"]-totals["refund"]-totals["chargeback"])
        available=max(0,net-paid-pending-totals["held"]-totals["unsettled"])
        generated=self.generated_at()
        payload={"tenant_id":tenant,"publisher_id":publisher,"currency":ccy,
          "gross_earned_minor":totals["gross"],"refunds_minor":totals["refund"],
          "chargebacks_minor":totals["chargeback"],"tax_withheld_minor":totals["tax"],
          "processor_fees_minor":totals["fee"],"net_revenue_minor":net,
          "paid_out_minor":paid,"pending_payout_minor":pending,"available_balance_minor":available,
          "reserved_or_disputed_minor":totals["held"],"unsettled_minor":totals["unsettled"],
          "generated_at":generated}
        digest=hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(",",":")).encode()).hexdigest()
        audit={"event":"finance.publisher_earnings.viewed","tenant_id":tenant,
               "actor_id":actor,"publisher_id":publisher,"currency":ccy,"payload_sha256":digest}
        if self.commit_report_audit(audit) is not True: raise ReportingPolicyError("earnings report audit failed")
        return EarningsSnapshot(**payload,payload_sha256=digest)
    def payout_history(self,*,tenant_id:str,actor_id:str,publisher_id:str,currency:str)->tuple[PayoutActivity,...]:
        tenant=_id(tenant_id,"tenant id"); actor=_id(actor_id,"actor id")
        publisher=_id(publisher_id,"publisher id"); ccy=_ccy(currency)
        if self.authorize(actor,tenant,"publisher.finance.read:"+publisher) is not True:
            raise ReportingPolicyError("publisher finance access denied")
        rows=self.payouts_read(tenant,publisher,ccy)
        for p in rows:
            if not isinstance(p,PayoutActivity) or p.publisher_id!=publisher or p.currency!=ccy:
                raise ReportingPolicyError("payout adapter returned out-of-scope row")
        if self.commit_report_audit({"event":"finance.publisher_payout_history.viewed","tenant_id":tenant,
            "actor_id":actor,"publisher_id":publisher,"currency":ccy}) is not True:
            raise ReportingPolicyError("payout history audit failed")
        return tuple(rows)
