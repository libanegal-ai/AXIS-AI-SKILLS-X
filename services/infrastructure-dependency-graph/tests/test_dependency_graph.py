import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from dependency_graph import DependencyGraphError,build_dependency_graph,assess_declared_impact
class DependencyGraphTests(unittest.TestCase):
 def records(self):
  return [
   {"tenant_ref":"t1","asset_ref":"hospital","depends_on":[{"asset_ref":"substation","evidence_ref":"e1","dependency_type":"electricity"}],"evidence_refs":["e1"]},
   {"tenant_ref":"t1","asset_ref":"water-pump","depends_on":[{"asset_ref":"substation","evidence_ref":"e2","dependency_type":"electricity"}],"evidence_refs":["e2"]},
   {"tenant_ref":"t1","asset_ref":"substation","depends_on":[{"asset_ref":"grid","evidence_ref":"e3","dependency_type":"power-supply"}],"evidence_refs":["e3"]},
   {"tenant_ref":"t1","asset_ref":"grid","depends_on":[],"evidence_refs":["e4"]}]
 def test_builds_deterministic_graph(self):
  a=build_dependency_graph(self.records(),tenant_ref="t1")
  b=build_dependency_graph(list(reversed(self.records())),tenant_ref="t1")
  self.assertEqual(a["graph_sha256"],b["graph_sha256"])
  self.assertEqual(a["dependency_count"],3)
 def test_traverses_declared_dependents(self):
  g=build_dependency_graph(self.records(),tenant_ref="t1")
  result=assess_declared_impact(g,affected_asset_ref="grid")
  self.assertEqual(result["declared_dependent_asset_refs"],["hospital","substation","water-pump"])
  self.assertFalse(result["automated_action_issued"])
 def test_tenant_isolation(self):
  x=self.records();x[0]["tenant_ref"]="t2"
  with self.assertRaisesRegex(DependencyGraphError,"tenant scope"):build_dependency_graph(x,tenant_ref="t1")
 def test_unknown_dependency_target(self):
  x=self.records();x[0]["depends_on"][0]["asset_ref"]="missing"
  with self.assertRaisesRegex(DependencyGraphError,"outside supplied"):build_dependency_graph(x,tenant_ref="t1")
 def test_requires_evidence_for_edge(self):
  x=self.records();x[0]["depends_on"][0]["evidence_ref"]="missing"
  with self.assertRaisesRegex(DependencyGraphError,"linked evidence"):build_dependency_graph(x,tenant_ref="t1")
 def test_rejects_duplicate_assets(self):
  x=self.records();x.append(dict(x[0]))
  with self.assertRaisesRegex(DependencyGraphError,"duplicate asset"):build_dependency_graph(x,tenant_ref="t1")
 def test_rejects_duplicate_edges(self):
  x=self.records();x[0]["depends_on"].append(dict(x[0]["depends_on"][0]))
  with self.assertRaisesRegex(DependencyGraphError,"duplicate dependency"):build_dependency_graph(x,tenant_ref="t1")
 def test_rejects_unknown_impact_target(self):
  g=build_dependency_graph(self.records(),tenant_ref="t1")
  with self.assertRaisesRegex(DependencyGraphError,"not in graph"):assess_declared_impact(g,affected_asset_ref="unknown")
if __name__=="__main__":unittest.main()
