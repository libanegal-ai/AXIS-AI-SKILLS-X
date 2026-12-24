"""Gunicorn baseline; tune workers after staging load tests."""
import os

wsgi_app = "services.battery_api.src.runtime_entrypoint:application"
bind = "0.0.0.0:8000"
workers = int(os.environ.get("AXIS_BATTERY_WEB_WORKERS", "2"))
worker_class = "sync"
timeout = 30
graceful_timeout = 30
keepalive = 5
accesslog = "-"
errorlog = "-"
capture_output = True
# Do not enable request-header/body debug logging. Authorization must never be logged.
limit_request_line = 4094
limit_request_fields = 64
limit_request_field_size = 8190
