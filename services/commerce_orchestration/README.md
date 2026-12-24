# AXIS Commerce Orchestration
Coordinates signed payment webhooks with balanced double-entry finance journals and provider-statement reconciliation.

The required host callback `commit_payment_finance_bundle(event, ledger_entries, journal, audit)` must persist provider-event idempotency, payment subledger, finance journal/lines and audit in one database transaction. False/exception is failure; all writes must roll back. The coordinator never claims success if the atomic commit fails.

The layer verifies timestamped HMAC webhooks, rejects event-ID payload collisions, maps supported payment/refund/chargeback events to balanced journals, and delegates statement reconciliation to Finance. No provider SDK, merchant account or bank connection is bundled.

Production still requires a reviewed PostgreSQL transaction adapter, provider-specific signature verification and key rotation, settlement import, payout approval/execution, independent accounting acceptance and operational monitoring.

Run:
```sh
PYTHONPATH=services/payments/src:services/finance/src:services/commerce_orchestration/src python -m unittest discover -s services/commerce_orchestration/tests -p 'test_*.py' -v
```
