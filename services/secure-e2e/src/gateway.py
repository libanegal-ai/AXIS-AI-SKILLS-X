"""Tenant-bound secure gateway for the AXIS Foundational 10 workflow.

The caller must supply ExecutionContext from trusted authentication middleware.
This module does not authenticate identities or isolate databases/storage.
"""
from __future__ import annotations

from typing import Any, Callable, Dict, Mapping

from security import ExecutionContext, SecureSkillRuntime, SkillDescriptor, PolicyDenied
from workflow import SKILL_ORDER, run_mobility_evidence_workflow


def run_secure_mobility_workflow(
    *,
    case: Mapping[str, Any],
    skill_functions: Mapping[str, Callable[[Mapping[str, Any]], Mapping[str, Any]]],
    descriptors: Mapping[str, SkillDescriptor],
    schemas: Mapping[str, Mapping[str, Mapping[str, Any]]],
    runtime: SecureSkillRuntime,
    context: ExecutionContext,
    approval_authorizer: Callable[[Mapping[str, Any], ExecutionContext], bool] | None = None,
    approval_audit_sink: Callable[[Mapping[str, Any]], Any] | None = None,
) -> Dict[str, Any]:
    """Run the ten-Skill workflow with each callable behind SecureSkillRuntime.

    schemas[skill_id] must contain 'input' and 'output' JSON Schema objects.
    The runtime's validator must perform full JSON Schema validation.
    Host identity, tenant membership, scopes and data grants must be authoritative.
    """
    if not isinstance(case, Mapping):
        raise TypeError("case must be a mapping")
    request_id = case.get("request_id")
    if not isinstance(request_id, str) or context.request_id != request_id:
        raise PolicyDenied("authenticated execution context request_id must match the workflow case")
    if context.environment != runtime.environment:
        raise PolicyDenied("execution context and runtime environments differ")

    expected = set(SKILL_ORDER)
    if set(skill_functions) != expected:
        raise PolicyDenied("the exact registered Foundational 10 callable set is required")
    if set(descriptors) != expected:
        raise PolicyDenied("the exact registered Foundational 10 descriptor set is required")
    if set(schemas) != expected:
        raise PolicyDenied("the exact registered Foundational 10 schema set is required")

    secure_functions: Dict[str, Callable[[Mapping[str, Any]], Mapping[str, Any]]] = {}
    for skill_id in SKILL_ORDER:
        descriptor = descriptors[skill_id]
        if descriptor.skill_id != skill_id:
            raise PolicyDenied("descriptor identity does not match the registered Skill")
        if not callable(skill_functions[skill_id]):
            raise PolicyDenied("Skill handler is unavailable")
        contract = schemas[skill_id]
        if not isinstance(contract, Mapping) or set(contract) != {"input", "output"}:
            raise PolicyDenied("each Skill requires exact input and output schema contracts")
        if not isinstance(contract["input"], Mapping) or not isinstance(contract["output"], Mapping):
            raise PolicyDenied("input and output schemas must be objects")

        def make_secure_handler(
            selected_id: str,
            selected_descriptor: SkillDescriptor,
            selected_contract: Mapping[str, Mapping[str, Any]],
        ) -> Callable[[Mapping[str, Any]], Mapping[str, Any]]:
            def invoke(payload: Mapping[str, Any]) -> Mapping[str, Any]:
                return runtime.invoke(
                    descriptor=selected_descriptor,
                    context=context,
                    handler=lambda safe_payload, _ctx: skill_functions[selected_id](safe_payload),
                    payload=payload,
                    input_schema=selected_contract["input"],
                    output_schema=selected_contract["output"],
                )
            return invoke

        secure_functions[skill_id] = make_secure_handler(skill_id, descriptor, contract)

    def authorize_approval(item: Mapping[str, Any]) -> bool:
        # Never treat approver_id/approver_role in the case as authenticated claims.
        event_base = {
            "event_type": "human_approval_authorization",
            "tenant_id": context.tenant_id,
            "actor_id": context.actor_id,
            "request_id": context.request_id,
            "correlation_id": context.correlation_id,
            "approval_id": item.get("approval_id"),
            "requested_decision": item.get("decision"),
        }
        if not callable(approval_authorizer) or not callable(approval_audit_sink):
            return False
        if approval_audit_sink({**event_base, "authorization_status": "requested"}) is not True:
            return False
        try:
            allowed = approval_authorizer(item, context) is True
        except Exception:
            allowed = False
        persisted = approval_audit_sink({
            **event_base,
            "authorization_status": "authorized" if allowed else "denied",
        })
        return allowed and persisted is True

    result = run_mobility_evidence_workflow(
        case,
        secure_functions,
        approval_authorizer=authorize_approval,
    )
    result["execution_security"] = {
        "mode": "secure_runtime_wrapped_reference",
        "tenant_context_bound": True,
        "skill_invocations_policy_checked": True,
        "schema_validation_required": True,
        "approval_authorization_host_controlled": True,
        "tenant_database_isolation": "host_responsibility_not_implemented",
        "process_sandbox": "not_implemented",
        "durable_audit": "host_sink_required_not_provided_by_reference",
    }
    return result
