"""Read-only tenant-scoped infrastructure resilience API service.

Framework-neutral application layer. Authentication, storage and HTTP hosting
are injected by the deployment; this module never trusts tenant IDs from URLs.
"""
from __future__ import annotations
from dependency_graph import assess_declared_impact, assess_structural_resilience


class ResilienceAPIError(ValueError):
    pass


class InfrastructureResilienceReadAPI:
    def __init__(self, *, principal_resolver, graph_store):
        if not callable(principal_resolver) or not callable(getattr(graph_store, "load_snapshot", None)):
            raise ResilienceAPIError("trusted principal resolver and graph store are required")
        self._principal_resolver = principal_resolver
        self._graph_store = graph_store

    def handle(self, request: dict) -> dict:
        if not isinstance(request, dict):
            return self._response(400, {"error": "invalid_request"})
        if request.get("method") != "GET":
            return self._response(405, {"error": "method_not_allowed"})
        principal = self._principal_resolver(request)
        if not isinstance(principal, dict):
            return self._response(401, {"error": "authentication_required"})
        tenant_id = principal.get("tenant_id")
        actor_id = principal.get("actor_id")
        scopes = principal.get("scopes", [])
        if not isinstance(tenant_id, str) or not tenant_id or not isinstance(actor_id, str) or not actor_id:
            return self._response(403, {"error": "invalid_authenticated_context"})
        if not isinstance(scopes, (list, tuple, set)) or "infrastructure:read" not in scopes:
            return self._response(403, {"error": "scope_required"})
        path = request.get("path")
        if path not in ("/v1/infrastructure/resilience/summary", "/v1/infrastructure/resilience/impact"):
            return self._response(404, {"error": "not_found"})
        graph = self._graph_store.load_snapshot(tenant_id=tenant_id)
        if not isinstance(graph, dict) or graph.get("tenant_ref") != tenant_id:
            return self._response(404, {"error": "snapshot_not_found"})
        if path.endswith("/summary"):
            result = assess_structural_resilience(graph)
            result["graph_sha256"] = graph.get("graph_sha256")
            result["requested_by_actor_ref"] = actor_id
            return self._response(200, result)
        query = request.get("query", {})
        asset_ref = query.get("asset_ref") if isinstance(query, dict) else None
        if not isinstance(asset_ref, str) or not asset_ref.strip():
            return self._response(400, {"error": "asset_ref_required"})
        try:
            result = assess_declared_impact(graph, affected_asset_ref=asset_ref)
        except ValueError:
            return self._response(404, {"error": "asset_not_found"})
        result["graph_sha256"] = graph.get("graph_sha256")
        result["requested_by_actor_ref"] = actor_id
        return self._response(200, result)

    @staticmethod
    def _response(status: int, body: dict) -> dict:
        return {"status": status, "headers": {"content-type": "application/json", "cache-control": "no-store"}, "body": body}
