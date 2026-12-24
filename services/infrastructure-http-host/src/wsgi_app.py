"""Authenticated WSGI adapter for AXIS infrastructure intelligence.

Authentication and authorization are delegated to an injected trusted principal
resolver. This module has no token parsing, network clients, DB credentials or
operational-control capability. Deploy behind a hardened production WSGI server.
"""
from __future__ import annotations
import json
import time
from metrics import RequestMetrics
from contextlib import nullcontext
from urllib.parse import parse_qs
from pipeline import InfrastructureIntelligencePipeline, InfrastructurePipelineError
from api import InfrastructureResilienceReadAPI
from security import PolicyDenied

MAX_BODY_BYTES=1_048_576


class InfrastructureHTTPError(ValueError):
    pass


class InfrastructureWSGIApp:
    def __init__(self, *, principal_resolver, pipeline: InfrastructureIntelligencePipeline,
                 resilience_api: InfrastructureResilienceReadAPI, actor_context=None,
                 asset_catalog_api=None, skills_catalog_api=None, evidence_catalog_api=None,
                 surface_gateway=None, readiness_check=None, metrics=None):
        if not callable(principal_resolver):
            raise InfrastructureHTTPError("trusted principal resolver required")
        self._principal_resolver=principal_resolver
        self._actor_context=actor_context
        self._pipeline=pipeline
        self._api=resilience_api
        self._asset_catalog_api=asset_catalog_api
        self._skills_catalog_api=skills_catalog_api
        self._evidence_catalog_api=evidence_catalog_api
        self._surface_gateway=surface_gateway
        self._readiness_check=readiness_check
        self._metrics=metrics or RequestMetrics()

    def __call__(self,environ,start_response):
        started=time.monotonic()
        route=self._metric_route(environ.get("PATH_INFO",""))
        def observed_start(status,headers,exc_info=None):
            try:code=int(status.split(" ",1)[0])
            except (ValueError,AttributeError):code=500
            self._metrics.record(route,code,max(0.0,time.monotonic()-started))
            if exc_info is None:return start_response(status,headers)
            return start_response(status,headers,exc_info)
        return self._dispatch(environ,observed_start)

    @staticmethod
    def _metric_route(path):
        if path=="/healthz":return "health"
        if path=="/readyz":return "readiness"
        if path=="/metrics":return "metrics"
        if path.startswith("/v1/surfaces/"):return "surface"
        if path in {"/v1/assets","/v1/skills","/v1/evidence"}:return "catalogue"
        if path.startswith("/v1/infrastructure/resilience/"):return "resilience"
        if path=="/v1/infrastructure/events":return "ingest"
        if path=="/v1/infrastructure/graph-snapshots":return "snapshot"
        return "other"

    def _dispatch(self,environ,start_response):
        method=environ.get("REQUEST_METHOD","")
        path=environ.get("PATH_INFO","")
        query={k:v[-1] for k,v in parse_qs(environ.get("QUERY_STRING",""),keep_blank_values=True).items()}
        request={"method":method,"path":path,"query":query,"environ":environ}
        try:
            if path in ("/v1/infrastructure/resilience/summary","/v1/infrastructure/resilience/impact","/v1/assets","/v1/skills","/v1/evidence") or path.startswith("/v1/surfaces/"):
                principal=self._principal_resolver(request)
                if not isinstance(principal,dict) or not isinstance(principal.get("actor_id"),str):
                    return self._send(start_response,401,{"error":"authentication_required"})
                scope=self._actor_context.bind(principal["actor_id"]) if self._actor_context is not None else nullcontext()
                with scope:
                    if path.startswith("/v1/surfaces/"):
                        if self._surface_gateway is None:return self._send(start_response,503,{"error":"surface_backends_not_configured"})
                        surface_id=path.removeprefix("/v1/surfaces/")
                        result={"status":200,"body":self._surface_gateway.read(surface_id=surface_id,principal=principal,query=query)}
                    elif path=="/v1/assets":
                        if self._asset_catalog_api is None:return self._send(start_response,404,{"error":"not_found"})
                        result=self._asset_catalog_api.handle(principal=principal,query=query)
                    elif path=="/v1/skills":
                        if self._skills_catalog_api is None:return self._send(start_response,404,{"error":"not_found"})
                        result=self._skills_catalog_api.handle(principal=principal,query=query)
                    elif path=="/v1/evidence":
                        if self._evidence_catalog_api is None:return self._send(start_response,404,{"error":"not_found"})
                        result=self._evidence_catalog_api.handle(principal=principal,query=query)
                    else:
                        result=self._api.handle(request)
                return self._send(start_response,result["status"],result["body"],result.get("headers"))
            if method not in ("POST","GET"):
                return self._send(start_response,405,{"error":"method_not_allowed"})
            if path=="/metrics" and method=="GET":
                payload=self._metrics.render()
                start_response("200 OK",[("Content-Type","text/plain; version=0.0.4; charset=utf-8"),
                    ("Content-Length",str(len(payload))),("Cache-Control","no-store"),
                    ("X-Content-Type-Options","nosniff")])
                return [payload]
            if path=="/readyz" and method=="GET":
                if not callable(self._readiness_check):
                    return self._send(start_response,503,{"status":"not_ready","reason":"readiness_not_configured"})
                try:
                    ready=self._readiness_check() is True
                except Exception:
                    ready=False
                return self._send(start_response,200 if ready else 503,{"status":"ready" if ready else "not_ready"})
            if path=="/healthz" and method=="GET":
                return self._send(start_response,200,{"status":"ok","mode":"process-liveness"})
            if method!="POST":
                return self._send(start_response,404,{"error":"not_found"})
            if environ.get("CONTENT_TYPE","").split(";",1)[0].strip().lower()!="application/json":
                return self._send(start_response,415,{"error":"application_json_required"})
            try:
                size=int(environ.get("CONTENT_LENGTH") or "0")
            except ValueError:
                return self._send(start_response,400,{"error":"invalid_content_length"})
            if size<0 or size>MAX_BODY_BYTES:
                return self._send(start_response,413,{"error":"request_body_too_large"})
            raw=environ["wsgi.input"].read(size)
            try:
                body=json.loads(raw.decode("utf-8"))
            except (UnicodeDecodeError,ValueError):
                return self._send(start_response,400,{"error":"invalid_json"})
            if not isinstance(body,dict):
                return self._send(start_response,400,{"error":"json_object_required"})
            request["body"]=body
            request["event"]=body.get("event")
            principal=self._principal_resolver(request)
            if not isinstance(principal,dict):
                return self._send(start_response,401,{"error":"authentication_required"})
            scope=self._actor_context.bind(principal["actor_id"]) if self._actor_context is not None else nullcontext()
            with scope:
                if path=="/v1/infrastructure/events" and method=="POST":
                    receipt=self._pipeline.ingest_event(request)
                    payload={"status":receipt.status,"tenant_ref":receipt.tenant_ref,
                             "source_ref":receipt.source_ref,"event_id":receipt.event_id,
                             "payload_sha256":receipt.payload_sha256,"received_at":receipt.received_at,
                             "human_review_required":receipt.human_review_required,
                             "operational_action_issued":receipt.operational_action_issued}
                    return self._send(start_response,202,payload)
                if path=="/v1/infrastructure/graph-snapshots" and method=="POST":
                    records=body.get("records")
                    if not isinstance(records,list):
                        return self._send(start_response,400,{"error":"records_array_required"})
                    result=self._pipeline.publish_dependency_snapshot(request,records)
                    return self._send(start_response,201,result)
            return self._send(start_response,404,{"error":"not_found"})
        except PermissionError as exc:
            return self._send(start_response,403,{"error":str(exc)})
        except PolicyDenied as exc:
            message=str(exc)
            unauthenticated=("bearer" in message or "token" in message or "issuer" in message or
                             "audience" in message or "subject" in message or "authentication" in message)
            return self._send(start_response,401 if unauthenticated else 403,{"error":message})
        except InfrastructurePipelineError as exc:
            message=str(exc)
            status=401 if "authentication_required" in message else 403
            return self._send(start_response,status,{"error":message})
        except Exception:
            # Do not leak stack traces, credentials, source payloads or internals.
            return self._send(start_response,400,{"error":"request_rejected_or_processing_failed"})

    @staticmethod
    def _send(start_response,status,body,extra_headers=None):
        payload=json.dumps(body,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode("utf-8")
        labels={200:"OK",201:"Created",202:"Accepted",400:"Bad Request",401:"Unauthorized",
                403:"Forbidden",404:"Not Found",405:"Method Not Allowed",413:"Payload Too Large",
                415:"Unsupported Media Type",503:"Service Unavailable"}
        headers=[("Content-Type","application/json; charset=utf-8"),("Content-Length",str(len(payload))),
                 ("Cache-Control","no-store"),("X-Content-Type-Options","nosniff"),
                 ("Referrer-Policy","no-referrer")]
        for key,value in (extra_headers or {}).items():
            if key.lower() not in {"content-type","content-length"}:
                headers.append((key,value))
        start_response(f"{status} {labels.get(status,'Error')}",headers)
        return [payload]
