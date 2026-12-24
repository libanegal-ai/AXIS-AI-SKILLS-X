import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from workflow import WORKFLOWS,list_workflows,GovernedAgentExecutor,AgentWorkflowDenied
class AgentWorkflowTests(unittest.TestCase):
 def setUp(self):
  self.calls=[];self.records={}
  self.executor=GovernedAgentExecutor(authorize_tool=lambda *a:True,approval_check=lambda *a:True,
   dispatch_tool=lambda *a:self.calls.append(a) or {"ok":True},idempotency_get=lambda *a:self.records.get(a),
   commit_result_audit=lambda r:self.records.__setitem__((r["tenant_id"],r["actor_id"],r["idempotency_key"]),r) or True)
 def test_all_16_have_read_only_human_approved_workflows(self):
  self.assertEqual(len(list_workflows()),16)
  self.assertTrue(all(w.read_only and w.human_approval_required for w in WORKFLOWS))
 def test_denies_missing_approval(self):
  ex=GovernedAgentExecutor(authorize_tool=lambda *a:True,approval_check=lambda *a:False,
   dispatch_tool=lambda *a:{"ok":True},idempotency_get=lambda *a:None,commit_result_audit=lambda r:True)
  with self.assertRaises(AgentWorkflowDenied):ex.execute_step(agent_id="axis.agent.data-quality",tenant_id="t1",actor_id="u1",workflow_id="axis.workflow.data-quality",step_id="step-1",idempotency_key="k1",approval_ref="approval",tool_input={})
 def test_denies_missing_scope(self):
  ex=GovernedAgentExecutor(authorize_tool=lambda *a:False,approval_check=lambda *a:True,
   dispatch_tool=lambda *a:{"ok":True},idempotency_get=lambda *a:None,commit_result_audit=lambda r:True)
  with self.assertRaises(AgentWorkflowDenied):ex.execute_step(agent_id="axis.agent.data-quality",tenant_id="t1",actor_id="u1",workflow_id="axis.workflow.data-quality",step_id="step-1",idempotency_key="k1",approval_ref="approval",tool_input={})
 def test_executes_only_after_scope_and_exact_input_approval(self):
  r=self.executor.execute_step(agent_id="axis.agent.data-quality",tenant_id="t1",actor_id="u1",workflow_id="axis.workflow.data-quality",step_id="step-1",idempotency_key="k1",approval_ref="approval-1",tool_input={"asset":"A"})
  self.assertTrue(r["result"]["ok"]);self.assertEqual(len(self.calls),1)
 def test_idempotent_replay_does_not_dispatch_twice(self):
  args=dict(agent_id="axis.agent.data-quality",tenant_id="t1",actor_id="u1",workflow_id="axis.workflow.data-quality",step_id="step-1",idempotency_key="k1",approval_ref="approval-1",tool_input={"asset":"A"})
  self.executor.execute_step(**args);self.executor.execute_step(**args)
  self.assertEqual(len(self.calls),1)
 def test_idempotency_input_conflict_rejected(self):
  args=dict(agent_id="axis.agent.data-quality",tenant_id="t1",actor_id="u1",workflow_id="axis.workflow.data-quality",step_id="step-1",idempotency_key="k1",approval_ref="approval-1",tool_input={"asset":"A"})
  self.executor.execute_step(**args)
  with self.assertRaises(AgentWorkflowDenied):self.executor.execute_step(**{**args,"tool_input":{"asset":"B"}})
if __name__=="__main__":unittest.main()
