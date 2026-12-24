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

 def test_each_of_sixteen_workflows_enforces_its_own_scope_and_approval(self):
  self.assertEqual(len(WORKFLOWS),16)
  for index,wf in enumerate(WORKFLOWS):
   with self.subTest(agent=wf.agent_id):
    seen=[]
    ex=GovernedAgentExecutor(
     authorize_tool=lambda tenant,actor,agent,scope: seen.append(("scope",agent,scope)) or True,
     approval_check=lambda tenant,actor,agent,workflow,step,approval,digest: seen.append(("approval",agent,workflow,step,approval,digest)) or True,
     dispatch_tool=lambda scope,tenant,actor,payload: {"scope":scope,"accepted":True},
     idempotency_get=lambda *args:None,
     commit_result_audit=lambda record: seen.append(("audit",record["agent_id"])) or True)
    step=wf.steps[0]
    result=ex.execute_step(agent_id=wf.agent_id,tenant_id="tenant-"+str(index),actor_id="actor-"+str(index),
     workflow_id=wf.workflow_id,step_id=step.step_id,idempotency_key="workflow-"+str(index),
     approval_ref="approval-"+str(index),tool_input={"case":index})
    self.assertTrue(result["result"]["accepted"])
    self.assertEqual(seen[0],("scope",wf.agent_id,step.tool_scope))
    self.assertEqual(seen[1][0],"approval")
    self.assertEqual(seen[1][1],wf.agent_id)
    self.assertEqual(seen[2],("audit",wf.agent_id))
if __name__=="__main__":unittest.main()
