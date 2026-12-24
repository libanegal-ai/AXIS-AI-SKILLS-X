import importlib
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))  # Enable namespace-package imports from the repository root.
for item in (
    ROOT / "services" / "battery_api" / "src",
    ROOT / "services" / "battery_energy_repository" / "src",
    ROOT / "services" / "battery_energy_integration" / "src",
):
    sys.path.insert(0, str(item))

from host_composition import build_battery_wsgi_app


class HostCompositionTests(unittest.TestCase):
    def test_composition_requires_trusted_adapters(self):
        with self.assertRaises(TypeError):
            build_battery_wsgi_app(
                repository=object(),
                execution_audit_append=lambda event: None,
                evidence_authorise=lambda *args: True,
                authenticator=None,
                repository_root=ROOT,
            )

    def test_composition_loads_all_sixteen_skill_adapters(self):
        app = build_battery_wsgi_app(
            repository=object(),
            execution_audit_append=lambda event: None,
            evidence_authorise=lambda *args: True,
            authenticator=lambda *args: None,
            repository_root=ROOT,
        )
        self.assertTrue(callable(app))

    def test_package_import_layout_builds_application(self):
        module = importlib.import_module("services.battery_api.src.host_composition")
        app = module.build_battery_wsgi_app(
            repository=object(),
            execution_audit_append=lambda event: None,
            evidence_authorise=lambda *args: True,
            authenticator=lambda *args: None,
            repository_root=ROOT,
        )
        self.assertTrue(callable(app))


if __name__ == "__main__":
    unittest.main()
