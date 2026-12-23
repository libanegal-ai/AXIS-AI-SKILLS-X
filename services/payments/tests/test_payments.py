import hashlib,hmac,json,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from payments import PaymentPolicyError,PaymentSettlementService,balanced_entries,verify_webhook,LedgerEntry
SECRET=b"s"*32
def signed(payload,ts=1000):
 raw=json.dumps(payload,separators=(",",":"),sort_keys=True).encode()
 return raw,"t=%d,v1=%s"%(ts,hmac.new(SECRET,str(ts).encode()+b"."+raw,hashlib.sha256).hexdigest())
class Harness:
 def __init__(self): self.events={}; self.subs={}; self.bundles=[]; self.payouts=[]
 def service(self,eligible=True,balance=10000):
  return PaymentSettlementService(webhook_secrets={"demo":SECRET},event_get=lambda p,e:self.events.get((p,e)),
   commit_event_bundle=self.ce,subscription_get=lambda t,s:self.subs.get((t,s)),commit_subscription_bundle=self.cs,
   publisher_balance=lambda p,c:balance,publisher_eligible=lambda p:eligible,commit_payout_bundle=self.cp)
 def ce(self,e,entries,audit): self.events[(e.provider,e.provider_event_id)]=e; self.bundles.append((entries,audit)); return True
 def cs(self,r,a): self.subs[(r["tenant_id"],r["subscription_id"])]=type("Sub",(),r)(); return True
 def cp(self,p,a): self.payouts.append((p,a)); return True
class Tests(unittest.TestCase):
 def test_valid_signature(self):
  raw,h=signed({"id":"evt1","type":"payment.succeeded","data":{}})
  self.assertEqual(verify_webhook(raw_body=raw,signature_header=h,secret=SECRET,provider="demo",now=1000).provider_event_id,"evt1")
 def test_bad_signature(self):
  raw,_=signed({"id":"evt1","type":"payment.succeeded","data":{}})
  with self.assertRaises(PaymentPolicyError): verify_webhook(raw_body=raw,signature_header="t=1000,v1="+"0"*64,secret=SECRET,provider="demo",now=1000)
 def test_expired_timestamp(self):
  raw,h=signed({"id":"evt1","type":"payment.succeeded","data":{}})
  with self.assertRaises(PaymentPolicyError): verify_webhook(raw_body=raw,signature_header=h,secret=SECRET,provider="demo",now=2000)
 def test_duplicate_signature_fields(self):
  raw,h=signed({"id":"evt1","type":"payment.succeeded","data":{}})
  with self.assertRaises(PaymentPolicyError): verify_webhook(raw_body=raw,signature_header=h+","+h,secret=SECRET,provider="demo",now=1000)
 def test_atomic_payment_journal(self):
  x=Harness(); raw,h=signed({"id":"evt1","type":"payment.succeeded","data":{"tenant_id":"t1","transaction_id":"tx1","amount_minor":2500,"currency":"USD"}})
  x.service().ingest_webhook(provider="demo",raw_body=raw,signature_header=h,now=1000)
  self.assertTrue(balanced_entries(x.bundles[0][0]))
 def test_webhook_idempotency(self):
  x=Harness(); raw,h=signed({"id":"evt1","type":"payment.succeeded","data":{"tenant_id":"t1","transaction_id":"tx1","amount_minor":2500,"currency":"USD"}}); s=x.service()
  s.ingest_webhook(provider="demo",raw_body=raw,signature_header=h,now=1000)
  self.assertFalse(s.ingest_webhook(provider="demo",raw_body=raw,signature_header=h,now=1000)[1]); self.assertEqual(len(x.bundles),1)
 def test_event_id_collision(self):
  x=Harness(); s=x.service(); p={"id":"evt1","type":"payment.succeeded","data":{"tenant_id":"t1","transaction_id":"tx1","amount_minor":10,"currency":"USD"}}
  raw,h=signed(p); s.ingest_webhook(provider="demo",raw_body=raw,signature_header=h,now=1000)
  p["data"]["amount_minor"]=11; raw,h=signed(p)
  with self.assertRaises(PaymentPolicyError): s.ingest_webhook(provider="demo",raw_body=raw,signature_header=h,now=1000)
 def test_unbalanced_journal(self): self.assertFalse(balanced_entries([LedgerEntry("t","x","a","debit",10,"USD","x")]))
 def test_unknown_provider(self):
  with self.assertRaises(PaymentPolicyError): Harness().service().ingest_webhook(provider="bad",raw_body=b"x",signature_header="x",now=1000)
 def test_subscription_update(self):
  r=Harness().service().update_subscription(tenant_id="t1",subscription_id="s1",target="active",provider_event_id="evt1",period_start=10,period_end=20)
  self.assertEqual(r["status"],"active")
 def test_terminal_subscription(self):
  s=Harness().service(); s.update_subscription(tenant_id="t1",subscription_id="s1",target="cancelled",provider_event_id="evt1",period_start=1,period_end=2)
  with self.assertRaises(PaymentPolicyError): s.update_subscription(tenant_id="t1",subscription_id="s1",target="active",provider_event_id="evt2",period_start=2,period_end=3)
 def test_payout_request(self):
  p=Harness().service().request_payout(payout_id="p1",publisher_id="pub1",amount_minor=5000,currency="USD",destination_ref="dest1")
  self.assertEqual(p.status,"requested")
 def test_insufficient_balance(self):
  with self.assertRaises(PaymentPolicyError): Harness().service(balance=1).request_payout(payout_id="p1",publisher_id="pub1",amount_minor=2,currency="USD",destination_ref="dest1")
 def test_ineligible_publisher(self):
  with self.assertRaises(PaymentPolicyError): Harness().service(eligible=False).request_payout(payout_id="p1",publisher_id="pub1",amount_minor=1,currency="USD",destination_ref="dest1")
 def test_integer_money_only(self):
  with self.assertRaises(PaymentPolicyError): Harness().service().request_payout(payout_id="p1",publisher_id="pub1",amount_minor=1.2,currency="USD",destination_ref="dest1")
 def test_body_size_limit(self):
  with self.assertRaises(PaymentPolicyError): verify_webhook(raw_body=b"x"*1000001,signature_header="",secret=SECRET,provider="demo",now=1000)
if __name__=="__main__": unittest.main()
