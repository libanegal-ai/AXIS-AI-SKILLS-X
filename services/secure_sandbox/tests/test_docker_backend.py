import unittest
from types import SimpleNamespace
from docker_backend import DockerSandboxBackend

IMAGE="registry.example/axis/runner@sha256:"+"a"*64
class FakeContainer:
    id="container-123"
    def __init__(self,exit_code=0,logs=b'{"ok":true}',fail_remove=False):
        self.exit_code=exit_code; self.output=logs; self.fail_remove=fail_remove
        self.created=None; self.started=False; self.removed=False
    def put_archive(self,path,data): self.archive=(path,data); return True
    def start(self): self.started=True
    def wait(self,timeout): return {"StatusCode":self.exit_code}
    def logs(self,**kwargs): return self.output
    def remove(self,**kwargs):
        if self.fail_remove: raise RuntimeError()
        self.removed=True
    def kill(self): self.killed=True
    def reload(self): pass
class Containers:
    def __init__(self,c): self.c=c; self.kw=None
    def create(self,**kw): self.kw=kw; self.c.created=kw; return self.c
    def list(self,**kw): return [self.c]
class DockerBackendTests(unittest.TestCase):
    def setUp(self):
        self.c=FakeContainer()
        self.containers=Containers(self.c)
        self.backend=DockerSandboxBackend(docker_client=SimpleNamespace(containers=self.containers),
            runner_image=IMAGE)
        self.spec=SimpleNamespace(tenant_id="tenant-1",idempotency_key="request-0001",
            skill_id="axis.test",skill_version="0.1.0",input_sha256="b"*64,
            package_sha256="c"*64,input_payload={"x":1},package_bytes=b"zip",
            timeout_seconds=10,memory_mb=128)
    def test_restrictive_container_configuration(self):
        result=self.backend.run(self.spec); kw=self.containers.kw
        self.assertEqual(result["status"],"succeeded")
        self.assertTrue(kw["network_disabled"]); self.assertTrue(kw["read_only"])
        self.assertFalse(kw["privileged"]); self.assertEqual(kw["cap_drop"],["ALL"])
        self.assertEqual(kw["user"],"10001:10001"); self.assertEqual(kw["environment"],{})
        self.assertIn("--skill-id",kw["command"])
        self.assertIn("--package-sha256",kw["command"])
        self.assertIn("--input-sha256",kw["command"])
        self.assertTrue(self.c.removed)
    def test_requires_digest_pinned_image(self):
        with self.assertRaises(ValueError):
            DockerSandboxBackend(docker_client=SimpleNamespace(containers=self.containers),
                runner_image="latest")
    def test_timeout_kills_and_cleans_container(self):
        class TimedOut(FakeContainer):
            def wait(self,timeout):
                if not getattr(self,"after_kill",False): raise TimeoutError()
                return {"StatusCode":-9}
            def kill(self): self.after_kill=True
        self.c=TimedOut()
        self.containers=Containers(self.c)
        self.backend=DockerSandboxBackend(docker_client=SimpleNamespace(containers=self.containers),
            runner_image=IMAGE)
        result=self.backend.run(self.spec)
        self.assertEqual(result["status"],"timed_out")
        self.assertTrue(result["cleanup_confirmed"])
        self.assertTrue(self.c.removed)
    def test_failed_runner_is_failed(self):
        self.c.exit_code=9
        self.assertEqual(self.backend.run(self.spec)["status"],"failed")
    def test_cleanup_failure_is_not_claimed(self):
        self.c.fail_remove=True
        self.assertFalse(self.backend.run(self.spec)["cleanup_confirmed"])
    def test_lookup_is_read_only_and_detects_running(self):
        self.c.attrs={"State":{"Running":True}}
        self.assertEqual(self.backend.lookup(tenant_id="tenant-1",
            idempotency_key="request-0001")["status"],"running")
    def test_lookup_preserves_stopped_container_until_durable_result_capture(self):
        self.c.attrs={"State":{"Running":False,"ExitCode":0}}
        result=self.backend.lookup(tenant_id="tenant-1",idempotency_key="request-0001")
        self.assertEqual(result["status"],"cleanup_pending")
        self.assertFalse(result["cleanup_confirmed"])
        self.assertFalse(self.c.removed)
        self.assertEqual(result["output"],{"ok":True})

    def test_result_is_persisted_before_container_removal(self):
        events=[]
        class Recorder:
            def record_created(self,**kwargs): events.append(("created",kwargs["execution_id"]))
            def record_result(self,**kwargs):
                events.append((kwargs["status"],kwargs["cleanup_confirmed"],kwargs["output"]))
        backend=DockerSandboxBackend(docker_client=SimpleNamespace(containers=self.containers),
            runner_image=IMAGE,execution_recorder=Recorder())
        result=backend.run(self.spec)
        self.assertEqual(result["status"],"succeeded")
        self.assertEqual(events[0],("created","container-123"))
        self.assertEqual(events[1][0],"cleanup_pending")
        self.assertFalse(events[1][1])
        self.assertEqual(events[2][0],"succeeded")
        self.assertTrue(events[2][1])
        self.assertTrue(self.c.removed)
    def test_result_persistence_failure_preserves_container(self):
        class Recorder:
            def record_created(self,**kwargs): pass
            def record_result(self,**kwargs): raise RuntimeError("ledger unavailable")
        backend=DockerSandboxBackend(docker_client=SimpleNamespace(containers=self.containers),
            runner_image=IMAGE,execution_recorder=Recorder())
        result=backend.run(self.spec)
        self.assertFalse(result["cleanup_confirmed"])
        self.assertFalse(self.c.removed)
        self.assertEqual(result["status"],"succeeded")

    def test_network_disabled_and_no_mounts(self):
        self.backend.run(self.spec); kw=self.containers.kw
        self.assertEqual(kw["network_disabled"],True)
        self.assertNotIn("volumes",kw)
if __name__=="__main__": unittest.main()
