import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from service import BatteryEnergyService
class Context:
 tenant_id="tenant"; actor_id="actor"; request_id="req"
class Result:
 output_state="HUMAN_REVIEW_REQUIRED"; payload={"assessment":"example"}
 evidence_refs=("ev-1",)
class Orchestrator:
 def execute(self,**kwargs): self.kwargs=kwargs; return Result()
class Repository:
 def skill_run_record(self,*args,**kwargs): self.record=(args,kwargs)
class Tests(unittest.TestCase):
 def test_execute_persists_result_and_returns_review_state(self):
  o=Orchestrator(); r=Repository(); svc=BatteryEnergyService(orchestrator=o,repository=r)
  out=svc.execute(context=Context(),skill_id="AX-BAT-04",asset_ref="asset-1",input_data={"skill_payload":{}},evidence_refs=("ev-1",))
  self.assertEqual(out["skill_id"],"AX-BAT-04")
  self.assertEqual(out["verification_state"],"not_verified")
  self.assertTrue(out["human_review_required"])
  self.assertEqual(r.record[1]["result_payload"],{"assessment":"example"})
  self.assertEqual(r.record[1]["evidence_refs"],["ev-1"])
  self.assertEqual(r.record[1]["request_id"],"req")
if __name__=="__main__": unittest.main()
