"""Rebuilds index.html from index.template.html: embeds the verified data, the tool schemas and the LinkedIn QR.
Run after editing agent/build_data.py:  python3 agent/build_data.py agent/data/manara_data.json && python3 frontend/tools/build.py"""
import json
from pathlib import Path

root = Path(__file__).resolve().parent.parent
html = (root / "index.template.html").read_text(encoding="utf-8")
data = json.loads((root.parent / "agent/data/manara_data.json").read_text(encoding="utf-8"))
tools = json.loads((root / "tools.json").read_text(encoding="utf-8"))
qr = (root / "assets/linkedin-qr.svg").read_text(encoding="utf-8").split("?>", 1)[-1].strip()

def safe_json(obj):  # never let data close the <script> block
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

html = html.replace("__DATA__", safe_json(data)).replace("__TOOLS__", safe_json(tools)).replace("__QR__", qr)
(root / "index.html").write_text(html, encoding="utf-8")
print("index.html", len(html) // 1024, "KB")

# the trust page reads the registration statuses from the same data
status = {"checked": data["checked"], "recheck_days": data["trust"]["recheck_days"], "labels": data["trust"]["labels"],
          "items": [{k: c[k] for k in ("id", "name_ar", "name_en", "kind", "url", "ref", "trust")} for c in data["catalog"]]}
(root / "assets/catalog-status.json").write_text(json.dumps(status, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print("assets/catalog-status.json", len(status["items"]), "items")
