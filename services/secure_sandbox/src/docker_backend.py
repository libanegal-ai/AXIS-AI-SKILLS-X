"""Docker SDK adapter for AXIS test-only sandbox execution.

Requires a trusted, digest-pinned runner image and a separately hardened Docker
daemon. This module deliberately has no Docker package dependency; a compatible
Docker SDK client is injected by the host.
"""
from __future__ import annotations
import io, json, re, tarfile, time, uuid
from typing import Any, Mapping

class DockerBackendError(RuntimeError):
    pass

_DIGEST_IMAGE = re.compile(r"^[^\s@]+@sha256:[a-f0-9]{64}$")
_LABEL_PREFIX = "io.axis.sandbox."

def _json_bytes(value: Any) -> bytes:
    try:
        return json.dumps(value,sort_keys=True,separators=(",",":"),
            ensure_ascii=False,allow_nan=False).encode("utf-8")
    except (TypeError,ValueError):
        raise DockerBackendError("runner input must be finite JSON") from None

def _archive(package: bytes, payload: bytes) -> bytes:
    stream=io.BytesIO()
    with tarfile.open(fileobj=stream,mode="w") as archive:
        for name,data in (("package.zip",package),("input.json",payload)):
            info=tarfile.TarInfo(name)
            info.size=len(data); info.mode=0o400; info.uid=10001; info.gid=10001
            info.mtime=0
            archive.addfile(info,io.BytesIO(data))
    return stream.getvalue()

class DockerSandboxBackend:
    """Runs only a trusted runner image; Skills are interpreted inside it.

    The runner contract is: read /workspace/package.zip and /workspace/input.json,
    execute the validated package according to its manifest, and write exactly
    one finite JSON object to stdout. The image must be pinned by digest.
    """
    def __init__(self, *, docker_client: Any, runner_image: str,
                 runner_path: str = "/axis/runner", uid: int = 10001,
                 gid: int = 10001, cpu_limit: float = 1.0,
                 pids_limit: int = 128, workspace_mb: int = 64,
                 max_output_bytes: int = 1_048_576, execution_recorder: Any = None):
        if not callable(getattr(getattr(docker_client,"containers",None),"create",None)):
            raise TypeError("Docker SDK compatible client is required")
        if not isinstance(runner_image,str) or not _DIGEST_IMAGE.fullmatch(runner_image):
            raise ValueError("runner_image must be pinned by sha256 digest")
        if not isinstance(runner_path,str) or not runner_path.startswith("/") or ".." in runner_path.split("/"):
            raise ValueError("runner_path must be an absolute trusted path")
        if any(isinstance(v,bool) or not isinstance(v,int) or v<1 for v in (uid,gid,pids_limit,workspace_mb,max_output_bytes)):
            raise ValueError("numeric sandbox limits must be positive integers")
        if not isinstance(cpu_limit,(int,float)) or isinstance(cpu_limit,bool) or not 0.1<=cpu_limit<=4:
            raise ValueError("cpu_limit must be between 0.1 and 4 CPUs")
        if max_output_bytes>1_048_576 or workspace_mb>256:
            raise ValueError("configured limits exceed AXIS hard maximum")
        self.client=docker_client; self.image=runner_image; self.runner=runner_path
        self.uid,self.gid=uid,gid; self.cpu_limit=cpu_limit
        self.pids_limit,self.workspace_mb=pids_limit,workspace_mb
        self.max_output_bytes=max_output_bytes
        if execution_recorder is not None and any(not callable(getattr(execution_recorder,n,None)) for n in ("record_created","record_result")):
            raise TypeError("execution_recorder must provide record_created and record_result")
        self.recorder=execution_recorder

    def _labels(self,spec):
        return {_LABEL_PREFIX+"tenant":spec.tenant_id,
            _LABEL_PREFIX+"idempotency":spec.idempotency_key,
            _LABEL_PREFIX+"job":getattr(spec,"job_id",spec.idempotency_key),
            _LABEL_PREFIX+"skill":spec.skill_id,
            _LABEL_PREFIX+"version":spec.skill_version,
            _LABEL_PREFIX+"input-sha256":spec.input_sha256,
            _LABEL_PREFIX+"package-sha256":spec.package_sha256}

    def run(self,spec):
        container=None; execution_id=None; cleanup=False; status="failed"; output=None; preserve_container=False
        labels=self._labels(spec)
        payload=_json_bytes(dict(spec.input_payload))
        if len(payload)>1_048_576 or len(spec.package_bytes)>50*1024*1024:
            raise DockerBackendError("package or input exceeds broker limits")
        started=time.monotonic()
        try:
            container=self.client.containers.create(
                image=self.image,
                command=[self.runner,"--package","/workspace/package.zip",
                    "--input","/workspace/input.json","--skill-id",spec.skill_id,
                    "--skill-version",spec.skill_version,
                    "--package-sha256",spec.package_sha256,
                    "--input-sha256",spec.input_sha256],
                detach=True,name="axis-"+__import__("hashlib").sha256((spec.tenant_id+":"+spec.idempotency_key).encode()).hexdigest()[:32],
                labels=labels,user=f"{self.uid}:{self.gid}",
                network_disabled=True,read_only=True,privileged=False,
                cap_drop=["ALL"],security_opt=["no-new-privileges:true"],
                pids_limit=self.pids_limit,mem_limit=f"{spec.memory_mb}m",
                nano_cpus=int(self.cpu_limit*1_000_000_000),
                tmpfs={"/workspace":f"rw,noexec,nosuid,nodev,size={self.workspace_mb}m,uid={self.uid},gid={self.gid}"},
                stdin_open=False,tty=False,environment={})
            execution_id=str(container.id)
            if not execution_id:
                raise DockerBackendError("Docker did not return container ID")
            if self.recorder is not None:
                self.recorder.record_created(execution_id=execution_id,labels=labels)
            if container.put_archive("/workspace",_archive(spec.package_bytes,payload)) is not True:
                raise DockerBackendError("Docker rejected workspace archive")
            container.start()
            remaining=max(1,int(spec.timeout_seconds-(time.monotonic()-started)))
            try:
                wait_result=container.wait(timeout=remaining)
            except Exception:
                try: container.kill()
                except Exception: pass
                try: container.wait(timeout=10)
                except Exception: pass
                status="timed_out"
                if self.recorder is not None:
                    self.recorder.record_result(status="cleanup_pending",output=None,cleanup_confirmed=False)
                cleanup=self._remove(container)
                if self.recorder is not None and cleanup:
                    self.recorder.record_result(status=status,output=None,cleanup_confirmed=True)
                elif not cleanup:
                    status="cleanup_pending"
                return {"status":status,"execution_id":execution_id,"output":None,
                    "cleanup_confirmed":cleanup,"isolation_profile":"container_or_vm"}
            exit_code=wait_result.get("StatusCode") if isinstance(wait_result,Mapping) else None
            logs=container.logs(stdout=True,stderr=False)
            if not isinstance(logs,(bytes,bytearray)) or len(logs)>self.max_output_bytes:
                raise DockerBackendError("runner output is invalid or exceeds limit")
            if exit_code==0:
                try: output=json.loads(bytes(logs).decode("utf-8"))
                except (UnicodeDecodeError,json.JSONDecodeError):
                    raise DockerBackendError("runner stdout must contain one JSON value") from None
                if not isinstance(output,dict):
                    raise DockerBackendError("runner output must be a JSON object")
                status="succeeded"
            else:
                status="failed"
        except Exception as exc:
            status="failed"
            output={"error":"runner_failed","error_type":type(exc).__name__}
        finally:
            if container is not None and not cleanup and not preserve_container:
                try:
                    if self.recorder is not None and status in {"succeeded","failed"}:
                        # Persist the bounded result before deleting the only
                        # remaining execution artefact.
                        self.recorder.record_result(status="cleanup_pending",output=output,cleanup_confirmed=False)
                    cleanup=self._remove(container)
                    if self.recorder is not None and cleanup and status in {"succeeded","failed"}:
                        self.recorder.record_result(status=status,output=output,cleanup_confirmed=True)
                    elif not cleanup and status in {"succeeded","failed"}:
                        status="cleanup_pending"
                except Exception:
                    # Keep the stopped container available for trusted
                    # reconciliation if durable result persistence fails.
                    preserve_container=True
                    cleanup=False
        return {"status":status,"execution_id":execution_id or "unavailable",
            "output":output if status=="succeeded" else None,
            "cleanup_confirmed":cleanup,"isolation_profile":"container_or_vm"}

    @staticmethod
    def _remove(container):
        try:
            container.remove(force=True,v=True)
            return True
        except Exception:
            return False

    def lookup(self, *, tenant_id: str, idempotency_key: str,
               execution_id: str | None = None):
        """Read-only lookup; never starts or restarts a container."""
        filters={"label":[_LABEL_PREFIX+"tenant="+tenant_id,
            _LABEL_PREFIX+"idempotency="+idempotency_key]}
        matches=self.client.containers.list(all=True,filters=filters)
        if not matches:
            return {"status":"not_found","execution_id":execution_id}
        if len(matches)!=1:
            return {"status":"unknown","execution_id":execution_id}
        item=matches[0]
        if execution_id and str(item.id)!=execution_id:
            return {"status":"unknown","execution_id":str(item.id)}
        item.reload()
        state=getattr(item,"attrs",{}).get("State",{})
        if state.get("Running"):
            return {"status":"running","execution_id":str(item.id)}
        exit_code=state.get("ExitCode")
        if exit_code is None:
            return {"status":"unknown","execution_id":str(item.id)}
        # A stopped container is still the only recoverable result source until
        # an independent durable ledger has persisted its bounded output. Never
        # delete it from lookup: reconciliation must remain unresolved here.
        if exit_code==0:
            try:
                raw=item.logs(stdout=True,stderr=False)
                output=json.loads(raw.decode("utf-8"))
                if not isinstance(output,dict) or len(_json_bytes(output))>self.max_output_bytes:
                    raise ValueError()
            except Exception:
                return {"status":"unknown","execution_id":str(item.id)}
            return {"status":"cleanup_pending","execution_id":str(item.id),
                "output":output,"cleanup_confirmed":False,
                "isolation_profile":"container_or_vm"}
        return {"status":"cleanup_pending","execution_id":str(item.id),"output":None,
            "cleanup_confirmed":False,"isolation_profile":"container_or_vm"}
