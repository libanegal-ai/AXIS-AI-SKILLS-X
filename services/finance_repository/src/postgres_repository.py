"""Tenant-scoped PostgreSQL repositories for AXIS accounting and finance operations.

All methods require a host-supplied transaction factory that installs the signed
AXIS tenant context. SQL is parameterised and tenant predicates are explicit.
"""
from __future__ import annotations
import re
import uuid
from dataclasses import asdict
from typing import Any, Callable, Mapping
from finance import Journal, JournalLine, ReconciliationItem, ReconciliationResult
from finance_ops import FinanceOpsState, PayoutCase

_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")

class RepositoryError(RuntimeError):
    pass

def _uuid(value: str, field: str) -> str:
    if not isinstance(value, str):
        raise RepositoryError("invalid " + field)
    try:
        return str(uuid.UUID(value))
    except (ValueError, AttributeError, TypeError):
        raise RepositoryError(field + " must be a UUID for PostgreSQL") from None

def _ident(value: str, field: str) -> str:
    if not isinstance(value, str) or not _ID.fullmatch(value):
        raise RepositoryError("invalid " + field)
    return value

class PostgresFinanceRepository:
    """DB-API repository. transaction_for_tenant returns a context manager yielding a DB-API connection.

    audit_append(conn, tenant_id, actor_id, audit_event) MUST append to the
    same connection/transaction. It must use the AXIS append-only audit sink.
    """
    def __init__(self, *, transaction_for_tenant: Callable,
                 audit_append: Callable[[Any, str, str, Mapping[str, Any]], Any],
                 actor_for_audit: Callable[[str, Mapping[str, Any] | None], str]):
        if not all(callable(x) for x in (transaction_for_tenant, audit_append, actor_for_audit)):
            raise TypeError("transaction, audit and actor adapters are required")
        self.tx = transaction_for_tenant
        self.audit_append = audit_append
        self.actor_for_audit = actor_for_audit

    def _audit(self, conn, tenant, audit):
        actor = _uuid(self.actor_for_audit(tenant, audit), "audit actor")
        self.audit_append(conn, tenant, actor, audit)

    def journal_get(self, tenant_id: str, journal_id: str):
        tenant = _uuid(tenant_id, "tenant id")
        jid = _ident(journal_id, "journal id")
        with self.tx(tenant) as conn:
            cur = conn.cursor()
            try:
                cur.execute("SELECT source_type, source_id, payload_sha256 FROM axis_finance_journals WHERE tenant_id=%s AND journal_id=%s", (tenant, jid))
                head = cur.fetchone()
                if head is None:
                    return None
                cur.execute("SELECT account_code,direction,amount_minor,currency,memo FROM axis_finance_journal_lines WHERE tenant_id=%s AND journal_id=%s ORDER BY line_no", (tenant, jid))
                lines = tuple(JournalLine(*row) for row in cur.fetchall())
                return Journal(tenant, jid, head[0], head[1], lines, head[2])
            finally:
                cur.close()

    def commit_journal_bundle(self, journal: Journal, audit: Mapping[str, Any]) -> bool:
        tenant = _uuid(journal.tenant_id, "tenant id")
        jid = _ident(journal.journal_id, "journal id")
        if not journal.lines:
            raise RepositoryError("journal lines required")
        with self.tx(tenant) as conn:
            cur = conn.cursor()
            try:
                cur.execute("""INSERT INTO axis_finance_journals
                    (tenant_id,journal_id,source_type,source_id,payload_sha256)
                    VALUES (%s,%s,%s,%s,%s) ON CONFLICT (tenant_id,journal_id) DO NOTHING
                    RETURNING journal_id""",
                    (tenant,jid,journal.source_type,journal.source_id,journal.payload_sha256))
                inserted = cur.fetchone()
                if inserted is None:
                    cur.execute("SELECT payload_sha256 FROM axis_finance_journals WHERE tenant_id=%s AND journal_id=%s", (tenant,jid))
                    existing = cur.fetchone()
                    if existing is None or existing[0] != journal.payload_sha256:
                        raise RepositoryError("journal idempotency conflict")
                    return True
                for i, line in enumerate(journal.lines, 1):
                    cur.execute("""INSERT INTO axis_finance_journal_lines
                        (tenant_id,journal_id,line_no,account_code,direction,amount_minor,currency,memo)
                        VALUES (%s,%s,%s,%s,%s,%s,%s,%s)""",
                        (tenant,jid,i,line.account_code,line.direction,line.amount_minor,line.currency,line.memo))
                self._audit(conn, tenant, audit)
                return True
            finally:
                cur.close()

    def reconciliation_get(self, tenant_id: str, reconciliation_id: str):
        tenant = _uuid(tenant_id, "tenant id")
        rid = _ident(reconciliation_id, "reconciliation id")
        with self.tx(tenant) as conn:
            cur = conn.cursor()
            try:
                cur.execute("""SELECT provider,payload_sha256,matched_count,exception_count
                    FROM axis_finance_reconciliations WHERE tenant_id=%s AND reconciliation_id=%s""", (tenant,rid))
                head = cur.fetchone()
                if head is None:
                    return None
                cur.execute("""SELECT provider_transaction_ref,transaction_id,currency,
                    provider_amount_minor,ledger_amount_minor,status,variance_minor
                    FROM axis_finance_reconciliation_items
                    WHERE tenant_id=%s AND reconciliation_id=%s ORDER BY item_no""", (tenant,rid))
                items = tuple(ReconciliationItem(*row) for row in cur.fetchall())
                return ReconciliationResult(tenant,rid,head[0],items,head[2],head[3],head[1])
            finally:
                cur.close()

    def commit_reconciliation_bundle(self, result: ReconciliationResult, audit: Mapping[str, Any]) -> bool:
        tenant = _uuid(result.tenant_id, "tenant id")
        rid = _ident(result.reconciliation_id, "reconciliation id")
        with self.tx(tenant) as conn:
            cur = conn.cursor()
            try:
                cur.execute("""INSERT INTO axis_finance_reconciliations
                    (tenant_id,reconciliation_id,provider,payload_sha256,matched_count,exception_count)
                    VALUES (%s,%s,%s,%s,%s,%s)
                    ON CONFLICT (tenant_id,reconciliation_id) DO NOTHING RETURNING reconciliation_id""",
                    (tenant,rid,result.provider,result.payload_sha256,result.matched_count,result.exception_count))
                inserted = cur.fetchone()
                if inserted is None:
                    cur.execute("SELECT payload_sha256 FROM axis_finance_reconciliations WHERE tenant_id=%s AND reconciliation_id=%s", (tenant,rid))
                    existing = cur.fetchone()
                    if existing is None or existing[0] != result.payload_sha256:
                        raise RepositoryError("reconciliation idempotency conflict")
                    return True
                for i, item in enumerate(result.items, 1):
                    cur.execute("""INSERT INTO axis_finance_reconciliation_items
                        (tenant_id,reconciliation_id,item_no,provider_transaction_ref,transaction_id,currency,
                         provider_amount_minor,ledger_amount_minor,status,variance_minor)
                        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                        (tenant,rid,i,item.provider_transaction_ref,item.transaction_id,item.currency,
                         item.provider_amount_minor,item.ledger_amount_minor,item.status,item.variance_minor))
                self._audit(conn, tenant, audit)
                return True
            finally:
                cur.close()

    def payout_get(self, tenant_id: str, payout_id: str):
        tenant = _uuid(tenant_id, "tenant id")
        pid = _ident(payout_id, "payout id")
        with self.tx(tenant) as conn:
            cur = conn.cursor()
            try:
                cur.execute("""SELECT publisher_id,amount_minor,currency,status,requested_by
                    FROM axis_finance_payout_requests WHERE tenant_id=%s AND payout_id=%s""", (tenant,pid))
                row = cur.fetchone()
                return PayoutCase(tenant,pid,*row) if row else None
            finally:
                cur.close()

    def payout_state_get(self, tenant_id: str, payout_id: str):
        tenant = _uuid(tenant_id, "tenant id")
        pid = _ident(payout_id, "payout id")
        with self.tx(tenant) as conn:
            cur = conn.cursor()
            try:
                cur.execute("""SELECT reconciliation_id,settlement_reference,settlement_evidence_sha256,
                    settlement_confirmed,approved_by,release_authorized_by,payout_paid,payout_evidence_sha256,state_version
                    FROM axis_finance_ops_payout_state WHERE tenant_id=%s AND payout_id=%s""", (tenant,pid))
                row = cur.fetchone()
                return FinanceOpsState(tenant,pid,*row) if row else None
            finally:
                cur.close()

    def commit_payout_state_bundle(self, state: FinanceOpsState, audit: Mapping[str, Any]) -> bool:
        tenant = _uuid(state.tenant_id, "tenant id")
        pid = _ident(state.payout_id, "payout id")
        with self.tx(tenant) as conn:
            cur = conn.cursor()
            try:
                cur.execute("""INSERT INTO axis_finance_ops_payout_state
                    (tenant_id,payout_id,reconciliation_id,settlement_reference,settlement_evidence_sha256,
                     settlement_confirmed,approved_by,release_authorized_by,payout_paid,payout_evidence_sha256,state_version)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                    ON CONFLICT (tenant_id,payout_id) DO UPDATE SET
                     reconciliation_id=EXCLUDED.reconciliation_id,
                     settlement_reference=EXCLUDED.settlement_reference,
                     settlement_evidence_sha256=EXCLUDED.settlement_evidence_sha256,
                     settlement_confirmed=EXCLUDED.settlement_confirmed,
                     approved_by=EXCLUDED.approved_by,
                     release_authorized_by=EXCLUDED.release_authorized_by,
                     payout_paid=EXCLUDED.payout_paid,
                     payout_evidence_sha256=EXCLUDED.payout_evidence_sha256,
                     state_version=EXCLUDED.state_version,updated_at=now()
                    WHERE axis_finance_ops_payout_state.state_version=EXCLUDED.state_version-1
                    RETURNING state_version""",
                    (tenant,pid,state.reconciliation_id,state.settlement_reference,state.settlement_evidence_sha256,
                     state.settlement_confirmed,state.approved_by,state.release_authorized_by,state.payout_paid,
                     state.payout_evidence_sha256,state.version))
                saved = cur.fetchone()
                if saved is None:
                    raise RepositoryError("payout state optimistic concurrency conflict")
                self._audit(conn, tenant, audit)
                return True
            finally:
                cur.close()
