"""Composition layer for authorised infrastructure ingestion and graph publishing.

All authentication, source grants, signature verification, tenant mapping and
persistence are injected. This module performs no network or control actions.
"""
from __future__ import annotations
import uuid
from dependency_graph import build_dependency_graph


class InfrastructurePipelineError(ValueError):
    pass


class InfrastructureIntelligencePipeline:
    def __init__(self, *, principal_resolver, connector_gateway, graph_store, tenant_uuid_resolver):
        if not callable(principal_resolver) or not callable(getattr(connector_gateway,"ingest",None)):
            raise InfrastructurePipelineError("trusted principal resolver and connector gateway are required")
        if not callable(getattr(graph_store,"save_snapshot",None)) or not callable(tenant_uuid_resolver):
            raise InfrastructurePipelineError("graph store and trusted tenant UUID resolver are required")
        self._principal_resolver=principal_resolver
        self._connector_gateway=connector_gateway
        self._graph_store=graph_store
        self._tenant_uuid_resolver=tenant_uuid_resolver

    def ingest_event(self, request: dict):
        principal=self._principal_resolver(request)
        if not isinstance(principal,dict):
            raise InfrastructurePipelineError("authentication_required")
        tenant_ref=principal.get("tenant_ref")
        scopes=principal.get("scopes",[])
        if not isinstance(tenant_ref,str) or not tenant_ref.strip():
            raise InfrastructurePipelineError("authenticated_tenant_context_required")
        if not isinstance(scopes,(list,tuple,set)) or "infrastructure:ingest" not in scopes:
            raise InfrastructurePipelineError("infrastructure:ingest_scope_required")
        envelope=request.get("event") if isinstance(request,dict) else None
        return self._connector_gateway.ingest(envelope,authenticated_tenant_ref=tenant_ref)

    def publish_dependency_snapshot(self, request: dict, records: list[dict]) -> dict:
        principal=self._principal_resolver(request)
        if not isinstance(principal,dict):
            raise InfrastructurePipelineError("authentication_required")
        tenant_ref=principal.get("tenant_ref")
        scopes=principal.get("scopes",[])
        if not isinstance(tenant_ref,str) or not tenant_ref.strip():
            raise InfrastructurePipelineError("authenticated_tenant_context_required")
        if not isinstance(scopes,(list,tuple,set)) or "infrastructure:publish" not in scopes:
            raise InfrastructurePipelineError("infrastructure:publish_scope_required")
        resolved_tenant_id=self._tenant_uuid_resolver(tenant_ref)
        try:
            tenant_id=str(uuid.UUID(resolved_tenant_id))
        except (TypeError,ValueError,AttributeError) as exc:
            raise InfrastructurePipelineError("trusted tenant resolver must return a valid UUID") from exc
        graph=build_dependency_graph(records,tenant_ref=tenant_id)
        stored=self._graph_store.save_snapshot(tenant_id=tenant_id,graph=graph)
        return {
            "tenant_ref":tenant_ref,
            "tenant_id":tenant_id,
            "graph_sha256":graph["graph_sha256"],
            "asset_count":graph["asset_count"],
            "dependency_count":graph["dependency_count"],
            "persisted":bool(stored),
            "result_class":"INFORMATIONAL",
            "human_review_required":True,
            "automated_action_issued":False,
        }
