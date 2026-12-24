import sys,unittest
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"services"/"secure-runtime"/"src"))
sys.path.insert(0,str(ROOT/"services"/"identity"/"src"))
from request_actor_context import RequestActorContext
from security import PolicyDenied
A="123e4567-e89b-42d3-a456-426614174001"
B="123e4567-e89b-42d3-a456-426614174002"
class RequestActorContextTests(unittest.TestCase):
 def test_actor_is_scoped_and_cleared(self):
  ctx=RequestActorContext()
  with ctx.bind(A):self.assertEqual(ctx.current_actor_id(),A)
  with self.assertRaises(PolicyDenied):ctx.current_actor_id()
 def test_nested_binding_restores_parent(self):
  ctx=RequestActorContext()
  with ctx.bind(A):
   with ctx.bind(B):self.assertEqual(ctx.current_actor_id(),B)
   self.assertEqual(ctx.current_actor_id(),A)
 def test_invalid_actor_rejected(self):
  with self.assertRaises(PolicyDenied):
   with RequestActorContext().bind("not-a-uuid"):pass
 def test_parallel_contexts_do_not_leak(self):
  ctx=RequestActorContext()
  def read(actor):
   with ctx.bind(actor):return ctx.current_actor_id()
  with ThreadPoolExecutor(max_workers=2) as pool:
   self.assertEqual(set(pool.map(read,[A,B])),{A,B})
if __name__=="__main__":unittest.main()
