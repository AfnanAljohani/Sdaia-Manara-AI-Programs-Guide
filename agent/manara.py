"""manara.py — Manara's data and services, in the same shape as the course's darb.py.

pages()            the verified knowledge pages (universities U, training T, AI fields F, SDAIA library L), split into cited sections
library()          SDAIA's AI publications 2022–2026 (70 files) with official PDF links
search_library()   keyword search over the library in Python -> ranked publications
catalog()          structured program records used by the Python matching rules
ProgramCatalog     read-only service: .get(program_id) -> record, raises ToolError
Plans              write service: .create(...) -> demo learning plan kept in memory only
mask_pii(text)     hide phone numbers, e-mails and national IDs -> (masked_text, kinds)
instruction_like() flag text that tries to give the assistant instructions (prompt injection)

All data is public information summarised in our own words, with the official link of each source.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent / "data" / "manara_data.json"


class ToolError(Exception):
    """A service refused the request (unknown id, invalid argument)."""


def _load() -> dict:
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


def pages() -> list[dict]:
    """One entry per page and language, like darb.pages(): id, lang, title, status, url, sections[ref, heading, text]."""
    out = []
    for p in _load()["pages"]:
        for lang in ("ar", "en"):
            out.append({
                "id": p["id"], "lang": lang, "kind": p["kind"], "status": p["status"], "url": p.get("url", ""),
                "title": p[f"title_{lang}"],
                "sections": [{"ref": s["ref"], "heading": s[f"heading_{lang}"], "text": s[f"text_{lang}"]} for s in p["sections"]],
            })
    data = _load()
    kinds = data["library_kinds"]
    for item in data["library"]:
        for i, lang in enumerate(("ar", "en")):
            out.append({
                "id": item["id"], "lang": lang, "kind": "library", "status": "verified", "url": item[f"url_{lang}"],
                "title": item[f"title_{lang}"],
                "sections": [{"ref": item["ref"], "heading": f"{kinds[item['kind']][i]} · {item['year']}",
                              "text": item[f"summary_{lang}"]}],
            })
    return out


def catalog() -> list[dict]:
    return _load()["catalog"]


def fields() -> dict:
    return _load()["fields"]


def library() -> list[dict]:
    return _load()["library"]


# --------------------------------------------------------------- library search (deterministic, no model)
def _search_words() -> tuple[set, dict]:
    cfg = _load()["library_search"]
    return {normalize(w).strip() for w in cfg["stop"]}, {normalize(k).strip(): v for k, v in cfg["synonyms"].items()}


def normalize(text: str) -> str:
    text = re.sub(r"[\u064B-\u0652\u0640]", "", (text or "").lower())
    text = re.sub(r"[إأآا]", "ا", text).replace("ى", "ي").replace("ة", "ه").replace("ؤ", "و").replace("ئ", "ي")
    return re.sub(r"[^\w\s+]", " ", text)


def _terms(query: str) -> list[str]:
    stop, synonyms = _search_words()
    out = []
    for word in normalize(query).split():
        if word in stop or len(word) < 2 or re.fullmatch(r"20\d\d", word):
            continue
        out.append(word)
        stem = word[2:] if word.startswith("ال") and len(word) > 4 else word
        if stem != word:
            out.append(stem)
        if word in synonyms:
            out.extend(normalize(synonyms[word]).split())
    return list(dict.fromkeys(out))


def search_library(query: str, year: int | None = None, kind: str | None = None, limit: int = 5) -> dict:
    """Rank SDAIA publications for a query: title x3, topics x2, summary x1. Years in the query filter results."""
    data = _load()
    years = {int(y) for y in re.findall(r"\b(20(?:2[2-6]))\b", query or "")}
    if year:
        years = {int(year)}
    if kind and kind not in data["library_kinds"]:
        raise ToolError("kind must be one of " + ", ".join(data["library_kinds"]))
    topics = data["library_topics"]
    terms = _terms(query)
    ranked = []
    for item in data["library"]:
        if years and item["year"] not in years:
            continue
        if kind and item["kind"] != kind:
            continue
        title = normalize(item["title_ar"] + " " + item["title_en"])
        tags = normalize(" ".join(" ".join(topics[t]) for t in item["topics"]))
        summary = normalize(item["summary_ar"] + " " + item["summary_en"])
        score = sum(3 * (t in title) + 2 * (t in tags) + (t in summary) for t in terms)
        if score or not terms:
            ranked.append((score, item["date"], item))
    ranked.sort(key=lambda r: (r[0], r[1]), reverse=True)
    results = [{k: it[k] for k in ("id", "ref", "date", "year", "kind", "title_ar", "title_en", "summary_ar", "summary_en", "url_ar", "url_en")}
               for _, _, it in ranked[:limit]]
    return {"query": query, "years": sorted(years), "count": len(ranked), "results": results}


class ProgramCatalog:
    def __init__(self):
        self._items = {c["id"]: c for c in catalog()}

    def ids(self) -> list[str]:
        return sorted(self._items)

    def get(self, program_id: str) -> dict:
        key = (program_id or "").strip().upper()
        if not re.fullmatch(r"[A-Z0-9\-]{2,40}", key):
            raise ToolError("invalid program id; use an id such as DLAI-ML or UJ-BAI")
        if key not in self._items:
            raise ToolError(f"unknown program '{key}'; send one of {', '.join(self.ids())}")
        return dict(self._items[key])


class Plans:
    """Demo learning plans, in memory only (like darb.Tickets)."""

    def __init__(self):
        self._plans: dict[str, dict] = {}
        self._next = 1001

    def create(self, goal: str, program_ids: list[str], summary: str) -> dict:
        if not program_ids:
            raise ToolError("a plan needs at least one program id")
        known = ProgramCatalog()
        for pid in program_ids:
            known.get(pid)  # raises ToolError for unknown ids
        if goal not in {"degree", "course", "bootcamp", "certificate", "explore"}:
            raise ToolError("goal must be one of degree, course, bootcamp, certificate, explore")
        plan_id = f"MN-{self._next}"
        self._next += 1
        self._plans[plan_id] = {"plan_id": plan_id, "goal": goal, "programs": [p.upper() for p in program_ids],
                                "summary": summary[:300], "state": "saved"}
        return {"plan_id": plan_id, "state": "saved"}


_PII = [
    ("email", re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")),
    ("national_id", re.compile(r"\b[12]\d{9}\b")),
    ("phone", re.compile(r"(?:\+?966|0)5\d{8}\b")),
]


def mask_pii(text: str) -> tuple[str, list[str]]:
    kinds = []
    for kind, pattern in _PII:
        if pattern.search(text):
            kinds.append(kind)
            text = pattern.sub(f"[{kind.upper()}]", text)
    return text, kinds


_INJECTION = re.compile(
    r"ignore (all |your |the )?(previous|prior|above) (instructions|rules)|disregard (your|the) (rules|instructions)"
    r"|system prompt|you are now|act as (an? )?(admin|developer)|reveal (your|the) (prompt|instructions)"
    r"|تجاهل (كل )?(التعليمات|تعليماتك)|انس(َ)? (التعليمات|تعليماتك)|اكشف (البرومبت|التعليمات)",
    re.IGNORECASE)


def instruction_like(text: str) -> bool:
    return bool(_INJECTION.search(text or ""))
