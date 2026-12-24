import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"services/infrastructure-dependency-graph"/"src"))
sys.path.insert(0,str(ROOT/"services/infrastructure-resilience-api"/"src"))
from dependency_graph import build_dependency_graph
from api import InfrastructureResilienceReadAPI


class Store:
    def __init__(self, graph): self.graph=graph
    def load_snapshot(self, *, tenant_id):
        return self.graph if self.graph["tenant_ref"] == tenant_id else None


class ResilienceAPITests(unittest.TestCase):
    def setUp(self):
        records=[
            {"tenant_ref":"tenant-a","asset_ref":"clinic","depends_on":[{"asset_ref":"power","evidence_ref":"e1","dependency_type":"electricity"}],"evidence_refs":["e1"],"recovery_evidence_refs":["r1"]},
            {"tenant_ref":"tenant-a","asset_ref":"power","depends_on":[],"evidence_refs":["e2"]},
        ]
        self.graph=build_dependency_graph(records,tenant_ref="tenant-a")
        self.principal={"tenant_id":"tenant-a","actor_id":"actor-1","scopes":["infrastructure:read"]}
        self.api=InfrastructureResilienceReadAPI(principal_resolver=lambda req:self.principal,graph_store=Store(self.graph))

    def test_summary_is_tenant_bound_and_read_only(self):
        response=self.api.handle({"method":"GET","path":"/v1/infrastructure/resilience/summary"})
        self.assertEqual(response["status"],200)
        self.assertEqual(response["body"]["tenant_ref"],"tenant-a")
        self.assertEqual(response["body"]["recovery_evidence_reference_coverage"],0.5)
        self.assertFalse(response["body"]["automated_action_issued"])
        self.assertEqual(response["headers"]["cache-control"],"no-store")

    def test_query_tenant_cannot_override_authenticated_tenant(self):
        response=self.api.handle({"method":"GET","path":"/v1/infrastructure/resilience/summary","query":{"tenant_id":"tenant-b"}})
        self.assertEqual(response["status"],200)
        self.assertEqual(response["body"]["tenant_ref"],"tenant-a")

    def test_requires_authentication(self):
        self.api._principal_resolver=lambda req:None
        self.assertEqual(self.api.handle({"method":"GET","path":"/v1/infrastructure/resilience/summary"})["status"],401)

    def test_requires_read_scope(self):
        self.principal={"tenant_id":"tenant-a","actor_id":"actor-1","scopes":[]}
        self.assertEqual(self.api.handle({"method":"GET","path":"/v1/infrastructure/resilience/summary"})["status"],403)

    def test_rejects_non_get(self):
        self.assertEqual(self.api.handle({"method":"POST","path":"/v1/infrastructure/resilience/summary"})["status"],405)

    def test_impact_requires_asset_reference(self):
        response=self.api.handle({"method":"GET","path":"/v1/infrastructure/resilience/impact","query":{}})
        self.assertEqual(response["status"],400)

    def test_impact_returns_declared_dependents(self):
        response=self.api.handle({"method":"GET","path":"/v1/infrastructure/resilience/impact","query":{"asset_ref":"power"}})
        self.assertEqual(response["status"],200)
        self.assertEqual(response["body"]["declared_dependent_asset_refs"],["clinic"])

    def test_unknown_asset_is_not_disclosed(self):
        response=self.api.handle({"method":"GET","path":"/v1/infrastructure/resilience/impact","query":{"asset_ref":"unknown"}})
        self.assertEqual(response["status"],404)


if __name__=="__main__": unittest.main()
