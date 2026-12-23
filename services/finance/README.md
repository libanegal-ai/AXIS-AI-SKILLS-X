# AXIS Financial Accounting & Reconciliation Foundation v1.0

Append-only double-entry journal, marketplace revenue allocation, settlement journal and provider statement reconciliation reference.

## Included
- Integer minor-unit accounting and balanced debit/credit validation per currency.
- Marketplace capture journal: gross receivable, tax payable, processor fee payable, publisher payable and platform revenue.
- Settlement journal: net cash, processor fee liability cleared and provider receivable cleared.
- Append-only reversal journal generation.
- Idempotent journal posting with payload conflict detection.
- Provider statement reconciliation: matched, amount mismatch, reference mismatch, provider-only and ledger-only.
- Atomic host callbacks for journal/audit and reconciliation/audit.

## Integration boundary
The service accepts trusted, normalised statement rows and expected ledger rows. It does not download provider reports, decide final settlement from webhooks, calculate FX, import tax rates, post to a live accounting package, or move funds. Production adapters must provide durable atomic transactions, provider-account/tenant mapping, verified statement provenance, access control and audit integration.

## Important
The 80/20 publisher/platform share is a configurable illustrative input only, not an approved commercial contract. All calculations require finance/legal approval before use in live accounting. SQL migration is a schema proposal and has not been deployed.
