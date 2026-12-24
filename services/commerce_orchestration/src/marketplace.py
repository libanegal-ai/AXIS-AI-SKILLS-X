"""Marketplace usage metering to atomic double-entry finance bridge."""
from __future__ import annotations
import hashlib,json
from dataclasses import asdict
from typing import Callable,Mapping
from finance import Journal,JournalLine,validate_journal
from marketplace_commerce import MarketplaceCommerce,UsageCharge,RevenueAllocation,Listing
class MarketplaceFinanceError(RuntimeError):pass
class MarketplaceFinanceBridge:
 def __init__(self,*,registry_lookup:Callable,publisher_authorized:Callable,
              commit_listing_bundle:Callable,listing_get:Callable,commit_listing_status:Callable,
              entitlement_check:Callable,usage_get:Callable,assess_charge:Callable,audit:Callable,
              commit_usage_finance_bundle:Callable,publisher_share_bps:int=8000):
  if not callable(commit_usage_finance_bundle):raise ValueError("atomic marketplace-finance transaction adapter required")
  self._atomic=commit_usage_finance_bundle
  self.marketplace=MarketplaceCommerce(registry_lookup=registry_lookup,publisher_authorized=publisher_authorized,
   commit_listing_bundle=commit_listing_bundle,listing_get=listing_get,commit_listing_status=commit_listing_status,
   entitlement_check=entitlement_check,usage_get=usage_get,commit_usage_bundle=self._commit_usage,
   assess_charge=assess_charge,audit=audit,publisher_share_bps=publisher_share_bps)
 def _commit_usage(self,charge:UsageCharge,allocation:RevenueAllocation,audit_record:Mapping):
  if charge.tenant_id=="" or charge.actor_id=="":raise MarketplaceFinanceError("tenant and actor required")
  gross=charge.gross_minor;tax=allocation.tax_minor;fee=allocation.processor_fee_minor
  lines=[JournalLine("customer_receivable","debit",gross,charge.currency,"marketplace usage charge")]
  if fee:
   lines.extend((JournalLine("processor_fee_expense","debit",fee,charge.currency,"estimated provider fee"),
                 JournalLine("processor_fee_payable","credit",fee,charge.currency,"provider fee payable")))
  if tax:lines.append(JournalLine("tax_payable","credit",tax,charge.currency,"tax withheld"))
  if allocation.publisher_minor:lines.append(JournalLine("publisher_payable","credit",allocation.publisher_minor,charge.currency,"publisher share"))
  if allocation.platform_minor:lines.append(JournalLine("platform_revenue","credit",allocation.platform_minor,charge.currency,"platform share"))
  lines=tuple(lines)
  if not validate_journal(lines):raise MarketplaceFinanceError("marketplace usage finance journal is unbalanced")
  journal_id="marketplace-"+charge.event_id
  body={"tenant_id":charge.tenant_id,"journal_id":journal_id,"source_type":"marketplace_usage",
        "source_id":charge.event_id,"lines":[asdict(x) for x in lines]}
  digest=hashlib.sha256(json.dumps(body,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
  journal=Journal(charge.tenant_id,journal_id,"marketplace_usage",charge.event_id,lines,digest)
  audit={"event":"marketplace.finance.usage_posted","tenant_id":charge.tenant_id,"actor_id":charge.actor_id,
         "usage_event_id":charge.event_id,"journal_id":journal_id,"payload_sha256":charge.payload_sha256,
         "source_audit":dict(audit_record)}
  try:ok=self._atomic(charge,allocation,journal,audit)
  except Exception as exc:raise MarketplaceFinanceError("atomic marketplace usage and finance commit failed") from exc
  if ok is not True:raise MarketplaceFinanceError("marketplace usage and finance transaction not committed")
  return True
 def record_usage(self,**kwargs):return self.marketplace.record_usage(**kwargs)
 def create_listing(self,**kwargs):return self.marketplace.create_listing(**kwargs)
 def set_listing_status(self,**kwargs):return self.marketplace.set_listing_status(**kwargs)
