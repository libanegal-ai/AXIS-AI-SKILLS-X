import json
import hashlib
import sys
import unittest
from contextlib import contextmanager
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from postgres_store import InfrastructurePersistenceError,PostgresInfrastructureGraphStore,PostgresConnectorEventStore

TENANT="123e4567-e89b-42d3-a456-426614174000"
DIGEST="a"*64
def event_digest(payload):
    canonical=json.dumps(payload,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

class Cursor:
    def __init__(self, result=None): self.result=result; self.calls=[]
    def execute(self,sql,args): self.calls.append((sql,args))
    def fetchone(self): return self.result

class Connection:
    def __init__(self,cursor): self._cursor=cursor
    def cursor(self): return self._cursor

class StoreTests(unittest.TestCase):
    def factory(self,cursor,seen):
        @contextmanager
        def tx(*,tenant_id):
            seen.append(tenant_id)
            yield Connection(cursor)
        return tx

    def test_graph_store_persists_tenant_bound_snapshot(self):
        c=Cursor(("id",)); seen=[]
        store=PostgresInfrastructureGraphStore(transaction_factory=self.factory(c,seen))
        graph={"tenant_ref":TENANT,"nodes":["asset"],"graph_sha256":DIGEST}
        self.assertTrue(store.save_snapshot(tenant_id=TENANT,graph=graph))
        self.assertEqual(seen,[TENANT])
        self.assertIn("ON CONFLICT",c.calls[0][0])

    def test_graph_store_rejects_cross_tenant_graph(self):
        store=PostgresInfrastructureGraphStore(transaction_factory=lambda **kw:None)
        with self.assertRaisesRegex(InfrastructurePersistenceError,"tenant binding"):
            store.save_snapshot(tenant_id=TENANT,graph={"tenant_ref":"other","nodes":["a"],"graph_sha256":DIGEST})

    def test_graph_store_loads_latest_json(self):
        c=Cursor(({"tenant_ref":TENANT,"nodes":["asset"]},)); seen=[]
        store=PostgresInfrastructureGraphStore(transaction_factory=self.factory(c,seen))
        self.assertEqual(store.load_snapshot(tenant_id=TENANT)["tenant_ref"],TENANT)

    def test_graph_store_requires_uuid_tenant(self):
        store=PostgresInfrastructureGraphStore(transaction_factory=lambda **kw:None)
        with self.assertRaises(InfrastructurePersistenceError): store.load_snapshot(tenant_id="tenant-a")

    def test_event_store_uses_trusted_tenant_resolver_and_atomic_insert(self):
        c=Cursor(("row-id",)); seen=[]
        store=PostgresConnectorEventStore(transaction_factory=self.factory(c,seen),tenant_ref_resolver=lambda ref:TENANT)
        event={"event_id":"evt-1","event_type":"telemetry.snapshot","asset_ref":"asset-1","observed_at":"2026-12-24T10:00:00Z","payload":{"temperature":22.5},"payload_sha256":event_digest({"temperature":22.5})}
        self.assertTrue(store.persist_once("tenant-ref","source-1","idem-key-001",event))
        self.assertEqual(seen,[TENANT])
        self.assertIn("ON CONFLICT",c.calls[0][0])

    def test_event_store_rejects_invalid_tenant_mapping(self):
        store=PostgresConnectorEventStore(transaction_factory=lambda **kw:None,tenant_ref_resolver=lambda ref:"bad")
        with self.assertRaises(InfrastructurePersistenceError):
            store.persist_once("tenant-ref","source-1","idem-key-001",{})

    def test_event_store_rejects_payload_digest_mismatch(self):
        store=PostgresConnectorEventStore(transaction_factory=lambda **kw:None,tenant_ref_resolver=lambda ref:TENANT)
        event={"event_id":"evt-1","event_type":"telemetry.snapshot","asset_ref":"asset-1","observed_at":"2026-12-24T10:00:00Z","payload":{"temperature":22.5},"payload_sha256":DIGEST}
        with self.assertRaisesRegex(InfrastructurePersistenceError,"digest mismatch"):
            store.persist_once("tenant-ref","source-1","idem-key-001",event)

    def test_event_store_duplicate_returns_false(self):
        c=Cursor(None); seen=[]
        store=PostgresConnectorEventStore(transaction_factory=self.factory(c,seen),tenant_ref_resolver=lambda ref:TENANT)
        event={"event_id":"evt-1","event_type":"telemetry.snapshot","asset_ref":"asset-1","observed_at":"2026-12-24T10:00:00Z","payload":{"temperature":22.5},"payload_sha256":event_digest({"temperature":22.5})}
        self.assertFalse(store.persist_once("tenant-ref","source-1","idem-key-001",event))

if __name__=="__main__": unittest.main()
