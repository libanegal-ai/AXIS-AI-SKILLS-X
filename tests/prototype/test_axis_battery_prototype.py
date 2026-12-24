import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUNTIME_PATH = ROOT / "prototype" / "axis_battery_prototype.py"
SPEC = importlib.util.spec_from_file_location("axis_battery_prototype_test", RUNTIME_PATH)
RUNTIME = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(RUNTIME)

class PrototypeRegistryTests(unittest.TestCase):
    def test_exactly_sixteen_skills_registered(self):
        self.assertEqual(len(RUNTIME.REGISTRY), 16)
        self.assertEqual(len(RUNTIME.list_skills()), 16)

    def test_every_entrypoint_imports_and_is_callable(self):
        for slug in RUNTIME.REGISTRY:
            with self.subTest(skill=slug):
                self.assertTrue(callable(RUNTIME._load_callable(slug)))

    def test_every_skill_has_valid_draft_input_schema(self):
        try:
            import jsonschema
        except ImportError:
            self.skipTest("jsonschema is not installed")
        for slug in RUNTIME.REGISTRY:
            with self.subTest(skill=slug):
                path = ROOT / "skills" / "battery-energy" / slug / "schemas" / "input.schema.json"
                schema = json.loads(path.read_text(encoding="utf-8"))
                jsonschema.Draft202012Validator.check_schema(schema)

    def test_all_synthetic_examples_execute(self):
        for slug in RUNTIME.REGISTRY:
            with self.subTest(skill=slug):
                example = RUNTIME.load_example(slug)
                result = RUNTIME.run_skill(slug, example)
                self.assertEqual(result["skill"], slug)
                self.assertIn("result", result)

    def test_unknown_skill_rejected(self):
        with self.assertRaises(KeyError):
            RUNTIME.run_skill("not-a-skill", {})

    def test_non_object_payload_rejected(self):
        slug = next(iter(RUNTIME.REGISTRY))
        with self.assertRaises(ValueError):
            RUNTIME.run_skill(slug, [])

if __name__ == "__main__":
    unittest.main()
