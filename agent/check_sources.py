"""Weekly source check for Manara (run by .github/workflows/source-check.yml, or by hand).

What it does:
- opens every official URL in agent/data/manara_data.json (pages, catalog items, the SDAIA library page);
- records the HTTP status and a hash of the visible text, and compares them with the previous run (a state file);
- flags broken links, changed pages, wording that hints at a registration change, and items whose published closing date passed;
- writes a Markdown report for human review.

What it never does: it changes no status, no date and no data file, and publishes nothing. A working link is not taken as
proof that registration is open. A person reviews the report and edits agent/trust_data.py (see docs/UPDATING_SOURCES.md).

Usage:  python agent/check_sources.py --state source_state.json --report source_report.md
"""
import argparse
import datetime as dt
import hashlib
import html
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "manara_data.json"
UA = "Mozilla/5.0 (compatible; ManaraSourceCheck/1.0; +https://github.com/AfnanAljohani/Sdaia-Manara-AI-Programs-Guide)"

# wording that may mean the registration status changed; a hint for the reviewer, never a decision
HINTS = {
    "closed": ["applications closed", "registration closed", "registration is closed", "applications are closed", "التسجيل مغلق", "انتهى التسجيل", "أغلق التسجيل", "اغلاق التسجيل"],
    "open": ["apply now", "applications open", "registration open", "register now", "سجل الآن", "التسجيل مفتوح", "قدم الآن", "فتح التسجيل"],
    "soon": ["coming soon", "opens soon", "قريبا", "قريبًا", "يفتح التسجيل"],
}


def visible_text(raw: str) -> str:
    raw = re.sub(r"(?is)<(script|style|noscript)\b.*?</\1>", " ", raw)
    raw = re.sub(r"(?s)<[^>]+>", " ", raw)
    return re.sub(r"\s+", " ", html.unescape(raw)).strip()


def fetch(url: str, timeout: int = 25) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "ar,en;q=0.8"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read(3_000_000).decode(r.headers.get_content_charset() or "utf-8", "replace")
            return {"status": r.status, "final_url": r.geturl(), "text": visible_text(body)}
    except urllib.error.HTTPError as e:
        return {"status": e.code, "final_url": url, "text": "", "error": f"HTTP {e.code}"}
    except Exception as e:  # network errors, timeouts, TLS
        return {"status": 0, "final_url": url, "text": "", "error": type(e).__name__}


def hints_in(text: str) -> list:
    low = text.lower()
    return sorted({k for k, words in HINTS.items() if any(w.lower() in low for w in words)})


def targets(data: dict) -> list:
    """Every official URL once, with the items that depend on it."""
    out = {}
    for p in data["pages"]:
        if p.get("url"):
            out.setdefault(p["url"], {"url": p["url"], "pages": [], "items": []})["pages"].append(p["id"])
    for c in data["catalog"]:
        out.setdefault(c["url"], {"url": c["url"], "pages": [], "items": []})["items"].append(c["id"])
    lib = data.get("library_source", {}).get("url")
    if lib:
        out.setdefault(lib, {"url": lib, "pages": [], "items": []})["pages"].append("LIBRARY")
    return list(out.values())


def check(data: dict, previous: dict, today: dt.date, fetcher=fetch) -> tuple:
    state, findings = {}, {"broken": [], "changed": [], "hints": [], "ended": [], "ok": 0}
    by_id = {c["id"]: c for c in data["catalog"]}
    for t in targets(data):
        r = fetcher(t["url"])
        digest = hashlib.sha256(r["text"].encode("utf-8")).hexdigest() if r["text"] else ""
        hs = hints_in(r["text"]) if r["text"] else []
        state[t["url"]] = {"status": r["status"], "hash": digest, "hints": hs, "checked": today.isoformat()}
        who = t["pages"] + t["items"]
        if not (200 <= r["status"] < 400):
            findings["broken"].append({"url": t["url"], "who": who, "error": r.get("error") or f"HTTP {r['status']}"})
            continue
        findings["ok"] += 1
        old = previous.get(t["url"])
        if old and old.get("hash") and digest != old["hash"]:
            findings["changed"].append({"url": t["url"], "who": who, "since": old.get("checked")})
        for item_id in t["items"]:
            current = by_id[item_id]["trust"]["registration"]
            suggest = [h for h in hs if h != current]
            if suggest and (not old or old.get("hints") != hs):
                findings["hints"].append({"url": t["url"], "item": item_id, "current": current, "page_says": suggest})
    for c in data["catalog"]:
        closes = c["trust"].get("closes")
        if closes and dt.date.fromisoformat(closes) < today:
            findings["ended"].append({"item": c["id"], "closes": closes})
    return state, findings


def report(findings: dict, today: dt.date) -> str:
    f = findings
    lines = [f"# Manara source check · {today.isoformat()}", "",
             "This report is for review only. Nothing was changed or published. Update `agent/trust_data.py` by hand after checking each page (docs/UPDATING_SOURCES.md).", "",
             f"- Links working: {f['ok']}", f"- Broken links: {len(f['broken'])}", f"- Pages changed since the last check: {len(f['changed'])}",
             f"- Registration wording to review: {len(f['hints'])}", f"- Published closing date passed (propose archiving): {len(f['ended'])}", ""]
    if f["broken"]:
        lines += ["## Broken links", ""] + [f"- [ ] {b['url']} ({b['error']}) · used by {', '.join(b['who'])}" for b in f["broken"]] + [""]
    if f["changed"]:
        lines += ["## Changed pages", ""] + [f"- [ ] {c['url']} · used by {', '.join(c['who'])} · changed since {c['since']}" for c in f["changed"]] + [""]
    if f["hints"]:
        lines += ["## Registration wording to review", "", "A hint only. Open the page and confirm before changing anything.", ""]
        lines += [f"- [ ] {h['item']}: recorded `{h['current']}`, the page mentions {', '.join(h['page_says'])} · {h['url']}" for h in f["hints"]] + [""]
    if f["ended"]:
        lines += ["## Closing date passed", ""] + [f"- [ ] {e['item']} closed on {e['closes']}: mark it closed or archive it" for e in f["ended"]] + [""]
    if not (f["broken"] or f["changed"] or f["hints"] or f["ended"]):
        lines += ["Nothing needs review this week.", ""]
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--state", default="source_state.json", help="previous results; overwritten with this run")
    ap.add_argument("--report", default="source_report.md")
    args = ap.parse_args(argv)
    data = json.loads(DATA.read_text(encoding="utf-8"))
    state_path = Path(args.state)
    previous = json.loads(state_path.read_text(encoding="utf-8")) if state_path.exists() else {}
    today = dt.date.today()
    state, findings = check(data, previous, today)
    state_path.write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8")
    Path(args.report).write_text(report(findings, today), encoding="utf-8")
    needs = len(findings["broken"]) + len(findings["changed"]) + len(findings["hints"]) + len(findings["ended"])
    print(f"{findings['ok']} ok, {needs} to review")
    return 0


if __name__ == "__main__":
    sys.exit(main())
