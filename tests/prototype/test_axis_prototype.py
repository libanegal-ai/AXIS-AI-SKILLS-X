import re
import unittest
from html.parser import HTMLParser
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
HTML = ROOT / "apps" / "axis-universal-mobility-prototype" / "index.html"


class DocumentAudit(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.pages = []
        self.nav_pages = []
        self.external_scripts = []
        self.external_frames = []
        self.external_forms = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if tag == "section" and "page" in attrs.get("class", "").split():
            self.pages.append(attrs.get("id"))
        if tag == "button" and "data-page" in attrs:
            self.nav_pages.append(attrs["data-page"])
        if tag == "script" and attrs.get("src"):
            self.external_scripts.append(attrs["src"])
        if tag in {"iframe", "frame"}:
            self.external_frames.append(tag)
        if tag == "form" and attrs.get("action"):
            self.external_forms.append(attrs["action"])


class PrototypeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = HTML.read_text(encoding="utf-8")
        cls.parser = DocumentAudit()
        cls.parser.feed(cls.html)

    def test_all_navigation_targets_exist(self):
        page_ids = {x.removeprefix("page-") for x in self.parser.pages}
        self.assertEqual(
            set(self.parser.nav_pages),
            {"overview", "domains", "assets", "skills", "evidence",
             "studio", "governance", "marketplace", "finance", "developer"},
        )
        self.assertTrue(set(self.parser.nav_pages).issubset(page_ids))

    def test_document_ids_are_unique(self):
        duplicates = sorted({x for x in self.parser.ids if self.parser.ids.count(x) > 1})
        self.assertEqual(duplicates, [])

    def test_only_local_api_client_script_and_no_remote_frames_or_forms(self):
        self.assertEqual(self.parser.external_scripts, ["./axis-api.js"])
        self.assertEqual(self.parser.external_frames, [])
        self.assertEqual(self.parser.external_forms, [])
        self.assertNotRegex(self.html, r'''(?:src|href)\s*=\s*["']https?://''')
        api_client = HTML.parent / "axis-api.js"
        self.assertTrue(api_client.is_file())
        self.assertIn("credentials:\"same-origin\"", api_client.read_text(encoding="utf-8"))

    def test_prototype_does_not_make_network_calls_or_persist_browser_data(self):
        for forbidden in (
            "fetch(", "XMLHttpRequest", "WebSocket(", "EventSource(",
            "localStorage", "sessionStorage", "indexedDB",
        ):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, self.html)

    def test_synthetic_data_and_safety_boundaries_are_visible(self):
        for required in (
            "Synthetic demonstration data",
            "human review",
            "Battery & Energy is a cross-domain vertical",
            "No live vehicle",
            "NOT_INVOKED",
            "Not production authorised",
        ):
            with self.subTest(required=required):
                self.assertIn(required.lower(), self.html.lower())

    def test_inline_javascript_parses_when_node_is_available(self):
        node = shutil.which("node")
        if not node:
            self.skipTest("Node.js is not installed in this test environment")
        scripts = re.findall(r"<script>(.*?)</script>", self.html, re.S)
        self.assertEqual(len(scripts), 1)
        with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8") as f:
            f.write(scripts[0])
            f.flush()
            result = subprocess.run(
                [node, "--check", f.name], capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
