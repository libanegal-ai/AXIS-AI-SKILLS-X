-- AXIS payment subledger, provider-event and payout request evidence.
-- PostgreSQL 15+. Apply only after reviewing role grants and signed tenant context.
BEGIN;
CREATE TABLE IF NOT EXISTS axis_payment_provider_events (
 tenant_id UUID NOT NULL,
 provider TEXT NOT NULL CHECK(provider ~ '^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$'),
 provider_event_id TEXT NOT NULL CHECK(provider_event_id ~ '^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$'),
 event_type TEXT NOT NULL,
 payload_sha256 CHAR(64) NOT NULL CHECK(payload_sha256 ~ '^[0-9a-f]{64}$'),
 event_payload JSONB NOT NULL,
 received_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 PRIMARY KEY(provider,provider_event_id),
 UNIQUE(tenant_id,provider,provider_event_id)
);
CREATE TABLE IF NOT EXISTS axis_payment_ledger_entries (
 id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 tenant_id UUID NOT NULL,
 provider TEXT NOT NULL,
 provider_event_id TEXT NOT NULL,
 transaction_id TEXT NOT NULL,
 account_code TEXT NOT NULL,
 direction TEXT NOT NULL CHECK(direction IN ('debit','credit')),
 amount_minor BIGINT NOT NULL CHECK(amount_minor>0),
 currency CHAR(3) NOT NULL CHECK(currency ~ '^[A-Z]{3}$'),
 entry_type TEXT NOT NULL,
 created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 FOREIGN KEY(provider,provider_event_id) REFERENCES axis_payment_provider_events(provider,provider_event_id) ON DELETE RESTRICT
);
CREATE INDEX IF NOT EXISTS axis_payment_ledger_tx_idx ON axis_payment_ledger_entries(tenant_id,transaction_id,currency);
CREATE TABLE IF NOT EXISTS axis_payment_subscription_events (
 tenant_id UUID NOT NULL,
 subscription_id TEXT NOT NULL,
 provider_event_id TEXT NOT NULL,
 status TEXT NOT NULL CHECK(status IN ('trialing','active','past_due','paused','cancelled','expired')),
 period_start BIGINT NOT NULL,
 period_end BIGINT,
 received_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 PRIMARY KEY(tenant_id,subscription_id,provider_event_id),
 CHECK(period_end IS NULL OR period_end>period_start)
);
CREATE TABLE IF NOT EXISTS axis_publisher_payout_requests (
 tenant_id UUID NOT NULL,
 payout_id TEXT NOT NULL,
 publisher_id TEXT NOT NULL,
 amount_minor BIGINT NOT NULL CHECK(amount_minor>0),
 currency CHAR(3) NOT NULL CHECK(currency ~ '^[A-Z]{3}$'),
 destination_ref TEXT NOT NULL,
 status TEXT NOT NULL CHECK(status IN ('requested','approved','submitted','settled','failed','cancelled')),
 created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 PRIMARY KEY(tenant_id,payout_id)
);
CREATE TABLE IF NOT EXISTS axis_publisher_payout_events (
 tenant_id UUID NOT NULL,
 payout_id TEXT NOT NULL,
 event_id TEXT NOT NULL,
 event_type TEXT NOT NULL CHECK(event_type IN ('approved','submitted','settled','failed','cancelled')),
 provider_ref TEXT,
 evidence_sha256 CHAR(64),
 created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 PRIMARY KEY(tenant_id,payout_id,event_id),
 FOREIGN KEY(tenant_id,payout_id) REFERENCES axis_publisher_payout_requests(tenant_id,payout_id) ON DELETE RESTRICT,
 CHECK(evidence_sha256 IS NULL OR evidence_sha256 ~ '^[0-9a-f]{64}$')
);
CREATE OR REPLACE FUNCTION axis_payment_reject_mutation() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN RAISE EXCEPTION 'AXIS payment evidence is append-only'; END $$;
DO $$
DECLARE t TEXT;
BEGIN
 FOREACH t IN ARRAY ARRAY['axis_payment_provider_events','axis_payment_ledger_entries','axis_payment_subscription_events','axis_publisher_payout_requests','axis_publisher_payout_events'] LOOP
  EXECUTE format('DROP TRIGGER IF EXISTS %I ON %I',t||'_immutable',t);
  EXECUTE format('CREATE TRIGGER %I BEFORE UPDATE OR DELETE ON %I FOR EACH ROW EXECUTE FUNCTION axis_payment_reject_mutation()',t||'_immutable',t);
  EXECUTE format('ALTER TABLE %I ENABLE ROW LEVEL SECURITY',t);
  EXECUTE format('ALTER TABLE %I FORCE ROW LEVEL SECURITY',t);
  EXECUTE format('DROP POLICY IF EXISTS %I ON %I',t||'_tenant_scope',t);
  EXECUTE format('CREATE POLICY %I ON %I USING (tenant_id=axis_current_tenant_id()) WITH CHECK (tenant_id=axis_current_tenant_id())',t||'_tenant_scope',t);
 END LOOP;
END $$;
REVOKE ALL ON axis_payment_provider_events,axis_payment_ledger_entries,axis_payment_subscription_events,axis_publisher_payout_requests,axis_publisher_payout_events FROM PUBLIC;
COMMIT;
