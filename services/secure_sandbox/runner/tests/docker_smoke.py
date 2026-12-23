import hashlib,io,json,subprocess,zipfile
def make_package():
    manifest={"manifestVersion":"1.0.0","skill":{"id":"axis.smoke","version":"0.1.0"},
        "execution":{"runtime":"python3-stdlib-v1","mode":"request_response",
        "entrypoint":"skill.py","timeoutSeconds":10}}
    b=io.BytesIO()
    with zipfile.ZipFile(b,"w",zipfile.ZIP_DEFLATED) as z:
        z.writestr("manifest.json",json.dumps(manifest))
        z.writestr("skill.py","def run(input_data):\\n    return {'received': input_data.get('value')}\\n")
    return b.getvalue()
def run(*args,**kwargs):
    return subprocess.run(args,check=True,**kwargs)
def main():
    package=make_package()
    payload=b'{"value":"runner-smoke-ok"}'
    open("/tmp/axis-package.zip","wb").write(package)
    open("/tmp/axis-input.json","wb").write(payload)
    cid=run("docker","create","--entrypoint","/bin/sleep","--network","none","--read-only",
        "--user","10001:10001","--cap-drop","ALL","--security-opt","no-new-privileges:true",
        "--pids-limit","128","--memory","256m","--cpus","1",
        "--tmpfs","/workspace:rw,noexec,nosuid,nodev,size=64m,uid=10001,gid=10001",
        "axis-skill-runner:ci","60",stdout=subprocess.PIPE,text=True).stdout.strip()
    try:
        run("docker","start",cid,stdout=subprocess.PIPE)
        run("docker","cp","/tmp/axis-package.zip",cid+":/workspace/package.zip")
        run("docker","cp","/tmp/axis-input.json",cid+":/workspace/input.json")
        logs=run("docker","exec",cid,"/axis/runner","--package","/workspace/package.zip",
            "--input","/workspace/input.json","--skill-id","axis.smoke","--skill-version","0.1.0",
            "--package-sha256",hashlib.sha256(package).hexdigest(),
            "--input-sha256",hashlib.sha256(payload).hexdigest(),
            stdout=subprocess.PIPE,text=True).stdout.strip()
        if json.loads(logs)!={"received":"runner-smoke-ok"}:
            raise SystemExit("runner smoke test failed")
        print("real Docker runner smoke test passed")
    finally:
        subprocess.run(["docker","rm","-f",cid],check=False,stdout=subprocess.DEVNULL)
if __name__=="__main__": main()
