"""Tenant-scoped, read-only infrastructure dependency graph analysis.

Impact traversal describes declared dependencies only. It is not a prediction,
safety rating, probability estimate or operational instruction.
"""
from __future__ import annotations
import hashlib, json
from collections import deque

class DependencyGraphError(ValueError):
    pass

def build_dependency_graph(records: list[dict], *, tenant_ref: str, max_assets: int = 10000) -> dict:
    if not isinstance(tenant_ref,str) or not tenant_ref.strip():
        raise DependencyGraphError("tenant_ref is required")
    if not isinstance(records,list) or not records or len(records)>max_assets:
        raise DependencyGraphError("records must contain 1..max_assets assets")
    nodes={}
    edges=[]
    for item in records:
        if not isinstance(item,dict) or (set(item)-{"tenant_ref","asset_ref","depends_on","evidence_refs","recovery_evidence_refs"}) or not {"tenant_ref","asset_ref","depends_on","evidence_refs"}.issubset(item):
            raise DependencyGraphError("asset record fields are invalid")
        if item["tenant_ref"] != tenant_ref:
            raise DependencyGraphError("tenant scope mismatch")
        asset=item["asset_ref"]
        if not isinstance(asset,str) or not asset.strip():
            raise DependencyGraphError("asset_ref is required")
        if asset in nodes:
            raise DependencyGraphError("duplicate asset_ref")
        refs=item["evidence_refs"]
        deps=item["depends_on"]
        if not isinstance(refs,list) or not refs or any(not isinstance(x,str) or not x.strip() for x in refs) or len(refs)!=len(set(refs)):
            raise DependencyGraphError("evidence_refs must be unique non-empty references")
        if not isinstance(deps,list) or len(deps)>500:
            raise DependencyGraphError("depends_on must be a bounded list")
        recovery_refs=item.get("recovery_evidence_refs", [])
        if not isinstance(recovery_refs,list) or any(not isinstance(x,str) or not x.strip() for x in recovery_refs) or len(recovery_refs)!=len(set(recovery_refs)):
            raise DependencyGraphError("recovery_evidence_refs must be unique non-empty references")
        nodes[asset]={"evidence":set(refs),"recovery":set(recovery_refs)}
        for dep in deps:
            if not isinstance(dep,dict) or set(dep)!={"asset_ref","evidence_ref","dependency_type"}:
                raise DependencyGraphError("dependency edge shape is invalid")
            target=dep["asset_ref"]
            if not isinstance(target,str) or not target.strip() or target==asset:
                raise DependencyGraphError("dependency target is invalid")
            if dep["evidence_ref"] not in refs:
                raise DependencyGraphError("dependency edge requires linked evidence")
            if not isinstance(dep["dependency_type"],str) or not dep["dependency_type"].strip():
                raise DependencyGraphError("dependency_type is required")
            edges.append((asset,target,dep["dependency_type"],dep["evidence_ref"]))
    known=set(nodes)
    seen=set()
    for source,target,kind,evidence in edges:
        if target not in known:
            raise DependencyGraphError("dependency target is outside supplied graph")
        key=(source,target,kind)
        if key in seen:
            raise DependencyGraphError("duplicate dependency edge")
        seen.add(key)
    canonical={"tenant_ref":tenant_ref,"nodes":sorted(nodes),"recovery_evidence":{k:sorted(v["recovery"]) for k,v in sorted(nodes.items())},"edges":[{"dependent":a,"dependency":b,"dependency_type":c,"evidence_ref":d} for a,b,c,d in sorted(edges)]}
    digest=hashlib.sha256(json.dumps(canonical,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
    return {**canonical,"asset_count":len(nodes),"dependency_count":len(edges),"graph_sha256":digest,"result_class":"INFORMATIONAL","human_review_required":True,"automated_action_issued":False}

def assess_declared_impact(graph: dict, *, affected_asset_ref: str) -> dict:
    if not isinstance(graph,dict) or not isinstance(graph.get("nodes"),list) or not isinstance(graph.get("edges"),list):
        raise DependencyGraphError("validated graph is required")
    if affected_asset_ref not in graph["nodes"]:
        raise DependencyGraphError("affected asset is not in graph")
    # Edges are dependent -> dependency. Traverse reverse edges to find
    # declared dependents that may be affected if this dependency is unavailable.
    reverse={node:[] for node in graph["nodes"]}
    for edge in graph["edges"]:
        if set(edge)!={"dependent","dependency","dependency_type","evidence_ref"}:
            raise DependencyGraphError("graph edge shape is invalid")
        reverse[edge["dependency"]].append(edge["dependent"])
    visited={affected_asset_ref}
    queue=deque([affected_asset_ref])
    while queue:
        current=queue.popleft()
        for dependent in sorted(reverse[current]):
            if dependent not in visited:
                visited.add(dependent)
                queue.append(dependent)
    impacted=sorted(visited-{affected_asset_ref})
    return {"tenant_ref":graph.get("tenant_ref"),"affected_asset_ref":affected_asset_ref,"declared_dependent_asset_refs":impacted,"declared_dependent_count":len(impacted),"scope":"DECLARED_DEPENDENCIES_ONLY","limitations":["No failure probability or outage duration is estimated","Undeclared or stale dependencies are not represented","No safety determination or operational action is made"],"result_class":"INFORMATIONAL","human_review_required":True,"automated_action_issued":False}

def assess_structural_resilience(graph: dict) -> dict:
    """Report structural dependency concentration and recovery-evidence presence."""
    if not isinstance(graph,dict) or not isinstance(graph.get("nodes"),list) or not isinstance(graph.get("edges"),list):
        raise DependencyGraphError("validated graph is required")
    nodes=graph["nodes"]
    if not nodes or len(nodes)!=len(set(nodes)):
        raise DependencyGraphError("graph nodes are invalid")
    recovery=graph.get("recovery_evidence",{})
    if not isinstance(recovery,dict) or set(recovery)-set(nodes):
        raise DependencyGraphError("recovery evidence map is invalid")
    by_dependent={}
    fanout={node:0 for node in nodes}
    for edge in graph["edges"]:
        if not isinstance(edge,dict) or set(edge)!={"dependent","dependency","dependency_type","evidence_ref"}:
            raise DependencyGraphError("graph edge shape is invalid")
        dependent,dependency,kind=edge["dependent"],edge["dependency"],edge["dependency_type"]
        if dependent not in fanout or dependency not in fanout:
            raise DependencyGraphError("graph edge references unknown node")
        by_dependent.setdefault((dependent,kind),set()).add(dependency)
        fanout[dependency]+=1
    single_source=[]
    alternatives=[]
    for (dependent,kind),providers in sorted(by_dependent.items()):
        item={"asset_ref":dependent,"dependency_type":kind,"declared_provider_count":len(providers)}
        (single_source if len(providers)==1 else alternatives).append(item)
    with_recovery=sum(bool(recovery.get(node,[])) for node in nodes)
    return {
        "tenant_ref":graph.get("tenant_ref"),
        "single_declared_provider_dependencies":single_source,
        "multiple_declared_provider_dependencies":alternatives,
        "dependency_fanout":{k:v for k,v in sorted(fanout.items())},
        "assets_with_recovery_evidence_reference_count":with_recovery,
        "asset_count":len(nodes),
        "recovery_evidence_reference_coverage":round(with_recovery/len(nodes),4),
        "interpretation":"Structural inventory only; multiple declared providers are not verified failover capability.",
        "limitations":["No failure likelihood, outage duration or loss is estimated","Provider independence and capacity are not verified","Recovery evidence presence does not prove recovery readiness","Missing or stale source records may change these indicators"],
        "result_class":"INFORMATIONAL",
        "human_review_required":True,
        "automated_action_issued":False,
    }
