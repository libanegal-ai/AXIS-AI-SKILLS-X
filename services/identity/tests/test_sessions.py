import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"services"/"secure-runtime"/"src"))
sys.path.insert(0,str(ROOT/"services"/"identity"/"src"))
from sessions import create_session,authenticate_session,revoke_session,revoke_all_account_sessions
from security import PolicyDenied
class SessionTests(unittest.TestCase):
 def setUp(self):
  self.rows={}; self.account_versions={"acct-a":3}
  def insert(row):
   stored=dict(row,id="sess-1",revoked_at=None,status="active"); self.rows[stored["token_hash"]]=stored; return {"id":"sess-1"}
  self.insert=insert
  self.token,self.record=create_session(account_id="acct-a",tenant_id="tenant-a",credential_version=3,expires_at=2000,insert_session=insert,now=1000)
 def auth(self,token=None,now=1100):
  return authenticate_session(token=token or self.token,lookup_by_hash=self.rows.get,account_version_lookup=self.account_versions.get,now=now)
 def test_token_is_stored_only_as_hash(self):
  self.assertNotIn(self.token,str(self.rows)); self.assertEqual(len(next(iter(self.rows))),64)
 def test_authenticate_active_session(self):
  p=self.auth(); self.assertEqual((p.account_id,p.tenant_id,p.credential_version),("acct-a","tenant-a",3))
 def test_global_credential_change_invalidates_all_tenant_sessions(self):
  self.account_versions["acct-a"]=4
  with self.assertRaises(PolicyDenied): self.auth()
 def test_revoked_session_denied(self):
  next(iter(self.rows.values()))["revoked_at"]=1200
  with self.assertRaises(PolicyDenied): self.auth()
 def test_expired_session_denied(self):
  with self.assertRaises(PolicyDenied): self.auth(now=2000)
 def test_unknown_token_denied(self):
  with self.assertRaises(PolicyDenied): self.auth(token="x"*48)
 def test_invalid_expiry_denied(self):
  with self.assertRaises(PolicyDenied):
   create_session(account_id="acct-a",tenant_id=None,credential_version=3,expires_at=1000,insert_session=self.insert,now=1000)
 def test_storage_failure_denied(self):
  with self.assertRaises(PolicyDenied):
   create_session(account_id="acct-a",tenant_id=None,credential_version=3,expires_at=2000,insert_session=lambda r:{},now=1000)
 def test_revoke_one_is_account_scoped(self):
  calls=[]
  self.assertTrue(revoke_session(session_id="sess-1",account_id="acct-a",revoke_one=lambda *x:calls.append(x) or True))
  self.assertEqual(calls[0],("sess-1","acct-a","user_logout"))
 def test_global_revoke_callback(self):
  calls=[]
  self.assertEqual(revoke_all_account_sessions(account_id="acct-a",revoke_all=lambda *x:calls.append(x) or 2),2)
  self.assertEqual(calls,[("acct-a","global_credential_reset")])
 def test_bad_global_revoke_result_fails_closed(self):
  with self.assertRaises(PolicyDenied): revoke_all_account_sessions(account_id="acct-a",revoke_all=lambda *x:-1)
if __name__=="__main__": unittest.main()
