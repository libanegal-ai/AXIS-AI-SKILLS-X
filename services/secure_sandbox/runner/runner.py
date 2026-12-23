#!/usr/bin/env python3
"""AXIS runner protocol v0.1.0. Emits one JSON object on success, nothing else."""
from __future__ import annotations
import argparse, hashlib, json, os, pathlib, re, shutil, stat, subprocess, sys, zipfile

MAX_ARCHIVE=50*1024*1024
MAX_UNPACKED=100*1024*1024
MAX_FILES=500
MAX_RATIO=100
MAX_OUTPUT=1024*1024
RUNTIME="python3-stdlib-v1"

class RunnerError(Exception): pass

def safe_name(name: str) -> bool:
    if not name or "\\" in name or any(ord(ch)<32 for ch in name) or name.startswith("/") or re.match(r"^[A-Za-z]:",name):
        return False
    candidate=name[:-1] if name.endswith("/") else name
    if not candidate: return False
    parts=candidate.split("/")
    return all(part not in ("",".","..") for part in parts)

def extract_package(package: pathlib.Path, target: pathlib.Path, expected_skill_id: str, expected_skill_version: str) -> dict:
    if not package.is_file() or package.stat().st_size<=0 or package.stat().st_size>MAX_ARCHIVE:
        raise RunnerError("package size invalid")
    try: archive=zipfile.ZipFile(package,"r")
    except (OSError,zipfile.BadZipFile): raise RunnerError("invalid ZIP package") from None
    with archive:
        entries=archive.infolist()
        if not entries or len(entries)>MAX_FILES: raise RunnerError("package file count invalid")
        names=set(); total=0; manifest_bytes=None
        for info in entries:
            name=info.filename
            if not safe_name(name) or name in names: raise RunnerError("unsafe or duplicate package path")
            names.add(name)
            if info.flag_bits & 1: raise RunnerError("encrypted package entries are prohibited")
            mode=(info.external_attr>>16)&0xffff
            if stat.S_ISLNK(mode): raise RunnerError("symbolic links are prohibited")
            file_type=stat.S_IFMT(mode)
            if file_type not in (0,stat.S_IFREG,stat.S_IFDIR):
                raise RunnerError("non-regular package entries are prohibited")
            if info.is_dir(): continue
            total+=info.file_size
            if total>MAX_UNPACKED: raise RunnerError("unpacked package exceeds limit")
            if info.file_size and (info.compress_size==0 or info.file_size>info.compress_size*MAX_RATIO):
                raise RunnerError("package compression ratio invalid")
            if name=="manifest.json":
                manifest_bytes=archive.read(info)
        if manifest_bytes is None: raise RunnerError("root manifest.json is required")
        try: manifest=json.loads(manifest_bytes.decode("utf-8"))
        except (UnicodeDecodeError,json.JSONDecodeError): raise RunnerError("manifest is not valid UTF-8 JSON") from None
        if not isinstance(manifest,dict): raise RunnerError("manifest must be a JSON object")
        skill=manifest.get("skill")
        if not isinstance(skill,dict) or skill.get("id")!=expected_skill_id or skill.get("version")!=expected_skill_version:
            raise RunnerError("package Skill identity does not match the authorised request")
        execution=manifest.get("execution")
        if not isinstance(execution,dict) or execution.get("runtime")!=RUNTIME:
            raise RunnerError("unsupported Skill runtime")
        if execution.get("mode")!="request_response": raise RunnerError("unsupported execution mode")
        entrypoint=execution.get("entrypoint")
        if not isinstance(entrypoint,str) or not safe_name(entrypoint) or not entrypoint.endswith(".py"):
            raise RunnerError("entrypoint must be a safe relative Python file path")
        # Extract only regular files; never use ZipFile.extract/extractall.
        for info in entries:
            if info.is_dir(): continue
            destination=target.joinpath(*info.filename.split("/"))
            destination.parent.mkdir(parents=True,exist_ok=True)
            if not destination.resolve().is_relative_to(target.resolve()):
                raise RunnerError("package path escaped workspace")
            flags=os.O_WRONLY|os.O_CREAT|os.O_EXCL
            if hasattr(os,"O_NOFOLLOW"): flags|=os.O_NOFOLLOW
            fd=os.open(destination,flags,0o400)
            try:
                with os.fdopen(fd,"wb") as out, archive.open(info,"r") as src:
                    shutil.copyfileobj(src,out,length=1024*1024)
            except Exception:
                try: destination.unlink()
                except OSError: pass
                raise
        if not target.joinpath(*entrypoint.split("/")).is_file():
            raise RunnerError("declared entrypoint file is missing")
        return manifest

def main(argv=None) -> int:
    parser=argparse.ArgumentParser()
    parser.add_argument("--package",required=True)
    parser.add_argument("--input",required=True)
    parser.add_argument("--skill-id",required=True)
    parser.add_argument("--skill-version",required=True)
    parser.add_argument("--package-sha256",required=True)
    parser.add_argument("--input-sha256",required=True)
    args=parser.parse_args(argv)
    try:
        if not re.fullmatch(r"[a-f0-9]{64}",args.package_sha256) or not re.fullmatch(r"[a-f0-9]{64}",args.input_sha256):
            raise RunnerError("expected SHA-256 digest is invalid")
        package=pathlib.Path(args.package); input_path=pathlib.Path(args.input)
        package_bytes=package.read_bytes()
        input_bytes=input_path.read_bytes()
        if hashlib.sha256(package_bytes).hexdigest()!=args.package_sha256:
            raise RunnerError("staged package digest does not match authorised package")
        if hashlib.sha256(input_bytes).hexdigest()!=args.input_sha256:
            raise RunnerError("staged input digest does not match authorised input")
        payload=json.loads(input_bytes.decode("utf-8"))
        if not isinstance(payload,dict): raise RunnerError("input must be a JSON object")
        workspace=pathlib.Path("/workspace/skill")
        workspace.mkdir(mode=0o700,parents=True,exist_ok=False)
        manifest=extract_package(package,workspace,args.skill_id,args.skill_version)
        entrypoint=manifest["execution"]["entrypoint"]
        worker=pathlib.Path("/opt/axis/worker.py")
        timeout_value=manifest["execution"].get("timeoutSeconds",30)
        if isinstance(timeout_value,bool) or not isinstance(timeout_value,int) or not 1<=timeout_value<=300:
            raise RunnerError("manifest timeout is outside runner limits")
        timeout=timeout_value
        command=[sys.executable,"-I","-S",str(worker),str(workspace),entrypoint]
        env={"PATH":"/usr/local/bin:/usr/bin:/bin","PYTHONIOENCODING":"utf-8",
             "PYTHONDONTWRITEBYTECODE":"1"}
        result=subprocess.run(command,input=json.dumps(payload,separators=(",",":"),allow_nan=False),
            text=True,encoding="utf-8",stdout=subprocess.PIPE,stderr=subprocess.PIPE,
            timeout=timeout,cwd=str(workspace),env=env,check=False)
        if result.returncode!=0: raise RunnerError("Skill worker failed")
        raw=result.stdout.encode("utf-8")
        if len(raw)>MAX_OUTPUT: raise RunnerError("Skill output exceeds limit")
        output=json.loads(result.stdout)
        if not isinstance(output,dict): raise RunnerError("Skill output must be a JSON object")
        encoded=json.dumps(output,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)
        if len(encoded.encode("utf-8"))>MAX_OUTPUT: raise RunnerError("Skill output exceeds limit")
        sys.stdout.write(encoded)
        return 0
    except (RunnerError,ValueError,TypeError,OSError,subprocess.TimeoutExpired,
            json.JSONDecodeError,zipfile.BadZipFile) as exc:
        # Do not leak Skill input, environment, or exception content to stdout.
        print("AXIS runner rejected execution: "+type(exc).__name__,file=sys.stderr)
        return 2

if __name__=="__main__": raise SystemExit(main())
