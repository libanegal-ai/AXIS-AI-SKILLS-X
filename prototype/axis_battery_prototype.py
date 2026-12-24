#!/usr/bin/env python3
"""Local-only AXIS Battery & Energy 16-Skill prototype. No persistence or device control."""
from __future__ import annotations
import importlib.util
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
SKILLS_ROOT = ROOT / "skills" / "battery-energy"
HOST = "127.0.0.1"
PORT = 8765
MAX_BODY = 1_000_000

# Each entry is an existing package implementation; this layer only exposes it.
REGISTRY = {
    "battery-charging-energy-performance": ("src/charging.py", "analyse"),
    "battery-compatibility-configuration-assessment": ("src/compatibility.py", "assess"),
    "battery-compliance-carbon-sustainability-evidence": ("src/compliance.py", "screen"),
    "battery-condition-intelligence": ("src/condition.py", "evaluate_condition"),
    "battery-data-ingestion-normalisation": ("src/ingestion.py", "normalise_payload"),
    "battery-data-quality-evidence-assessment": ("src/quality.py", "assess_quality"),
    "battery-degradation-remaining-life": ("src/degradation.py", "analyse"),
    "battery-diagnostic-fault-triage": ("src/triage.py", "triage"),
    "battery-identity-digital-passport": ("src/identity.py", "assess_identity"),
    "battery-incident-recall-safety-notice-triage": ("src/triage.py", "triage"),
    "battery-second-life-recycling-pathway-assessment": ("src/pathways.py", "screen"),
    "battery-service-lifecycle-record-intelligence": ("src/lifecycle.py", "assess"),
    "battery-testing-workflow-evidence-management": ("src/testing.py", "assess"),
    "battery-thermal-context-risk-escalation": ("src/thermal.py", "assess"),
    "battery-valuation-residual-value-analysis": ("src/valuation.py", "analyse"),
    "battery-warranty-insurance-evidence-preparation": ("src/evidence.py", "prepare"),
}

_CACHE = {}

def _manifest(slug: str) -> dict:
    path = SKILLS_ROOT / slug / "manifest.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    if "skill" in data:
        return {"skill_id": data["skill"]["id"], "name": data["skill"]["name"],
                "version": data["skill"]["version"], "status": data["lifecycle"]["status"],
                "commercialUseAllowed": data["licensing"]["commercialUseAllowed"]}
    return data

def list_skills() -> list[dict]:
    result = []
    for slug, (module_path, function_name) in REGISTRY.items():
        manifest = _manifest(slug)
        result.append({
            "slug": slug,
            "skill_id": manifest.get("skill_id", manifest.get("skill", {}).get("id", "unspecified")),
            "name": manifest.get("name", manifest.get("skill", {}).get("name", slug)),
            "version": manifest.get("version", manifest.get("skill", {}).get("version", "0.1.0")),
            "lifecycle": manifest.get("status", "draft"),
            "commercialUseAllowed": manifest.get("commercialUseAllowed", False),
            "readOnly": True,
            "deviceControl": False,
            "entrypoint": module_path + ":" + function_name,
        })
    return result

def _load_callable(slug: str):
    if slug not in REGISTRY:
        raise KeyError("unknown_skill")
    if slug not in _CACHE:
        relative, function_name = REGISTRY[slug]
        source = SKILLS_ROOT / slug / relative
        spec = importlib.util.spec_from_file_location("axis_proto_" + slug.replace("-", "_"), source)
        if spec is None or spec.loader is None:
            raise RuntimeError("skill_module_unavailable")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        function = getattr(module, function_name, None)
        if not callable(function):
            raise RuntimeError("skill_entrypoint_unavailable")
        _CACHE[slug] = function
    return _CACHE[slug]

def load_example(slug: str) -> dict:
    if slug not in REGISTRY:
        raise KeyError("unknown_skill")
    path = SKILLS_ROOT / slug / "examples" / "synthetic-example.json"
    if not path.is_file():
        raise FileNotFoundError("synthetic_example_unavailable")
    return json.loads(path.read_text(encoding="utf-8"))

def run_skill(slug: str, payload: dict) -> dict:
    if not isinstance(payload, dict):
        raise ValueError("JSON request body must be an object")
    if slug not in REGISTRY:
        raise KeyError("unknown_skill")
    schema_path = SKILLS_ROOT / slug / "schemas" / "input.schema.json"
    try:
        import jsonschema
    except ImportError as exc:
        raise RuntimeError("Install requirements-battery-ci.txt to enable JSON Schema validation") from exc
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.validate(instance=payload, schema=schema)
    result = _load_callable(slug)(payload)
    if not isinstance(result, dict):
        raise RuntimeError("skill_returned_non_object")
    return {
        "prototype": "AXIS Battery & Energy 16-Skill local prototype",
        "skill": slug,
        "result": result,
        "release_notice": "Draft prototype only; not production approved or commercially licensed.",
        "limitations": [
            "Read-only decision support; no BMS, charger, vehicle, inverter or protection-system control.",
            "No persistence, outbound network calls, external registry or live hardware integration.",
            "No certification, safety clearance, compliance determination, ownership verification or warranty decision.",
            "Human/domain-expert review is required before consequential use."
        ]
    }

HTML = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>AXIS Battery & Energy — 16 Skills Prototype</title>
<style>
:root{font-family:Inter,system-ui,sans-serif;color:#172033;background:#f4f6fa}body{margin:0}
header{background:#111d35;color:white;padding:24px max(20px,calc((100% - 1100px)/2))}
main{max-width:1100px;margin:24px auto;padding:0 18px;display:grid;grid-template-columns:300px 1fr;gap:18px}
.panel{background:white;border:1px solid #dce2ec;border-radius:14px;padding:18px;box-shadow:0 4px 16px #14213b0a}
select,textarea,button{font:inherit;width:100%;box-sizing:border-box;border-radius:9px;border:1px solid #cbd3e1;padding:11px}
textarea{min-height:330px;font:13px ui-monospace,monospace;margin:10px 0}
button{background:#19345c;color:white;border:0;font-weight:650;cursor:pointer}
.small{font-size:13px;color:#667085;line-height:1.5}.skill{padding:10px 0;border-bottom:1px solid #edf0f5}
pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#101827;color:#e7edf8;border-radius:10px;padding:14px;min-height:100px}
.notice{background:#fff5df;border:1px solid #f1d99d;padding:12px;border-radius:9px;font-size:13px;line-height:1.5}
@media(max-width:760px){main{grid-template-columns:1fr}}
</style></head><body>
<header><h1>AXIS Battery & Energy</h1><div>Universal battery intelligence · 16-Skill local prototype</div></header>
<main><aside class="panel"><h2>16 Skills</h2><div id="skills">Loading catalogue…</div></aside>
<section class="panel"><h2>Run a Skill</h2><label for="skill">Select capability</label><select id="skill"></select>
<p class="small">Paste a request matching the selected Skill's input schema. Use synthetic or authorised test data only.</p>
<textarea id="payload" spellcheck="false">{}</textarea><button id="run">Run locally</button>
<h3>Output</h3><pre id="output">No run yet.</pre>
<div class="notice"><b>Prototype boundary:</b> Draft software only. It does not control batteries or chargers, authenticate evidence, certify compliance, make safety decisions, or authorise installation or release. No data is stored by this prototype.</div>
</section></main>
<script>
const sel=document.querySelector('#skill'), out=document.querySelector('#output');
async function loadExample(){const r=await fetch('/api/examples/'+sel.value);const data=await r.json();if(!r.ok)throw new Error(data.detail||data.error);document.querySelector('#payload').value=JSON.stringify(data.example,null,2);}
async function load(){const r=await fetch('/api/skills');const data=await r.json();document.querySelector('#skills').innerHTML=data.skills.map(s=>'<div class="skill"><b>'+s.name+'</b><div class="small">'+s.skill_id+' · '+s.lifecycle+'</div></div>').join('');sel.innerHTML=data.skills.map(s=>'<option value="'+s.slug+'">'+s.name+'</option>').join('');await loadExample();}
sel.onchange=()=>loadExample().catch(e=>{out.textContent=String(e);});
document.querySelector('#run').onclick=async()=>{out.textContent='Running…';try{const payload=JSON.parse(document.querySelector('#payload').value);const r=await fetch('/api/run/'+sel.value,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});const data=await r.json();out.textContent=JSON.stringify(data,null,2);}catch(e){out.textContent=String(e);}};
load().catch(e=>{document.querySelector('#skills').textContent='Catalogue unavailable: '+e;});
</script></body></html>"""

class Handler(BaseHTTPRequestHandler):
    def _send(self, status, body, content_type="application/json; charset=utf-8"):
        raw = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/":
            return self._send(200, HTML, "text/html; charset=utf-8")
        if path == "/api/health":
            return self._send(200, json.dumps({"status":"ok","prototype":"local-only","skills":len(REGISTRY)}))
        if path.startswith("/api/examples/"):
            try:
                slug = path[len("/api/examples/"):]
                example = load_example(slug)
                schema_path = SKILLS_ROOT / slug / "schemas" / "input.schema.json"
                import jsonschema
                schema = json.loads(schema_path.read_text(encoding="utf-8"))
                jsonschema.validate(instance=example, schema=schema)
                return self._send(200, json.dumps({"example": example}))
            except KeyError:
                return self._send(404, json.dumps({"error":"unknown_skill"}))
            except Exception as exc:
                return self._send(422, json.dumps({"error":"example_unavailable","detail":str(exc)}))
        if path == "/api/skills":
            try:
                return self._send(200, json.dumps({"skills":list_skills()}))
            except Exception as exc:
                return self._send(500, json.dumps({"error":"catalogue_error","detail":str(exc)}))
        return self._send(404, json.dumps({"error":"not_found"}))

    def do_POST(self):
        path = urlparse(self.path).path
        prefix = "/api/run/"
        if not path.startswith(prefix):
            return self._send(404, json.dumps({"error":"not_found"}))
        length = self.headers.get("Content-Length")
        if not length or not length.isdigit() or int(length) > MAX_BODY:
            return self._send(413, json.dumps({"error":"request_too_large_or_missing_length"}))
        try:
            payload = json.loads(self.rfile.read(int(length)).decode("utf-8"))
            result = run_skill(path[len(prefix):], payload)
            return self._send(200, json.dumps(result, indent=2, default=str))
        except KeyError:
            return self._send(404, json.dumps({"error":"unknown_skill"}))
        except (ValueError, json.JSONDecodeError) as exc:
            return self._send(400, json.dumps({"error":"invalid_input","detail":str(exc)}))
        except Exception as exc:
            return self._send(422, json.dumps({"error":"skill_execution_failed","detail":str(exc)}))

    def log_message(self, fmt, *args):
        print("[axis-prototype] " + fmt % args)

if __name__ == "__main__":
    try:
        catalogue = list_skills()
        if len(catalogue) != 16:
            raise RuntimeError(f"expected 16 skills, found {len(catalogue)}")
        print("AXIS Battery prototype: 16 skills registered.")
        print(f"Open http://{HOST}:{PORT} (local machine only). Press Ctrl+C to stop.")
        ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
    except KeyboardInterrupt:
        print("\nPrototype stopped.")
