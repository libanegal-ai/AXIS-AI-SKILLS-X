import json,unittest
from pathlib import Path
SCHEMA_DIR=Path(__file__).resolve().parents[1]/"schemas"
EXPECTED={
 "envelope.schema.json":{"message_id","tenant_id","domain","payload","payload_sha256"},
 "capability.schema.json":{"provider_id","profile_id","profile_version","domains","operations","required_scope"},
 "invocation.schema.json":{"job_id","tenant_id","actor_id","provider_id","operation","idempotency_key","payload","approval_ref"},
 "job.schema.json":{"job_id","tenant_id","actor_id","provider_id","operation","status","input_sha256"},
 "event.schema.json":{"event_id","event_type","job_id","tenant_id","actor_id","occurred_at"},
 "result.schema.json":{"job_id","status","result","evidence_refs"},
 "error.schema.json":{"job_id","error_code","message","retryable"}}
class ProtocolSchemaTests(unittest.TestCase):
 def test_all_protocol_schemas_parse_and_are_closed_objects(self):
  for name,required in EXPECTED.items():
   with self.subTest(schema=name):
    schema=json.loads((SCHEMA_DIR/name).read_text(encoding="utf-8"))
    self.assertEqual(schema["type"],"object")
    self.assertFalse(schema["additionalProperties"])
    self.assertTrue(required.issubset(set(schema["required"])))
    self.assertTrue(required.issubset(set(schema["properties"])))
 def test_all_seven_contract_schemas_exist(self):
  self.assertEqual(len(list(SCHEMA_DIR.glob("*.schema.json"))),7)
if __name__=="__main__":unittest.main()
