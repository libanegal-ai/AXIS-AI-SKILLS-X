import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from telemetry import TraceContext,MetricsRegistry,ExecutionTelemetry
class TelemetryTests(unittest.TestCase):
 def test_traceparent_roundtrip(self):
  x=TraceContext("1234567890abcdef1234567890abcdef","1234567890abcdef",True); self.assertEqual(TraceContext.parse(x.traceparent()),x)
 def test_reject_zero_trace_id(self):
  with self.assertRaises(ValueError): TraceContext("0"*32,"1234567890abcdef")
 def test_reject_malformed_traceparent(self):
  with self.assertRaises(ValueError): TraceContext.parse("bad")
 def test_counter_and_duration_export(self):
  t=ExecutionTelemetry(); t.record("execute","success",0.25,environment="ci"); out=t.registry.render_prometheus()
  self.assertIn("axis_execution_operations_total",out); self.assertIn("axis_execution_duration_seconds_count",out)
 def test_reject_tenant_label(self):
  with self.assertRaises(ValueError): MetricsRegistry().inc("axis_jobs_total",labels={"tenant_id":"tenant-a"})
 def test_reject_unbounded_label_value(self):
  with self.assertRaises(ValueError): MetricsRegistry().inc("axis_jobs_total",labels={"operation":"contains space"})
 def test_reject_invalid_outcome(self):
  with self.assertRaises(ValueError): ExecutionTelemetry().record("execute","maybe",0.1)
 def test_counter_positive_only(self):
  with self.assertRaises(ValueError): MetricsRegistry().inc("axis_jobs_total",value=0)
 def test_observation_nonnegative(self):
  with self.assertRaises(ValueError): MetricsRegistry().observe("latency",-1)
if __name__=="__main__": unittest.main()
