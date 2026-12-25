import sys
import unittest
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))

from runtime import RuntimeSettings
from runtime_health import RuntimeHealth


class RuntimeSettingsTests(unittest.TestCase):
    def base(self):
        return {
            "AXIS_BATTERY_DATABASE_URL": "postgresql://axis:secret@db.internal/axis?sslmode=verify-full",
            "AXIS_BATTERY_HOST_FACTORY": "deployment.axis_host:create_app",
            "AXIS_BATTERY_ENVIRONMENT": "staging",
        }

    def test_valid_settings(self):
        settings = RuntimeSettings.from_env(self.base())
        self.assertEqual(settings.environment, "staging")
        self.assertEqual(settings.pool_max_size, 10)

    def test_requires_verified_tls(self):
        env = self.base()
        env["AXIS_BATTERY_DATABASE_URL"] = "postgresql://axis:secret@db/axis"
        with self.assertRaisesRegex(RuntimeError, "sslmode=verify-full"):
            RuntimeSettings.from_env(env)

    def test_rejects_missing_host_factory(self):
        env = self.base()
        env.pop("AXIS_BATTERY_HOST_FACTORY")
        with self.assertRaisesRegex(RuntimeError, "HOST_FACTORY"):
            RuntimeSettings.from_env(env)

    def test_rejects_development_environment(self):
        env = self.base()
        env["AXIS_BATTERY_ENVIRONMENT"] = "development"
        with self.assertRaisesRegex(RuntimeError, "staging or production"):
            RuntimeSettings.from_env(env)

    def test_rejects_invalid_pool_bounds(self):
        env = self.base()
        env["AXIS_BATTERY_POOL_MIN_SIZE"] = "12"
        env["AXIS_BATTERY_POOL_MAX_SIZE"] = "2"
        with self.assertRaisesRegex(RuntimeError, "pool size"):
            RuntimeSettings.from_env(env)

    def test_rejects_invalid_timeout(self):
        env = self.base()
        env["AXIS_BATTERY_CONNECT_TIMEOUT"] = "90"
        with self.assertRaisesRegex(RuntimeError, "timeouts"):
            RuntimeSettings.from_env(env)


class RuntimeHealthTests(unittest.TestCase):
    class Pool:
        class Connection:
            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def execute(self, sql):
                if sql != "SELECT 1":
                    raise AssertionError(sql)
                return self

            def fetchone(self):
                return (1,)

        def __init__(self, fail=False):
            self.fail = fail

        def connection(self, timeout):
            if self.fail:
                raise RuntimeError("database unavailable")
            return self.Connection()

    def call(self, app, path):
        captured = {}

        def start_response(status, headers):
            captured["status"] = status
            captured["headers"] = dict(headers)

        body = b"".join(app({"PATH_INFO": path}, start_response))
        return captured, body

    def test_health_is_alive(self):
        app = RuntimeHealth(lambda e, s: [], pool=self.Pool())
        response, body = self.call(app, "/healthz")
        self.assertEqual(response["status"], "200 OK")
        self.assertIn(b"alive", body)

    def test_ready_requires_database(self):
        app = RuntimeHealth(lambda e, s: [], pool=self.Pool())
        response, body = self.call(app, "/readyz")
        self.assertEqual(response["status"], "200 OK")
        self.assertIn(b"ready", body)

    def test_not_ready_when_database_unavailable(self):
        app = RuntimeHealth(lambda e, s: [], pool=self.Pool(fail=True))
        response, body = self.call(app, "/readyz")
        self.assertEqual(response["status"], "503 Service Unavailable")
        self.assertIn(b"not_ready", body)

    def test_unknown_path_reaches_application(self):
        captured = {}

        def application(environ, start_response):
            captured["path"] = environ["PATH_INFO"]
            start_response("204 No Content", [])
            return []

        app = RuntimeHealth(application, pool=self.Pool())
        self.call(app, "/v1/battery/status")
        self.assertEqual(captured["path"], "/v1/battery/status")


if __name__ == "__main__":
    unittest.main()
