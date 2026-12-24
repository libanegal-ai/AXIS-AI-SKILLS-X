"""Publisher payout settlement and finance journal verification boundary."""
from __future__ import annotations
import hashlib,json,re
from dataclasses import asdict
from typing import Callable,Mapping
from finance import Journal,JournalLine,validate_journal
class PayoutSettlementError(RuntimeError):pass
_ID=re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")
class PayoutSettlementCoordinator:
 def __init__(self,*,payout_get:Callable,settlement_get:Callable,receipt_verifier:Callable,
              commit_payout_finance_bundle:Callable):
  if not all(callable(x) for x in (payout_get,settlement_get,receipt_verifier,commit_payout_finance_bundle)):
   raise ValueError("payout lookup, idempotency, receipt verifier and atomic commit adapters required")
  self.payout_get=payout_get;self.settlement_get=settlement_get;self.receipt_verifier=receipt_verifier
  self.commit_bundle=commit_payout_finance_bundle
 def settle(self,*,tenant_id,payout_id,provider_receipt):
  if not isinstance(tenant_id,str) or not _ID.fullmatch(tenant_id) or not isinstance(payout_id,str) or not _ID.fullmatch(payout_id):
   raise PayoutSettlementError("invalid tenant or payout identifier")
  payout=self.payout_get(tenant_id,payout_id)
  if not isinstance(payout,Mapping) or payout.get("tenant_id")!=tenant_id or payout.get("payout_id")!=payout_id:
   raise PayoutSettlementError("payout not found in tenant scope")
  if payout.get("status") not in {"requested","submitted"}:raise PayoutSettlementError("payout is not eligible for settlement")
  try:verified=self.receipt_verifier(provider_receipt,payout)
  except Exception as exc:raise PayoutSettlementError("provider payout receipt verification failed") from exc
  if not isinstance(verified,Mapping) or verified.get("verified") is not True:
   raise PayoutSettlementError("provider payout receipt is not verified")
  for field in ("provider_transfer_ref","provider_event_id","destination_ref"):
   if not isinstance(verified.get(field),str) or not _ID.fullmatch(verified[field]):raise PayoutSettlementError("verified payout receipt missing "+field)
  if verified["destination_ref"]!=payout.get("destination_ref") or verified.get("amount_minor")!=payout.get("amount_minor") or verified.get("currency")!=payout.get("currency"):
   raise PayoutSettlementError("provider receipt does not match payout amount, currency or destination")
  amount=payout.get("amount_minor");currency=payout.get("currency")
  if type(amount) is not int or amount<=0 or not isinstance(currency,str) or not re.fullmatch(r"[A-Z]{3}",currency):
   raise PayoutSettlementError("payout money fields invalid")
  receipt_json=json.dumps(dict(verified),sort_keys=True,separators=(",",":"),ensure_ascii=False)
  receipt_digest=hashlib.sha256(receipt_json.encode()).hexdigest()
  old=self.settlement_get(tenant_id,payout_id)
  if old is not None:
   if old.get("receipt_sha256")!=receipt_digest:raise PayoutSettlementError("payout settlement replay conflicts with prior receipt")
   return old,False
  lines=(JournalLine("publisher_payable","debit",amount,currency,"publisher payout settled"),
         JournalLine("bank_cash","credit",amount,currency,"cash disbursed to publisher"))
  if not validate_journal(lines):raise PayoutSettlementError("payout settlement journal is unbalanced")
  journal_id="payout-"+payout_id
  body={"tenant_id":tenant_id,"journal_id":journal_id,"source_type":"publisher_payout",
        "source_id":payout_id,"lines":[asdict(x) for x in lines]}
  digest=hashlib.sha256(json.dumps(body,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
  journal=Journal(tenant_id,journal_id,"publisher_payout",payout_id,lines,digest)
  record={"tenant_id":tenant_id,"payout_id":payout_id,"status":"settled",
          "provider_transfer_ref":verified["provider_transfer_ref"],"provider_event_id":verified["provider_event_id"],
          "receipt_sha256":receipt_digest,"journal_id":journal_id}
  audit={"event":"finance.publisher_payout.settled","tenant_id":tenant_id,"payout_id":payout_id,
         "provider_transfer_ref":verified["provider_transfer_ref"],"journal_id":journal_id}
  if self.commit_bundle(payout,record,journal,dict(provider_receipt),audit) is not True:
   raise PayoutSettlementError("atomic payout, finance journal and audit commit failed")
  return record,True
