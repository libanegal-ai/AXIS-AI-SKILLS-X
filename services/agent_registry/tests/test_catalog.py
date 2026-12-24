import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"services/agent_registry/src"))
from catalog import AGENTS,validate_catalogue,list_agents
class AgentCatalogueTests(unittest.TestCase):
 def test_exactly_sixteen_unique_proposed_roles(self):
  self.assertTrue(validate_catalogue());self.assertEqual(len(AGENTS),16);self.assertEqual(len({a.agent_id for a in AGENTS}),16)
 def test_no_role_has_implicit_tool_or_execution_authority(self):
  for agent in list_agents():
   self.assertFalse(agent.execution_enabled);self.assertEqual(agent.default_tool_scopes,());self.assertTrue(agent.human_approval_required)
if __name__=="__main__":unittest.main()
