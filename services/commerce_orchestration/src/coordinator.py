"""Atomic marketplace payment-to-finance orchestration boundary."""
from __future__ import annotations
import hashlib,json
from dataclasses import asdict
from typing import Callable,Mapping
from payments import PaymentSettlementService,PaymentPolicyError,VerifiedProviderEvent,LedgerEntry
from finance import FinancialAccountingService,FinancePolicyError,Journal,JournalLine,validate_journal
class CommerceOrchestrationError(RuntimeError): pass
class PaymentFinanceCoordinator:
 def __init__(self,*,webhook_secrets:Mapping[str,bytes],event_get:Callable,commit_payment_finance_bundle:Callable,
              subscription_get:Callable,commit_subscription_bundle:Callable,publisher_balance:Callable,
              publisher_eligible:Callable,commit_payout_bundle:Callable,journal_get:Callable,
              commit_journal_bundle:Callable,reconciliation_get:Callable,commit_reconciliation_bundle:Callable):
  if not callable(commit_payment_finance_bundle):raise ValueError("atomic payment-finance transaction adapter required")
  self._atomic_commit=commit_payment_finance_bundle
  self.finance=FinancialAccountingService(journal_get=journal_get,commit_journal_bundle=commit_journal_bundle,
   reconciliation_get=reconciliation_get,commit_reconciliation_bundle=commit_reconciliation_bundle)
  self.payments=PaymentSettlementService(webhook_secrets=webhook_secrets,event_get=event_get,
   commit_event_bundle=self._commit_event,subscription_get=subscription_get,
   commit_subscription_bundle=commit_subscription_bundle,publisher_balance=publisher_balance,
   publisher_eligible=publisher_eligible,commit_payout_bundle=commit_payout_bundle)
 def _commit_event(self,event,entries,audit):
  journal=None
  if entries:
   tenant=entries[0].tenant_id
   if any(x.tenant_id!=tenant for x in entries):raise CommerceOrchestrationError("cross-tenant payment journal rejected")
   lines=tuple(JournalLine(x.account,x.direction,x.amount_minor,x.currency,x.entry_type) for x in entries)
   if not validate_journal(lines):raise CommerceOrchestrationError("payment journal must balance")
   jid="provider-"+event.provider+"-"+event.provider_event_id
   body={"tenant_id":tenant,"journal_id":jid,"source_type":"provider_event","source_id":event.provider_event_id,
         "lines":[asdict(x) for x in lines]}
   digest=hashlib.sha256(json.dumps(body,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
   journal=Journal(tenant,jid,"provider_event",event.provider_event_id,lines,digest)
  combined={"event":"commerce.payment_finance.atomic_post","provider":event.provider,
   "provider_event_id":event.provider_event_id,"provider_event_sha256":event.payload_sha256,
   "journal_id":journal.journal_id if journal else None,"source_audit":dict(audit)}
  try:ok=self._atomic_commit(event,tuple(entries),journal,combined)
  except Exception as exc:raise CommerceOrchestrationError("atomic payment, journal and audit transaction failed") from exc
  if ok is not True:raise CommerceOrchestrationError("atomic payment, journal and audit transaction was not committed")
  return True
 def ingest_provider_webhook(self,**kwargs):
  try:return self.payments.ingest_webhook(**kwargs)
  except (PaymentPolicyError,CommerceOrchestrationError):raise
  except Exception as exc:raise CommerceOrchestrationError("provider event rejected") from exc
 def reconcile_provider_statement(self,**kwargs):
  try:return self.finance.reconcile(**kwargs)
  except FinancePolicyError:raise
  except Exception as exc:raise CommerceOrchestrationError("provider reconciliation failed") from exc
