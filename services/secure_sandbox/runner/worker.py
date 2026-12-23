"""Child process that loads one package entrypoint under the container boundary."""
from __future__ import annotations
import contextlib, importlib.util, json, os, pathlib, resource, sys

def main():
    root=pathlib.Path(sys.argv[1]).resolve()
    relative=sys.argv[2]
    entry=(root/relative).resolve()
    if not entry.is_relative_to(root) or not entry.is_file():
        raise ValueError("entrypoint escaped package root")
    # Defense in depth; container cgroups remain the authoritative limits.
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    resource.setrlimit(resource.RLIMIT_FSIZE,(1024*1024,1024*1024))
    resource.setrlimit(resource.RLIMIT_NOFILE,(64,64))
    resource.setrlimit(resource.RLIMIT_CPU,(300,300))
    sys.path.insert(0,str(root))
    spec=importlib.util.spec_from_file_location("_axis_skill_entrypoint",entry)
    if spec is None or spec.loader is None: raise ValueError("entrypoint cannot be loaded")
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    function=getattr(module,"run",None)
    if not callable(function): raise ValueError("entrypoint must define run(input_data)")
    payload=json.load(sys.stdin)
    with contextlib.redirect_stdout(sys.stderr):
        result=function(payload)
    if not isinstance(result,dict): raise ValueError("Skill result must be a JSON object")
    sys.stdout.write(json.dumps(result,sort_keys=True,separators=(",",":"),
        ensure_ascii=False,allow_nan=False))
if __name__=="__main__": main()
