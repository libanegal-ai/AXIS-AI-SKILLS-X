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
