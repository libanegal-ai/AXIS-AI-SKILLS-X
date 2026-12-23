"""Deny-by-default, tenant-scoped AXIS Skill policy and approval decision engine."""
from __future__ import annotations
import hashlib, json, re, uuid
from typing import Any, Callable, Mapping
from authorization import AuthorizationRequest, authorize

_ID=re.compile(r"^[a-z0-9][a-z0-9._-]{2,127}$")
_VERSION=re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(-[0-9A-Za-z.-]+)?(\+[0-9A-Za-z.-]+)?$")

class SkillPolicyError(RuntimeError):
    """A policy, quota, approval or trusted-adapter check denied the request."""

class SkillPolicyEngine:
    def __init__(self, *, policy_get: Callable, usage_get: Callable,
                 approval_get: Callable | None, audit_append: Callable):
        for name, adapter in {"policy_get":policy_get,"usage_get":usage_get,"audit_append":audit_append}.items():
            if not callable(adapter): raise TypeError(name+" trusted adapter is required")
        if approval_get is not None and not callable(approval_get): raise TypeError("approval_get must be callable or None")
        self.policy_get,self.usage_get,self.approval_get,self.audit=policy_get,usage_get,approval_get,audit_append

    @staticmethod
    def _identity(principal: Any):
        try:
            tenant=str(uuid.UUID(principal.tenant_id)); actor=str(uuid.UUID(principal.account_id))
        except (AttributeError,TypeError,ValueError):
            raise SkillPolicyError("authenticated UUID tenant and actor are required") from None
        ctx=getattr(principal,"context",None)
        if getattr(ctx,"tenant_id",None)!=tenant or getattr(ctx,"actor_id",None)!=actor:
            raise SkillPolicyError("principal context does not match authenticated identity")
        return tenant,actor

    @staticmethod
    def _digest(payload):
        try: raw=json.dumps(payload,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()
        except (TypeError,ValueError): raise SkillPolicyError("input must be finite JSON-compatible data") from None
        if len(raw)>1024*1024: raise SkillPolicyError("input payload exceeds 1 MiB")
        return hashlib.sha256(raw).hexdigest()

    def evaluate(self, *, principal: Any, now: int, skill_id: str, skill_version: str,
                 input_payload: Any, requested_scopes: list[str], requested_data_classes: list[str],
                 estimated_cost_minor: int=0, currency: str="GBP",
                 approval_reference: str | None=None) -> dict[str,Any]:
        tenant,actor=self._identity(principal)
        if not isinstance(skill_id,str) or not _ID.fullmatch(skill_id): raise SkillPolicyError("invalid skill_id")
        if not isinstance(skill_version,str) or not _VERSION.fullmatch(skill_version): raise SkillPolicyError("invalid skill_version")
        for values,name in ((requested_scopes,"requested_scopes"),(requested_data_classes,"requested_data_classes")):
            if not isinstance(values,list) or any(not isinstance(x,str) or not x for x in values):
                raise SkillPolicyError(name+" must be a list of non-empty strings")
            if len(set(values))!=len(values): raise SkillPolicyError("duplicate values in "+name)
        if isinstance(estimated_cost_minor,bool) or not isinstance(estimated_cost_minor,int) or estimated_cost_minor<0:
            raise SkillPolicyError("estimated_cost_minor must be a non-negative integer")
        if not isinstance(currency,str) or not re.fullmatch(r"[A-Z]{3}",currency): raise SkillPolicyError("currency must be a three-letter code")
        digest=self._digest(input_payload)
        try: policy=self.policy_get(tenant,skill_id,skill_version)
        except Exception as exc: raise SkillPolicyError("trusted policy lookup failed") from exc
        if not isinstance(policy,Mapping) or policy.get("tenant_id")!=tenant: raise SkillPolicyError("policy missing or tenant mismatch")
        if policy.get("status")!="active": raise SkillPolicyError("no active policy permits this execution")
        if policy.get("skill_id") not in {skill_id,"*"} or policy.get("skill_version") not in {skill_version,"*"}:
            raise SkillPolicyError("policy does not cover this Skill version")
        max_age=policy.get("max_authentication_age_seconds",3600)
        if isinstance(max_age,bool) or not isinstance(max_age,int) or not 1<=max_age<=86400:
            raise SkillPolicyError("invalid policy authentication-age limit")
        require_mfa=policy.get("require_mfa",False) is True
        authorize(principal,AuthorizationRequest(action="skills.execute",resource_tenant_id=tenant,
            required_permission="skills.execute",data_classification="internal",
            environment=principal.context.environment,require_mfa=require_mfa,
            max_authentication_age_seconds=max_age),now=now)
        allowed_scopes=set(policy.get("allowed_scopes",[])); allowed_classes=set(policy.get("allowed_data_classes",[]))
        if not set(requested_scopes).issubset(allowed_scopes): raise SkillPolicyError("requested Skill scopes exceed tenant policy")
        if not set(requested_scopes).issubset(set(principal.permissions)): raise SkillPolicyError("principal lacks requested Skill scopes")
        if not set(requested_data_classes).issubset(allowed_classes): raise SkillPolicyError("requested data classes exceed tenant policy")
        if not set(requested_data_classes).issubset(set(principal.context.granted_data_classes)):
            raise SkillPolicyError("principal is not authorised for requested data classes")
        limits=[policy.get("max_cost_per_call_minor",0),policy.get("max_spend_minor",0),policy.get("max_calls",0)]
        if any(isinstance(x,bool) or not isinstance(x,int) or x<0 for x in limits): raise SkillPolicyError("invalid policy quota limit")
        max_call,max_spend,max_calls=limits
        if policy.get("currency",currency)!=currency: raise SkillPolicyError("cost currency does not match policy currency")
        if estimated_cost_minor>max_call: raise SkillPolicyError("per-call spending limit exceeded")
        try: usage=self.usage_get(tenant,policy.get("period_key"))
        except Exception as exc: raise SkillPolicyError("trusted usage ledger lookup failed") from exc
        if not isinstance(usage,Mapping) or usage.get("tenant_id")!=tenant: raise SkillPolicyError("usage record missing or tenant mismatch")
        calls,spend=usage.get("calls",0),usage.get("spend_minor",0)
        if any(isinstance(x,bool) or not isinstance(x,int) or x<0 for x in (calls,spend)):
            raise SkillPolicyError("invalid usage ledger counters")
        if calls>=max_calls: raise SkillPolicyError("execution call quota exhausted")
        if spend+estimated_cost_minor>max_spend: raise SkillPolicyError("tenant spending budget would be exceeded")
        approval_required=policy.get("human_approval_required",False) is True
        if approval_required:
            if self.approval_get is None or not isinstance(approval_reference,str) or not approval_reference:
                raise SkillPolicyError("human approval is required")
            try: approval=self.approval_get(tenant,approval_reference)
            except Exception as exc: raise SkillPolicyError("trusted approval lookup failed") from exc
            if not isinstance(approval,Mapping): raise SkillPolicyError("approval not found")
            valid=(approval.get("tenant_id")==tenant and approval.get("status")=="approved"
                and approval.get("skill_id")==skill_id and approval.get("skill_version")==skill_version
                and approval.get("input_sha256")==digest and approval.get("expires_at",0)>now
                and approval.get("approver_id")!=actor and approval.get("mfa_authenticated") is True)
            if not valid: raise SkillPolicyError("approval is invalid, expired, mismatched or not independently authorised")
        decision={"decision":"allow","tenant_id":tenant,"actor_id":actor,"skill_id":skill_id,
            "skill_version":skill_version,"input_sha256":digest,"requested_scopes":sorted(requested_scopes),
            "requested_data_classes":sorted(requested_data_classes),"estimated_cost_minor":estimated_cost_minor,
            "currency":currency,"approval_required":approval_required,
            "approval_reference":approval_reference if approval_required else None,
            "policy_period_key":policy.get("period_key"),"usage_before":{"calls":calls,"spend_minor":spend}}
        try: self.audit({"event_type":"skills.policy.decision.allowed",**decision})
        except Exception as exc: raise SkillPolicyError("durable policy audit failed; execution must not proceed") from exc
        return decision
