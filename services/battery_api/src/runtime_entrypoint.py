"""Gunicorn WSGI target. Import fails closed if host configuration is incomplete."""
from .runtime import create_application

application = create_application()
