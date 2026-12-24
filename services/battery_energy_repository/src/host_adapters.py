"""Concrete PostgreSQL pool, audit and evidence adapters for the Battery MVP."""
from __future__ import annotations
from contextlib import contextmanager
import json
import uuid
from typing import Callable, Mapping, Any

class PooledPostgresTransactionFactory:
    """Adapt a DB-API/psycopg-style pool to the signed transaction wrapper."""
    def __init__(self, pool):
        if not callable(getattr(pool,"connection",None)):
            raise TypeError("PostgreSQL connection pool with connection() required")
        self.pool=pool

    def __call__(self, *, tenant_id: str):
        @contextmanager
        def transaction():
            with self.pool.connection() as connection:
                transaction_method=getattr(connection,"transaction",None)
                if not callable(transaction_method):
                    raise TypeError("pooled connection must provide transaction()")
                with transaction_method():
                    yield connection
        return transaction()

class PostgresBatteryAuditWriter:
    """Append a durable audit event on the caller's current tenant transaction."""
    def __call__(self, connection, tenant_id: str, actor_id: str, event: Mapping[str,Any]):
        if not isinstance(event,Mapping):
            raise TypeError("audit event mapping required")
        event_type=event.get("event_type")
        if not isinstance(event_type,str) or not event_type:
            raise ValueError("audit event_type required")
        request_id=event.get("request_id") or event.get("run_id") or "repository-operation"
        payload=json.dumps(dict(event),sort_keys=True,separators=(",",":"),allow_nan=False)
        cursor=connection.cursor()
        try:
            cursor.execute(
                """INSERT INTO axis_battery_audit_events
                   (tenant_id,event_id,actor_id,request_id,event_type,event_payload)
                   VALUES(%s,%s,%s,%s,%s,%s::jsonb)""",
                (tenant_id,str(uuid.uuid4()),actor_id,str(request_id),event_type,payload),
            )
        finally:
            cursor.close()

class PostgresExecutionAuditAppender:
    """Write orchestrator events using a separate signed tenant transaction."""
    def __init__(self, *, transaction_for_tenant: Callable, audit_writer=None):
        if not callable(transaction_for_tenant):
            raise TypeError("signed tenant transaction factory required")
        self.tx=transaction_for_tenant
        self.writer=audit_writer or PostgresBatteryAuditWriter()

    def __call__(self, event: Mapping[str,Any]):
        if not isinstance(event,Mapping):
            raise TypeError("execution audit event mapping required")
        tenant=event.get("tenant_id")
        actor=event.get("actor_id")
        if not isinstance(tenant,str) or not isinstance(actor,str):
            raise ValueError("trusted tenant and actor are required for audit")
        with self.tx(tenant_id=tenant,actor_id=actor) as connection:
            self.writer(connection,tenant,actor,event)

class PostgresEvidenceAuthorizer:
    """Authorise evidence references only within the authenticated tenant."""
    def __init__(self, *, transaction_for_tenant: Callable):
        if not callable(transaction_for_tenant):
            raise TypeError("signed tenant transaction factory required")
        self.tx=transaction_for_tenant

    def __call__(self, tenant_id: str, actor_id: str, evidence_ref: str) -> bool:
        with self.tx(tenant_id=tenant_id,actor_id=actor_id) as connection:
            cursor=connection.cursor()
            try:
                cursor.execute(
                    """SELECT 1 FROM axis_battery_evidence
                       WHERE tenant_id=%s AND evidence_ref=%s
                         AND status IN ('supplied','under_review','accepted')""",
                    (tenant_id,evidence_ref),
                )
                return cursor.fetchone() is not None
            finally:
                cursor.close()
