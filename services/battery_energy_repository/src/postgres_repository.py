"""Tenant-scoped PostgreSQL repository for Battery Passport, Evidence and Skill Runs.

The host supplies a transaction factory that installs trusted transaction-local
tenant context, and an audit callback that writes on the same connection.
Evidence bytes live in an external controlled object store; this repository stores
only metadata, an opaque object key and a caller-computed SHA-256 digest.
"""
from __future__ import annotations
import hashlib, json, re, uuid
from typing import Any, Callable, Mapping

_ID=re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")
_SHA=re.compile(r"^[a-f0-9]{64}$")
class BatteryRepositoryError(RuntimeError): pass

def _tenant(value):
    try: return str(uuid.UUID(value))
    except (ValueError,TypeError,AttributeError): raise BatteryRepositoryError("tenant_id must be UUID") from None

def _id(value,field):
    if not isinstance(value,str) or not _ID.fullmatch(value): raise BatteryRepositoryError("invalid "+field)
    return value

def _json(value,field):
    try: return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False)
    except (TypeError,ValueError): raise BatteryRepositoryError(field+" must be JSON serialisable") from None

class PostgresBatteryRepository:
    def __init__(self,*,transaction_for_tenant:Callable,audit_append:Callable):
        if not callable(transaction_for_tenant) or not callable(audit_append):
            raise TypeError("trusted tenant transaction and same-transaction audit adapters required")
        self.tx=transaction_for_tenant; self.audit=audit_append

    def _write(self,tenant,actor,event,sql,args):
        tenant=_tenant(tenant); actor=_id(actor,"actor_id")
        with self.tx(tenant_id=tenant,actor_id=actor) as conn:
            cur=conn.cursor()
            try:
                cur.execute(sql,args)
                self.audit(conn,tenant,actor,event)
                return cur.fetchone()
            finally: cur.close()

    def passport_put(self,tenant_id,actor_id,asset_ref,passport):
        tenant=_tenant(tenant_id); asset=_id(asset_ref,"asset_ref"); body=_json(passport,"passport")
        row=self._write(tenant,actor_id,{"event_type":"battery.passport.upserted","asset_ref":asset},
          """INSERT INTO axis_battery_assets(tenant_id,asset_ref,identity_record)
             VALUES(%s,%s,%s::jsonb)
             ON CONFLICT(tenant_id,asset_ref) DO UPDATE SET identity_record=EXCLUDED.identity_record
             RETURNING asset_ref""",(tenant,asset,body))
        return row[0] if row else asset

    def passport_get(self,tenant_id,asset_ref,actor_id=None):
        tenant=_tenant(tenant_id); asset=_id(asset_ref,"asset_ref")
        with self.tx(tenant_id=tenant,actor_id=actor_id) as conn:
            cur=conn.cursor()
            try:
                cur.execute("SELECT identity_record,created_at,updated_at FROM axis_battery_assets WHERE tenant_id=%s AND asset_ref=%s",(tenant,asset))
                row=cur.fetchone()
                return row
            finally: cur.close()

    def evidence_register(self,tenant_id,actor_id,*,evidence_ref,asset_ref,evidence_type,source_ref,
                          object_key,sha256,provenance,permission_ref=None):
        tenant=_tenant(tenant_id); ev=_id(evidence_ref,"evidence_ref"); asset=_id(asset_ref,"asset_ref")
        typ=_id(evidence_type,"evidence_type"); src=_id(source_ref,"source_ref")
        key=_id(object_key,"object_key")
        if not isinstance(sha256,str) or not _SHA.fullmatch(sha256): raise BatteryRepositoryError("sha256 must be lowercase SHA-256 hex")
        if permission_ref is not None: permission_ref=_id(permission_ref,"permission_ref")
        body=_json(provenance,"provenance")
        row=self._write(tenant,actor_id,{"event_type":"battery.evidence.registered","asset_ref":asset,"evidence_ref":ev,"sha256":sha256},
          """INSERT INTO axis_battery_evidence
             (tenant_id,evidence_ref,asset_ref,evidence_type,source_ref,status,provenance,permission_ref,integrity_hash,object_key)
             VALUES(%s,%s,%s,%s,%s,'supplied',%s::jsonb,%s,%s,%s)
             ON CONFLICT(tenant_id,evidence_ref) DO NOTHING RETURNING evidence_ref""",
          (tenant,ev,asset,typ,src,body,permission_ref,sha256,key))
        if row: return row[0]
        # Idempotent retry is accepted only if all immutable identifying fields match.
        with self.tx(tenant_id=tenant,actor_id=actor_id) as conn:
            cur=conn.cursor()
            try:
                cur.execute("""SELECT asset_ref,evidence_type,source_ref,integrity_hash,object_key
                  FROM axis_battery_evidence WHERE tenant_id=%s AND evidence_ref=%s""",(tenant,ev))
                existing=cur.fetchone()
                if existing != (asset,typ,src,sha256,key): raise BatteryRepositoryError("evidence reference idempotency conflict")
                return ev
            finally: cur.close()

    def evidence_list(self,tenant_id,asset_ref,actor_id=None):
        tenant=_tenant(tenant_id); asset=_id(asset_ref,"asset_ref")
        with self.tx(tenant_id=tenant,actor_id=actor_id) as conn:
            cur=conn.cursor()
            try:
                cur.execute("""SELECT evidence_ref,evidence_type,source_ref,status,provenance,
                  permission_ref,integrity_hash,object_key,created_at
                  FROM axis_battery_evidence WHERE tenant_id=%s AND asset_ref=%s ORDER BY created_at,evidence_ref""",(tenant,asset))
                return cur.fetchall()
            finally: cur.close()

    def skill_run_record(self,tenant_id,actor_id,*,run_id,request_id,asset_ref,skill_id,status,
                         output_state,result_payload,evidence_refs):
        tenant=_tenant(tenant_id); run=_id(run_id,"run_id"); req=_id(request_id,"request_id")
        asset=_id(asset_ref,"asset_ref"); skill=_id(skill_id,"skill_id"); state=_id(status,"status")
        output=_id(output_state,"output_state"); payload=_json(result_payload,"result_payload")
        refs=_json(list(evidence_refs),"evidence_refs")
        row=self._write(tenant,actor_id,{"event_type":"battery.skill_run.recorded","run_id":run,"asset_ref":asset,"skill_id":skill},
          """INSERT INTO axis_battery_skill_runs
             (tenant_id,run_id,request_id,asset_ref,skill_id,status,output_state,result_payload,evidence_refs)
             VALUES(%s,%s::uuid,%s,%s,%s,%s,%s,%s::jsonb,%s::jsonb)
             ON CONFLICT(tenant_id,run_id) DO NOTHING RETURNING run_id""",
          (tenant,run,req,asset,skill,state,output,payload,refs))
        if row: return str(row[0])
        raise BatteryRepositoryError("skill run id already exists; retrieve it rather than overwrite")

    def regulatory_obligation_put(self,tenant_id,actor_id,*,obligation_id,jurisdiction,source_ref,
                                  title,applicability,effective_from,legal_status="legal_review",
                                  review_state="requires_review",details=None):
        tenant=_tenant(tenant_id); oid=_id(obligation_id,"obligation_id")
        jur=_id(jurisdiction,"jurisdiction"); src=_id(source_ref,"source_ref")
        if legal_status not in {"legal_review","reviewed","not_applicable","superseded"}: raise BatteryRepositoryError("invalid legal_status")
        if review_state not in {"requires_review","approved_by_legal_owner","rejected","superseded"}: raise BatteryRepositoryError("invalid review_state")
        body=_json(details or {},"details")
        row=self._write(tenant,actor_id,{"event_type":"battery.regulatory_obligation.recorded","obligation_id":oid,"jurisdiction":jur},
          """INSERT INTO axis_battery_regulatory_obligations
             (tenant_id,obligation_id,jurisdiction,source_ref,title,applicability,effective_from,legal_status,review_state,details)
             VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s::jsonb)
             ON CONFLICT(tenant_id,obligation_id) DO NOTHING RETURNING obligation_id""",
          (tenant,oid,jur,src,title,applicability,effective_from,legal_status,review_state,body))
        if row: return row[0]
        raise BatteryRepositoryError("obligation id already exists; use a new versioned obligation id")

    def regulatory_obligations_list(self,tenant_id,jurisdiction=None,actor_id=None):
        tenant=_tenant(tenant_id)
        with self.tx(tenant_id=tenant,actor_id=actor_id) as conn:
            cur=conn.cursor()
            try:
                if jurisdiction is None:
                    cur.execute("""SELECT obligation_id,jurisdiction,source_ref,title,applicability,effective_from,
                      legal_status,review_state,details FROM axis_battery_regulatory_obligations
                      WHERE tenant_id=%s ORDER BY jurisdiction,obligation_id""",(tenant,))
                else:
                    jur=_id(jurisdiction,"jurisdiction")
                    cur.execute("""SELECT obligation_id,jurisdiction,source_ref,title,applicability,effective_from,
                      legal_status,review_state,details FROM axis_battery_regulatory_obligations
                      WHERE tenant_id=%s AND jurisdiction=%s ORDER BY obligation_id""",(tenant,jur))
                return cur.fetchall()
            finally: cur.close()
