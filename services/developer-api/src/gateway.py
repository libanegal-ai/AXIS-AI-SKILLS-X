"""Framework-neutral AXIS Developer API gateway.

HTTP server, OIDC verifier, persistent registry, idempotency store and runtime
are injected by the deployment host. This module never trusts tenant/actor IDs
from caller payloads.
"""
from __future__ import annotations
import hashlib, json, re, time
from dataclasses import dataclass
from typing import Any, Callable, Mapping
from authorization import AuthorizationRequest, authorize
from security import ExecutionContext, SecureSkillRuntime, SkillDescriptor, PolicyDenied

_ID=re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")
_KEY=re.compile(r"^[A-Za-z0-9._:-]{16,128}$")
MAX_BODY_BYTES=1_000_000

@dataclass(frozen=True)
class APIResponse:
    status:int
    body:Mapping[str,Any]
    headers:Mapping[str,str]

class DeveloperAPIGateway:
    def __init__(self,*,authenticate:Callable[[str,str,str],Any],
                 registry_lookup:Callable[[str,str],Mapping[str,Any]|None],
                 authorizer:Callable[[Any,AuthorizationRequest,int],bool],
                 runtime:SecureSkillRuntime,
                 handler_lookup:Callable[[str,str],Callable],
                 schema_lookup:Callable[[str,str],Mapping[str,Any]],
                 idempotency_get:Callable[[str,str,str],Mapping[str,Any]|None],
                 idempotency_put:Callable[[str,str,str,str,Mapping[str,Any]],bool],
                 audit:Callable[[Mapping[str,Any]],bool],
                 clock:Callable[[],int]|None=None,
                 orchestrator:Any|None=None):
        required=(authenticate,registry_lookup,authorizer,handler_lookup,schema_lookup,idempotency_get,idempotency_put,audit)
        if not all(callable(x) for x in required): raise ValueError("all host adapters are required")
        self.authenticate=authenticate; self.registry_lookup=registry_lookup
        self.authorizer=authorizer; self.runtime=runtime; self.handler_lookup=handler_lookup
        self.schema_lookup=schema_lookup; self.idempotency_get=idempotency_get
        if orchestrator is not None and not callable(getattr(orchestrator, 'execute', None)):
            raise ValueError('orchestrator.execute adapter required')
        self.idempotency_put=idempotency_put; self.audit=audit; self.clock=clock or (lambda:int(time.time()))
        self.orchestrator=orchestrator

    def _response(self,status:int,body:Mapping[str,Any],request_id:str)->APIResponse:
        return APIResponse(status,dict(body),{"Content-Type":"application/json","Cache-Control":"no-store","X-Request-ID":request_id})

    def execute(self,*,bearer_token:str,tenant_id:str,request_id:str,correlation_id:str,
                skill_id:str,version:str,idempotency_key:str,payload:Mapping[str,Any],
                environment:str="production",approval_reference:str|None=None)->APIResponse:
        if not all(isinstance(x,str) and _ID.fullmatch(x) for x in (tenant_id,request_id,correlation_id,skill_id,version)):
            return self._response(400,{"error":{"code":"invalid_request","message":"Invalid request identifiers"}},request_id if isinstance(request_id,str) else "unknown")
        if not isinstance(idempotency_key,str) or not _KEY.fullmatch(idempotency_key):
            return self._response(400,{"error":{"code":"idempotency_key_required","message":"A valid Idempotency-Key is required"}},request_id)
        if not isinstance(payload,Mapping): return self._response(400,{"error":{"code":"invalid_payload","message":"JSON object payload required"}},request_id)
        try:
            encoded=json.dumps(payload,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
            if len(encoded)>MAX_BODY_BYTES: raise ValueError()
        except (TypeError,ValueError):
            return self._response(413,{"error":{"code":"payload_rejected","message":"Payload is invalid or exceeds size policy"}},request_id)
        digest=hashlib.sha256(encoded).hexdigest()
        try:
            principal=self.authenticate(bearer_token,tenant_id,request_id)
            context=principal.context
            if context.tenant_id!=tenant_id or context.request_id!=request_id or context.correlation_id!=correlation_id:
                raise PolicyDenied("authenticated request context mismatch")
            req=AuthorizationRequest("skills.execute",tenant_id,"skills.execute","internal",environment)
            if self.authorizer(principal,req,self.clock()) is not True: raise PolicyDenied("permission denied")
            prior=self.idempotency_get(tenant_id,principal.account_id,idempotency_key)
            if prior:
                if prior.get("payload_hash")!=digest or prior.get("skill_id")!=skill_id or prior.get("version")!=version:
                    return self._response(409,{"error":{"code":"idempotency_conflict","message":"Key already used for a different request"}},request_id)
                return self._response(int(prior["status"]),prior["body"],request_id)
            if self.orchestrator is not None:
                result=self.orchestrator.execute(principal=principal,skill_id=skill_id,
                    skill_version=version,input_payload=payload,
                    idempotency_key=idempotency_key,approval_reference=approval_reference)
                body={"execution_id":request_id,"skill_id":skill_id,"skill_version":version,
                      "status":"completed","result":result}
                if self.audit({"event":"skills.execution.result_ready","tenant_id":tenant_id,
                    "actor_id":principal.account_id,"request_id":request_id,"skill_id":skill_id,
                    "version":version,"reservation_id":result.get("reservation_id"),
                    "outcome":"result_ready"}) is not True:
                    raise RuntimeError("durable API result audit not confirmed")
                record={"payload_hash":digest,"skill_id":skill_id,"version":version,"status":200,"body":body}
                if self.idempotency_put(tenant_id,principal.account_id,idempotency_key,digest,record) is not True:
                    raise RuntimeError("API idempotency result was not durably committed")
                return self._response(200,body,request_id)
            entry=self.registry_lookup(skill_id,version)
            if not isinstance(entry,Mapping): return self._response(404,{"error":{"code":"skill_not_found","message":"Skill version not found"}},request_id)
            descriptor=entry.get("descriptor")
            if not isinstance(descriptor,SkillDescriptor) or descriptor.skill_id!=skill_id or descriptor.version!=version:
                raise PolicyDenied("registry descriptor binding invalid")
            handler=self.handler_lookup(skill_id,version)
            schemas=self.schema_lookup(skill_id,version)
            if not isinstance(schemas,Mapping) or set(schemas)!={"input","output"}: raise PolicyDenied("Skill schemas unavailable")
            result=self.runtime.invoke(descriptor=descriptor,context=context,handler=handler,payload=payload,
                                       input_schema=schemas["input"],output_schema=schemas["output"])
            body={"execution_id":request_id,"skill_id":skill_id,"skill_version":version,"status":"completed","result":result}
            response_status=200
            if self.audit({"event":"skills.execution.result_ready","tenant_id":tenant_id,"actor_id":principal.account_id,
                           "request_id":request_id,"skill_id":skill_id,"version":version,"outcome":"result_ready"}) is not True:
                raise RuntimeError("durable audit not confirmed")
            record={"payload_hash":digest,"skill_id":skill_id,"version":version,"status":response_status,"body":body}
            if self.idempotency_put(tenant_id,principal.account_id,idempotency_key,digest,record) is not True:
                raise RuntimeError("idempotency result was not durably committed")
            return self._response(response_status,body,request_id)
        except PolicyDenied:
            try: self.audit({"event":"skills.execution.denied","tenant_id":tenant_id,"request_id":request_id,"outcome":"denied"})
            except Exception: pass
            return self._response(403,{"error":{"code":"access_denied","message":"Request denied by AXIS policy"}},request_id)
        except Exception:
            return self._response(500,{"error":{"code":"internal_error","message":"Request could not be completed"}},request_id)
