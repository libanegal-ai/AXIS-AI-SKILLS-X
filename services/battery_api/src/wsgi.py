"""WSGI adapter; host must inject an OIDC verifier and active tenant-membership resolver."""
from __future__ import annotations
import json,uuid
from http import HTTPStatus
from urllib.parse import parse_qs
MAX_BODY=262144
class BatteryWSGI:
 def __init__(self,*,api,max_body=MAX_BODY):
  if type(max_body)!=int or not 1<=max_body<=1048576: raise ValueError("invalid max_body")
  self.api=api; self.max_body=max_body
 def __call__(self,environ,start_response):
  rid=environ.get("HTTP_X_REQUEST_ID") or str(uuid.uuid4())
  auth=environ.get("HTTP_AUTHORIZATION",""); tenant=environ.get("HTTP_X_TENANT_ID","")
  if not auth.startswith("Bearer ") or not auth[7:].strip(): return self.send(start_response,401,{"error":"bearer_required"},rid)
  if not tenant or len(tenant)>128: return self.send(start_response,400,{"error":"tenant_context_required"},rid)
  method=environ.get("REQUEST_METHOD","GET").upper()
  if method not in {"GET","POST","PUT"}: return self.send(start_response,405,{"error":"method_not_allowed"},rid,{"Allow":"GET, POST, PUT"})
  rawlen=environ.get("CONTENT_LENGTH") or "0"
  if not str(rawlen).isdigit(): return self.send(start_response,400,{"error":"invalid_content_length"},rid)
  length=int(rawlen)
  if length>self.max_body: return self.send(start_response,413,{"error":"payload_too_large"},rid)
  body={}
  if length:
   if environ.get("CONTENT_TYPE","").split(";")[0].strip().lower()!="application/json": return self.send(start_response,415,{"error":"json_required"},rid)
   try: body=json.loads(environ["wsgi.input"].read(length).decode("utf-8"))
   except Exception: return self.send(start_response,400,{"error":"invalid_json"},rid)
   if not isinstance(body,dict): return self.send(start_response,400,{"error":"json_object_required"},rid)
  query={k:v[-1] for k,v in parse_qs(environ.get("QUERY_STRING",""),keep_blank_values=True).items()}
  result=self.api.dispatch(bearer_token=auth[7:].strip(),requested_tenant=tenant,method=method,path=environ.get("PATH_INFO",""),body=body,query=query,request_id=rid)
  return self.send(start_response,result.status,result.body,rid)
 @staticmethod
 def send(start_response,status,body,rid,extra=None):
  data=json.dumps(body,separators=(",",":"),allow_nan=False).encode()
  headers=[("Content-Type","application/json; charset=utf-8"),("Content-Length",str(len(data))),("Cache-Control","no-store"),("X-Content-Type-Options","nosniff"),("X-Request-ID",rid)]
  headers.extend((extra or {}).items()); start_response(f"{status} {HTTPStatus(status).phrase}",headers); return [data]
