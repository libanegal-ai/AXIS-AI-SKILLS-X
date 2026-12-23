# AXIS Trusted Runner Image v0.1.0

## Execution contract

This image implements the broker's `/axis/runner --package /workspace/package.zip --input /workspace/input.json` contract.

- Runtime: `python3-stdlib-v1` only; no dependency installation.
- Mode: `request_response` only.
- Package: root `manifest.json` plus the manifest-declared relative Python `execution.entrypoint`.
- Entrypoint: a Python file defining `run(input_data: dict) -> dict`.
- Input/output: finite JSON objects; stdout contains one compact JSON object only.
- No Skill package is executed by the image build or during package validation.
- ZIP paths, duplicates, symlinks, encrypted entries, archive size, file count, decompressed size and compression ratio are checked before extraction.
- Extraction is file-by-file into the broker-provided ephemeral workspace; `extractall` is never used.

## Build

The base image must be supplied by the release operator and pinned to an immutable digest:

```sh
docker build --build-arg PYTHON_BASE_IMAGE='python:3.12-slim@sha256:<reviewed-digest>' -t axis-skill-runner:test services/secure_sandbox/runner
```

Do not copy the placeholder digest above literally. Verify the selected upstream image, provenance, supported platform, vulnerability status and licence before building. Do not use a floating tag in an image release.

## Security boundary and limitations

The runner is a protocol implementation, not a proof that arbitrary Skills are safe. Skill Python code executes as UID 10001 inside a disposable container. The Docker daemon, host kernel, base image, runner image, Docker configuration and any operator-supplied seccomp/AppArmor profile remain trusted components. The broker must keep network disabled, host mounts absent, secrets absent, read-only root, bounded tmpfs, CPU/memory/PID/time/output limits and verified cleanup.

Python's standard library is available to Skill code. Network denial and filesystem isolation are supplied by the container boundary, not by Python import restrictions. No syscall sandbox, malware detector, package signature verification, dependency resolver, output-schema validator, licence clearance, publisher identity verification or security certification is included.

The Dockerfile deliberately requires a digest-pinned base image argument. No third-party Python packages are installed. Build and real-container smoke tests must be run against a reviewed digest before any release. This version is for isolated test evaluation only; it is not production approval.


## Package identity binding

The Docker adapter passes the authorised Skill ID/version and SHA-256 digests
for the exact package bytes and canonical input bytes. The runner independently
checks all four values before extracting or executing package code. A mismatch
fails closed. The manifest must declare `execution.runtime =
python3-stdlib-v1`, `execution.mode = request_response`, a timeout from 1
through 300 seconds, and a safe relative `.py` entrypoint. The entrypoint
must define `run(input_data)` and return a finite JSON object.

The runner uses a separate child Python process with isolated interpreter
flags and no site packages. This reduces accidental interpreter-state sharing;
it is not an operating-system security boundary. Skill code remains arbitrary
untrusted code and must only run inside the externally enforced disposable
container/VM boundary.
