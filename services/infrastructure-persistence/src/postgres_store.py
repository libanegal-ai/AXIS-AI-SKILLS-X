"""Injected PostgreSQL persistence adapters for AXIS infrastructure data.

No driver, credentials, connection pool or tenant context is created here.
The host supplies transaction factories that install trusted signed tenant
context before yielding a DB-API connection.
"""
from __future__ import annotations
import json
import hashlib
import re
from contextlib import AbstractContextManager
from typing import Callable


class InfrastructurePersistenceError(ValueError):
    pass


_UUID = re.compile(r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[1-8][0-9a-fA-F]{3}-[89abAB][0-9a-fA-F]{3}-[0-9a-fA-F]{12}$")
_SHA = re.compile(r"^[a-f0-9]{64}$")


class PostgresInfrastructureGraphStore:
    def __init__(self, *, transaction_factory: Callable):
        if not callable(transaction_factory):
            raise InfrastructurePersistenceError("trusted transaction_factory is required")
        self._transaction_factory = transaction_factory

    @staticmethod
    def _tenant(tenant_id: str) -> str:
        if not isinstance(tenant_id, str) or not _UUID.fullmatch(tenant_id):
            raise InfrastructurePersistenceError("tenant_id must be an authenticated UUID")
        return tenant_id.lower()

    def save_snapshot(self, *, tenant_id: str, graph: dict) -> bool:
        tenant = self._tenant(tenant_id)
        if not isinstance(graph, dict) or graph.get("tenant_ref") != tenant:
            raise InfrastructurePersistenceError("graph tenant binding mismatch")
        digest = graph.get("graph_sha256")
        if not isinstance(digest, str) or not _SHA.fullmatch(digest):
            raise InfrastructurePersistenceError("validated graph digest is required")
        nodes = graph.get("nodes")
        if not isinstance(nodes, list) or not nodes:
            raise InfrastructurePersistenceError("non-empty graph nodes are required")
        payload = json.dumps(graph, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
        with self._transaction_factory(tenant_id=tenant) as connection:
            cursor = connection.cursor()
            cursor.execute(
                """INSERT INTO axis_infrastructure_graph_snapshots
                   (tenant_id,graph_sha256,graph_json,source_record_count)
                   VALUES (%s,%s,%s::jsonb,%s)
                   ON CONFLICT (tenant_id,graph_sha256) DO NOTHING
                   RETURNING snapshot_id""",
                (tenant,digest,payload,len(nodes)),
            )
            return cursor.fetchone() is not None

    def load_snapshot(self, *, tenant_id: str) -> dict | None:
        tenant = self._tenant(tenant_id)
        with self._transaction_factory(tenant_id=tenant) as connection:
            cursor = connection.cursor()
            cursor.execute(
                """SELECT graph_json FROM axis_infrastructure_graph_snapshots
                   WHERE tenant_id=%s ORDER BY created_at DESC,snapshot_id DESC LIMIT 1""",
                (tenant,),
            )
            row = cursor.fetchone()
            if row is None:
                return None
            value = row[0]
            return json.loads(value) if isinstance(value, str) else value


class PostgresConnectorEventStore:
    def __init__(self, *, transaction_factory: Callable, tenant_ref_resolver: Callable[[str], str]):
        if not callable(transaction_factory) or not callable(tenant_ref_resolver):
            raise InfrastructurePersistenceError("trusted transaction and tenant resolvers are required")
        self._transaction_factory = transaction_factory
        self._tenant_ref_resolver = tenant_ref_resolver

    def persist_once(self, tenant_ref: str, source_ref: str, idempotency_key: str, event: dict) -> bool:
        tenant_id = self._tenant(self._tenant_ref_resolver(tenant_ref))
        if not all(isinstance(v,str) and v.strip() for v in (tenant_ref,source_ref,idempotency_key)):
            raise InfrastructurePersistenceError("tenant, source and idempotency references are required")
        if not isinstance(event,dict):
            raise InfrastructurePersistenceError("event must be an object")
        required={"event_id","event_type","asset_ref","observed_at","payload","payload_sha256"}
        if set(event)!=required or not _SHA.fullmatch(str(event.get("payload_sha256",""))):
            raise InfrastructurePersistenceError("event envelope is invalid")
        if not isinstance(event["payload"],dict):
            raise InfrastructurePersistenceError("event payload must be an object")
        canonical_payload=json.dumps(event["payload"],sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)
        expected_digest=hashlib.sha256(canonical_payload.encode("utf-8")).hexdigest()
        if event["payload_sha256"] != expected_digest:
            raise InfrastructurePersistenceError("event payload digest mismatch")
        payload=json.dumps(event,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)
        with self._transaction_factory(tenant_id=tenant_id) as connection:
            cursor=connection.cursor()
            cursor.execute(
                """INSERT INTO axis_infrastructure_source_events
                   (tenant_id,source_ref,event_id,idempotency_key,event_type,asset_ref,
                    observed_at,event_json,payload_sha256)
                   VALUES (%s,%s,%s,%s,%s,%s,%s,%s::jsonb,%s)
                   ON CONFLICT (tenant_id,source_ref,idempotency_key) DO NOTHING
                   RETURNING event_row_id""",
                (tenant_id,source_ref,event["event_id"],idempotency_key,event["event_type"],
                 event["asset_ref"],event["observed_at"],payload,event["payload_sha256"]),
            )
            return cursor.fetchone() is not None

    @staticmethod
    def _tenant(tenant_id: str) -> str:
        if not isinstance(tenant_id,str) or not _UUID.fullmatch(tenant_id):
            raise InfrastructurePersistenceError("tenant resolver must return an authenticated UUID")
        return tenant_id.lower()
