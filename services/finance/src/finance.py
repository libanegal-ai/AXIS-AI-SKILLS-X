"""AXIS append-only double-entry accounting and reconciliation reference."""
from __future__ import annotations
import hashlib, json, re
from dataclasses import dataclass, asdict
from typing import Any, Callable, Mapping, Sequence

_ID=re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")
_CCY=re.compile(r"^[A-Z]{3}$")
class FinancePolicyError(Exception): pass

@dataclass(frozen=True)
class JournalLine:
    account_code:str
    direction:str
    amount_minor:int
    currency:str
    memo:str=""
@dataclass(frozen=True)
class Journal:
    tenant_id:str
    journal_id:str
    source_type:str
    source_id:str
    lines:tuple[JournalLine,...]
    payload_sha256:str
@dataclass(frozen=True)
class StatementLine:
    provider:str
    provider_account_ref:str
    provider_transaction_ref:str
    transaction_id:str
    amount_minor:int
    currency:str
    direction:str
@dataclass(frozen=True)
class ReconciliationItem:
    provider_transaction_ref:str
    transaction_id:str
    currency:str
    provider_amount_minor:int|None
    ledger_amount_minor:int|None
    status:str
    variance_minor:int
@dataclass(frozen=True)
class ReconciliationResult:
    tenant_id:str
    reconciliation_id:str
    provider:str
    items:tuple[ReconciliationItem,...]
    matched_count:int
    exception_count:int
    payload_sha256:str

def _id(value,field):
    if not isinstance(value,str) or not _ID.fullmatch(value): raise FinancePolicyError("invalid "+field)
    return value
def _currency(value):
    if not isinstance(value,str) or not _CCY.fullmatch(value): raise FinancePolicyError("invalid currency")
    return value
def _amount(value):
    if type(value) is not int or value<=0: raise FinancePolicyError("amount must be positive integer minor units")
    return value
def _digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()

def validate_journal(lines:Sequence[JournalLine])->bool:
    if not isinstance(lines,(tuple,list)) or len(lines)<2: return False
    totals={}
    for line in lines:
        if not isinstance(line,JournalLine) or line.direction not in {"debit","credit"}: return False
        if not isinstance(line.account_code,str) or not _ID.fullmatch(line.account_code): return False
        if type(line.amount_minor) is not int or line.amount_minor<=0 or not isinstance(line.currency,str) or not _CCY.fullmatch(line.currency): return False
        key=line.currency; totals.setdefault(key,{"debit":0,"credit":0})[line.direction]+=line.amount_minor
    return all(v["debit"]==v["credit"] and v["debit"]>0 for v in totals.values())

def build_capture_journal(*,gross_minor:int,tax_minor:int,processor_fee_minor:int,
                          publisher_share_bps:int,currency:str)->tuple[JournalLine,...]:
    gross=_amount(gross_minor); tax=processor_fee_minor*0+tax_minor
    fee=processor_fee_minor; ccy=_currency(currency)
    if type(tax) is not int or type(fee) is not int or tax<0 or fee<0 or tax+fee>gross:
        raise FinancePolicyError("tax and processor fee exceed gross")
    if type(publisher_share_bps) is not int or not 0<=publisher_share_bps<=10000:
        raise FinancePolicyError("publisher share must be 0..10000 basis points")
    distributable=gross-tax-fee
    publisher=(distributable*publisher_share_bps)//10000
    platform=distributable-publisher
    lines=[JournalLine("provider_receivable","debit",gross,ccy,"gross customer payment"),
           JournalLine("tax_payable","credit",tax,ccy,"tax withheld")]
    if fee: lines.append(JournalLine("processor_fee_payable","credit",fee,ccy,"provider fee withheld at settlement"))
    if publisher: lines.append(JournalLine("publisher_payable","credit",publisher,ccy,"publisher revenue share"))
    if platform: lines.append(JournalLine("platform_revenue","credit",platform,ccy,"platform revenue share"))
    if not validate_journal(lines): raise FinancePolicyError("capture journal is not balanced")
    return tuple(lines)

def build_settlement_journal(*,gross_minor:int,processor_fee_minor:int,currency:str)->tuple[JournalLine,...]:
    gross=_amount(gross_minor); fee=processor_fee_minor; ccy=_currency(currency)
    if type(fee) is not int or fee<0 or fee>gross: raise FinancePolicyError("invalid provider fee")
    lines=[JournalLine("bank_cash","debit",gross-fee,ccy,"net provider settlement")]
    if fee: lines.append(JournalLine("processor_fee_payable","debit",fee,ccy,"provider fee settled"))
    lines.append(JournalLine("provider_receivable","credit",gross,ccy,"provider receivable cleared"))
    if not validate_journal(lines): raise FinancePolicyError("settlement journal is not balanced")
    return tuple(lines)

def reverse_journal(original:Journal,*,new_journal_id:str,source_id:str)->Journal:
    _id(new_journal_id,"reversal journal id"); _id(source_id,"reversal source id")
    lines=tuple(JournalLine(x.account_code,"credit" if x.direction=="debit" else "debit",
                            x.amount_minor,x.currency,"reversal: "+x.memo) for x in original.lines)
    if not validate_journal(lines): raise FinancePolicyError("original journal cannot be reversed")
    body={"tenant_id":original.tenant_id,"journal_id":new_journal_id,"source_type":"reversal",
          "source_id":source_id,"lines":[asdict(x) for x in lines]}
    return Journal(original.tenant_id,new_journal_id,"reversal",source_id,lines,_digest(body))

class FinancialAccountingService:
    def __init__(self,*,journal_get:Callable[[str,str],Any],
                 commit_journal_bundle:Callable[[Journal,Mapping[str,Any]],bool],
                 reconciliation_get:Callable[[str,str],Any],
                 commit_reconciliation_bundle:Callable[[ReconciliationResult,Mapping[str,Any]],bool]):
        self.journal_get=journal_get; self.commit_journal_bundle=commit_journal_bundle
        self.reconciliation_get=reconciliation_get; self.commit_reconciliation_bundle=commit_reconciliation_bundle
    def post_journal(self,*,tenant_id:str,journal_id:str,source_type:str,source_id:str,
                     lines:Sequence[JournalLine])->tuple[Journal,bool]:
        tenant=_id(tenant_id,"tenant id"); jid=_id(journal_id,"journal id")
        stype=_id(source_type,"source type"); sid=_id(source_id,"source id")
        if not validate_journal(lines): raise FinancePolicyError("journal must balance per currency")
        body={"tenant_id":tenant,"journal_id":jid,"source_type":stype,"source_id":sid,
              "lines":[asdict(x) for x in lines]}
        digest=_digest(body); existing=self.journal_get(tenant,jid)
        if existing is not None:
            if existing.payload_sha256!=digest: raise FinancePolicyError("journal id reused with different content")
            return existing,False
        journal=Journal(tenant,jid,stype,sid,tuple(lines),digest)
        audit={"event":"finance.journal.posted","tenant_id":tenant,"journal_id":jid,
               "source_type":stype,"source_id":sid,"payload_sha256":digest,
               "line_count":len(lines)}
        if self.commit_journal_bundle(journal,audit) is not True:
            raise FinancePolicyError("atomic journal and audit commit failed")
        return journal,True
    def reconcile(self,*,tenant_id:str,reconciliation_id:str,provider:str,
                  statement_lines:Sequence[StatementLine],
                  expected_lines:Sequence[StatementLine])->tuple[ReconciliationResult,bool]:
        tenant=_id(tenant_id,"tenant id"); rid=_id(reconciliation_id,"reconciliation id"); prov=_id(provider,"provider")
        if not isinstance(statement_lines,(tuple,list)) or not isinstance(expected_lines,(tuple,list)):
            raise FinancePolicyError("reconciliation inputs must be lists")
        def validate(rows):
            seen=set()
            for row in rows:
                if not isinstance(row,StatementLine) or row.provider!=prov: raise FinancePolicyError("invalid or mixed-provider statement row")
                _id(row.provider_account_ref,"provider account"); _id(row.provider_transaction_ref,"provider transaction")
                _id(row.transaction_id,"transaction id"); _amount(row.amount_minor); _currency(row.currency)
                if row.direction not in {"credit","debit"}: raise FinancePolicyError("invalid statement direction")
                key=(row.provider_transaction_ref,row.currency)
                if key in seen: raise FinancePolicyError("duplicate transaction reference in reconciliation input")
                seen.add(key)
            return { (x.provider_transaction_ref,x.currency):x for x in rows }
        provider_map=validate(statement_lines); ledger_map=validate(expected_lines)
        items=[]
        for key in sorted(set(provider_map)|set(ledger_map)):
            p=provider_map.get(key); l=ledger_map.get(key)
            if p is None:
                status="ledger_only"; pa=None; la=l.amount_minor; variance=-la; tx=l.transaction_id
            elif l is None:
                status="provider_only"; pa=p.amount_minor; la=None; variance=pa; tx=p.transaction_id
            elif p.transaction_id!=l.transaction_id or p.direction!=l.direction:
                status="reference_mismatch"; pa=p.amount_minor; la=l.amount_minor; variance=pa-la; tx=p.transaction_id
            elif p.amount_minor!=l.amount_minor:
                status="amount_mismatch"; pa=p.amount_minor; la=l.amount_minor; variance=pa-la; tx=p.transaction_id
            else:
                status="matched"; pa=p.amount_minor; la=l.amount_minor; variance=0; tx=p.transaction_id
            items.append(ReconciliationItem(key[0],tx,key[1],pa,la,status,variance))
        payload={"tenant_id":tenant,"reconciliation_id":rid,"provider":prov,
                 "items":[asdict(x) for x in items]}
        digest=_digest(payload); existing=self.reconciliation_get(tenant,rid)
        if existing is not None:
            if existing.payload_sha256!=digest: raise FinancePolicyError("reconciliation id reused with different content")
            return existing,False
        matched=sum(x.status=="matched" for x in items); exceptions=len(items)-matched
        result=ReconciliationResult(tenant,rid,prov,tuple(items),matched,exceptions,digest)
        audit={"event":"finance.reconciliation.completed","tenant_id":tenant,
               "reconciliation_id":rid,"provider":prov,"matched_count":matched,
               "exception_count":exceptions,"payload_sha256":digest}
        if self.commit_reconciliation_bundle(result,audit) is not True:
            raise FinancePolicyError("atomic reconciliation and audit commit failed")
        return result,True
