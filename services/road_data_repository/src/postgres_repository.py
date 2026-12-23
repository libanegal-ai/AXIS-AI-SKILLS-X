"""Tenant-scoped PostgreSQL persistence for road data batches and evidence metadata."""
from __future__ import annotations
import hashlib, json, re, uuid
from typing import Any, Callable, Mapping
from authorization import AuthorizationRequest, authorize

_ID=re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")
_SHA=re.compile(r"^[a-f0-9]{64}$")
_OBJECT_KEY=re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/-]{0,511}$")
class RoadRepositoryError(RuntimeError): pass

def _tenant(value):
    try: return str(uuid.UUID(value))
    except (ValueError,TypeError,AttributeError): raise RoadRepositoryError("tenant_id must be UUID") from None

def _id(value,field):
    if not isinstance(value,str) or not _ID.fullmatch(value): raise RoadRepositoryError("invalid "+field)
    return value

def _json(value,field):
    try: return json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)
    except (TypeError,ValueError): raise RoadRepositoryError(field+" must be finite JSON data") from None

def _digest(value):
    return hashlib.sha256(_json(value,"payload").encode("utf-8")).hexdigest()

class PostgresRoadDataRepository:
    def __init__(self,*,transaction_for_tenant:Callable,audit_append:Callable):
        if not callable(transaction_for_tenant) or not callable(audit_append): raise TypeError("trusted tenant transaction and same-transaction audit adapters required")
        self.tx=transaction_for_tenant; self.audit=audit_append

    def _authorise(self,principal,now,action="road.data.persist"):
        tenant=_tenant(principal.tenant_id)
        authorize(principal,AuthorizationRequest(action=action,resource_tenant_id=tenant,required_permission=action,data_classification="internal",environment=principal.context.environment),now=now)
        try: actor=str(uuid.UUID(principal.account_id))
        except (AttributeError,TypeError,ValueError): raise RoadRepositoryError("authenticated principal requires UUID account_id") from None
        return tenant,actor

    def batch_put(self,*,principal,now,processed_batch:Mapping[str,Any]):
        tenant,actor=self._authorise(principal,now)
        if not isinstance(processed_batch,Mapping): raise RoadRepositoryError("processed_batch must be an object")
        request=_id(processed_batch.get("request_id"),"request_id"); asset=_id(processed_batch.get("asset_ref"),"asset_ref")
        digest=processed_batch.get("payload_sha256")
        if not isinstance(digest,str) or not _SHA.fullmatch(digest): raise RoadRepositoryError("payload_sha256 must be lowercase SHA-256")
        if processed_batch.get("tenant_id")!=tenant: raise RoadRepositoryError("batch tenant does not match authenticated principal")
        observations=processed_batch.get("observations")
        if not isinstance(observations,list) or len(observations)>5000: raise RoadRepositoryError("observations must be a list of at most 5000 items")
        purpose=processed_batch.get("purpose")
        if purpose not in {"vehicle_intelligence","maintenance_evidence","fleet_reporting"}: raise RoadRepositoryError("invalid purpose")
        if not isinstance(processed_batch.get("source"),Mapping) or not isinstance(processed_batch.get("permission"),Mapping) or not isinstance(processed_batch.get("quality"),Mapping): raise RoadRepositoryError("source, permission and quality must be objects")
        source=_json(processed_batch["source"],"source"); permission=_json(processed_batch["permission"],"permission")
        quality=_json(processed_batch["quality"],"quality"); engine=_id(processed_batch.get("engine_version"),"engine_version")
        with self.tx(tenant) as conn:
            cur=conn.cursor()
            try:
                cur.execute("""INSERT INTO axis_road_data_batches
                  (tenant_id,request_id,asset_ref,purpose,source_metadata,permission_metadata,payload_sha256,quality_summary,engine_version,created_by)
                  VALUES(%s,%s,%s,%s,%s::jsonb,%s::jsonb,%s,%s::jsonb,%s,%s)
                  ON CONFLICT(tenant_id,request_id) DO NOTHING RETURNING request_id""",
                  (tenant,request,asset,purpose,source,permission,digest,quality,engine,actor))
                inserted=cur.fetchone()
                if inserted:
                    for index,observation in enumerate(observations):
                        body=_json(observation,"observation")
                        cur.execute("INSERT INTO axis_road_data_observations(tenant_id,request_id,observation_index,observation) VALUES(%s,%s,%s,%s::jsonb)",(tenant,request,index,body))
                    self.audit(conn,tenant,actor,{"event_type":"road.data.batch.persisted","request_id":request,"asset_ref":asset,"payload_sha256":digest,"observation_count":len(observations)})
                    return {"request_id":request,"persisted":True,"idempotent_replay":False}
                cur.execute("SELECT asset_ref,purpose,payload_sha256 FROM axis_road_data_batches WHERE tenant_id=%s AND request_id=%s",(tenant,request))
                existing=cur.fetchone()
                if existing!=(asset,purpose,digest): raise RoadRepositoryError("request_id reused with different immutable batch content")
                return {"request_id":request,"persisted":True,"idempotent_replay":True}
            finally: cur.close()

    def batch_get(self,*,principal,now,request_id):
        tenant,_=self._authorise(principal,now,"road.data.read"); request=_id(request_id,"request_id")
        with self.tx(tenant) as conn:
            cur=conn.cursor()
            try:
                cur.execute("SELECT request_id,asset_ref,purpose,source_metadata,permission_metadata,payload_sha256,quality_summary,engine_version,created_at FROM axis_road_data_batches WHERE tenant_id=%s AND request_id=%s",(tenant,request))
                batch=cur.fetchone()
                if batch is None: return None
                cur.execute("SELECT observation_index,observation FROM axis_road_data_observations WHERE tenant_id=%s AND request_id=%s ORDER BY observation_index",(tenant,request))
                return {"batch":batch,"observations":cur.fetchall()}
            finally: cur.close()

    def batch_list(self,*,principal,now,asset_ref,limit=50):
        tenant,_=self._authorise(principal,now,"road.data.read"); asset=_id(asset_ref,"asset_ref")
        if isinstance(limit,bool) or not isinstance(limit,int) or not 1<=limit<=200: raise RoadRepositoryError("limit must be 1..200")
        with self.tx(tenant) as conn:
            cur=conn.cursor()
            try:
                cur.execute("SELECT request_id,purpose,payload_sha256,quality_summary,created_at FROM axis_road_data_batches WHERE tenant_id=%s AND asset_ref=%s ORDER BY created_at DESC LIMIT %s",(tenant,asset,limit))
                return cur.fetchall()
            finally: cur.close()

    def evidence_register(self,*,principal,now,evidence_ref,request_id,asset_ref,evidence_type,object_key,sha256,provenance,permission_ref):
        tenant,actor=self._authorise(principal,now)
        ev=_id(evidence_ref,"evidence_ref"); request=_id(request_id,"request_id"); asset=_id(asset_ref,"asset_ref")
        typ=_id(evidence_type,"evidence_type")
        if not isinstance(object_key,str) or not _OBJECT_KEY.fullmatch(object_key): raise RoadRepositoryError("invalid object_key")
        key=object_key; permission=_id(permission_ref,"permission_ref")
        if not isinstance(sha256,str) or not _SHA.fullmatch(sha256): raise RoadRepositoryError("sha256 must be lowercase SHA-256")
        body=_json(provenance,"provenance")
        with self.tx(tenant) as conn:
            cur=conn.cursor()
            try:
                cur.execute("""INSERT INTO axis_road_evidence_ledger(tenant_id,evidence_ref,request_id,asset_ref,evidence_type,object_key,sha256,provenance,permission_ref,created_by)
                  VALUES(%s,%s,%s,%s,%s,%s,%s,%s::jsonb,%s,%s) ON CONFLICT(tenant_id,evidence_ref) DO NOTHING RETURNING evidence_ref""",
                  (tenant,ev,request,asset,typ,key,sha256,body,permission,actor))
                row=cur.fetchone()
                if row:
                    self.audit(conn,tenant,actor,{"event_type":"road.evidence.registered","evidence_ref":ev,"request_id":request,"asset_ref":asset,"sha256":sha256})
                    return row[0]
                cur.execute("SELECT request_id,asset_ref,evidence_type,object_key,sha256 FROM axis_road_evidence_ledger WHERE tenant_id=%s AND evidence_ref=%s",(tenant,ev))
                if cur.fetchone()!=(request,asset,typ,key,sha256): raise RoadRepositoryError("evidence_ref idempotency conflict")
                return ev
            finally: cur.close()

    def evidence_list(self,*,principal,now,request_id):
        tenant,_=self._authorise(principal,now,"road.data.read"); request=_id(request_id,"request_id")
        with self.tx(tenant) as conn:
            cur=conn.cursor()
            try:
                cur.execute("SELECT evidence_ref,asset_ref,evidence_type,object_key,sha256,provenance,permission_ref,created_at FROM axis_road_evidence_ledger WHERE tenant_id=%s AND request_id=%s ORDER BY created_at,evidence_ref",(tenant,request))
                return cur.fetchall()
            finally: cur.close()
