# Supply a reviewed Python base image pinned by immutable sha256 digest.
ARG PYTHON_BASE_IMAGE
FROM ${PYTHON_BASE_IMAGE}
ARG PYTHON_BASE_IMAGE
RUN printf '%s\\n' "$PYTHON_BASE_IMAGE" | grep -Eq '^[^[:space:]@]+@sha256:[a-f0-9]{64}
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN groupadd --gid 10001 axis && useradd --uid 10001 --gid 10001 --no-create-home --shell /usr/sbin/nologin axis \
    && mkdir -p /opt/axis /workspace \
    && chown -R 10001:10001 /workspace \
    && chmod 0555 /opt/axis
COPY --chown=0:0 runner.py /axis/runner
COPY --chown=0:0 worker.py /opt/axis/worker.py
RUN chmod 0555 /axis/runner /opt/axis/worker.py
USER 10001:10001
WORKDIR /workspace
ENTRYPOINT ["/axis/runner"]
 \\
    || { echo "PYTHON_BASE_IMAGE must be digest-pinned" >&2; exit 1; }
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN groupadd --gid 10001 axis && useradd --uid 10001 --gid 10001 --no-create-home --shell /usr/sbin/nologin axis \
    && mkdir -p /opt/axis /workspace \
    && chown -R 10001:10001 /workspace \
    && chmod 0555 /opt/axis
COPY --chown=0:0 runner.py /axis/runner
COPY --chown=0:0 worker.py /opt/axis/worker.py
RUN chmod 0555 /axis/runner /opt/axis/worker.py
USER 10001:10001
WORKDIR /workspace
ENTRYPOINT ["/axis/runner"]
