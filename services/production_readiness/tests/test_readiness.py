import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from readiness import ReadinessProbe,REQUIRED_DEPENDENCIES
class ReadinessTests(unittest.TestCase):
 def test_all_dependencies_required(self):
  with self.assertRaises(ValueError):ReadinessProbe(checks={"database":lambda:True})
 def test_all_true_is_ready(self):
  p=ReadinessProbe(checks={k:(lambda:True) for k in REQUIRED_DEPENDENCIES})
  self.assertTrue(p());self.assertTrue(p.details()["ready"])
 def test_one_failed_dependency_blocks_ready(self):
  p=ReadinessProbe(checks={k:(lambda k=k:k!="kms_hsm") for k in REQUIRED_DEPENDENCIES})
  self.assertFalse(p());self.assertFalse(p.details()["dependencies"]["kms_hsm"])
 def test_dependency_exception_fails_closed(self):
  def fail():raise RuntimeError("down")
  p=ReadinessProbe(checks={k:(fail if k=="database" else lambda:True) for k in REQUIRED_DEPENDENCIES})
  self.assertFalse(p())
if __name__=="__main__":unittest.main()
