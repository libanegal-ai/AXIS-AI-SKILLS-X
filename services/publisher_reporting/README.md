# AXIS Publisher Earnings & Payout Reporting Foundation v1.0

Publisher-scoped, read-only earnings summary and payout history reference service.

## Included
- Publisher/tenant authorization callback before reads.
- Gross, refunds, chargebacks, tax, fees and net earnings summary.
- Available, unsettled, held/reserved, paid and pending payout totals.
- Strict scope checks against rows returned by host adapters.
- Fail-closed handling for unknown statuses, invalid currency and failed audit.
- Audited report and payout-history access.

## Host responsibilities
Implement durable read adapters from the authoritative finance journal and payout store; enforce RLS, actor-to-publisher membership, role/tenant checks, period filters, pagination, provider settlement confirmation, FX and export policies.

## Exclusions
No frontend, deployed API, database adapter, statement export, payout approval/release, provider or bank integration, or actual money movement. The read model is provisional pending chart-of-accounts and finance policy approval.
