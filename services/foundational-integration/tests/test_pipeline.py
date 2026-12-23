import unittest
from src.pipeline import ALLOWED_SKILLS, run_pipeline
S1 = "axis.foundational.mobility-data-interpretation"
S2 = "axis.foundational.universal-asset-identity"
S3 = "axis.foundational.explainable-mobility-decision-support"

class PipelineTests(unittest.TestCase):
    def test_runs_registered_handlers_in_order(self):
        calls=[]
        handlers={S1:lambda d:calls.append("one") or {"v":d["v"]},S2:lambda d:calls.append("two") or {"ok":True}}
        result=run_pipeline([{"step_id":"a","skill_id":S1,"input":{"v":2}},{"step_id":"b","skill_id":S2,"depends_on":["a"],"input":{}}],handlers)
        self.assertEqual(calls,["one","two"]); self.assertEqual(result["status"],"completed")
    def test_rejects_unregistered_skill(self):
        with self.assertRaises(ValueError): run_pipeline([{"step_id":"x","skill_id":"unknown","input":{}}],{})
    def test_rejects_duplicate_step_ids(self):
        with self.assertRaises(ValueError): run_pipeline([{"step_id":"x","skill_id":S1,"input":{}},{"step_id":"x","skill_id":S2,"input":{}}],{S1:lambda x:{},S2:lambda x:{}})
    def test_rejects_forward_dependency(self):
        with self.assertRaises(ValueError): run_pipeline([{"step_id":"a","skill_id":S1,"depends_on":["b"],"input":{}},{"step_id":"b","skill_id":S2,"input":{}}],{S1:lambda x:{},S2:lambda x:{}})
    def test_failed_dependency_skips_downstream(self):
        result=run_pipeline([{"step_id":"a","skill_id":S1,"input":{}},{"step_id":"b","skill_id":S2,"depends_on":["a"],"input":{}}],{S1:lambda x:(_ for _ in ()).throw(RuntimeError("private")),S2:lambda x:{}})
        self.assertEqual(result["steps"][1]["status"],"skipped"); self.assertNotIn("private",str(result))
    def test_missing_handler_reported(self):
        result=run_pipeline([{"step_id":"a","skill_id":S1,"input":{}}],{})
        self.assertEqual(result["steps"][0]["error_type"],"HandlerUnavailable")
    def test_human_review_propagates(self):
        result=run_pipeline([{"step_id":"a","skill_id":S3,"input":{}}],{S3:lambda x:{"human_review_required":True}})
        self.assertTrue(result["human_review_required"])
    def test_all_ten_skills_registered(self): self.assertEqual(len(ALLOWED_SKILLS),10)
    def test_non_mapping_output_fails(self):
        result=run_pipeline([{"step_id":"a","skill_id":S1,"input":{}}],{S1:lambda x:"bad"})
        self.assertEqual(result["steps"][0]["error_type"],"TypeError")
    def test_empty_pipeline_rejected(self):
        with self.assertRaises(ValueError): run_pipeline([], {})

if __name__ == "__main__": unittest.main()
