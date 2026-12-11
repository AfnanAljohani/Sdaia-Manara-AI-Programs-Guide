"""Trust & freshness data, and the weekly source checker (offline: the network is faked)."""
import datetime as dt
import json
from pathlib import Path

import build_data
import check_sources
import trust_data

DATA = build_data.build()


def test_every_item_has_a_trust_record():
    for c in DATA["catalog"]:
        t = c["trust"]
        assert t["registration"] in trust_data.STATUSES
        assert t["source_url"] == c["url"] and t["source_ar"] and t["source_en"]
        dt.date.fromisoformat(t["verified"])
        assert t["note_ar"] and t["note_en"]


def test_open_and_closed_only_where_a_source_says_so():
    by = {c["id"]: c["trust"] for c in DATA["catalog"]}
    assert {k for k, v in by.items() if v["registration"] == "open"} == {"SDAIA-PROMPT", "SDAIA-CV-DEV"}
    assert {k for k, v in by.items() if v["registration"] == "closed"} == {"KAUST-ACAD-AI"}
    # no invented dates
    assert all(v["opens"] is None and v["closes"] is None for v in by.values())


def test_verified_dates_are_never_after_the_build():
    for c in DATA["catalog"]:
        assert c["trust"]["verified"] <= "2026-12-10"


def test_published_json_is_current():
    saved = json.loads((Path(__file__).resolve().parent.parent / "data" / "manara_data.json").read_text(encoding="utf-8"))
    assert saved["catalog"] == DATA["catalog"] and saved["trust"] == DATA["trust"]


def fake(pages):
    return lambda url: pages.get(url, {"status": 0, "final_url": url, "text": "", "error": "URLError"})


def test_checker_flags_broken_changed_and_hints_without_deciding():
    data = {"pages": [{"id": "T09", "url": "https://a.example/"}], "library_source": {"url": "https://lib.example/"},
            "catalog": [{"id": "X", "url": "https://a.example/", "trust": {"registration": "unknown", "closes": None}},
                        {"id": "Y", "url": "https://gone.example/", "trust": {"registration": "open", "closes": "2026-11-01"}}]}
    day = dt.date(2026, 12, 10)
    first, f1 = check_sources.check(data, {}, day, fake({"https://a.example/": {"status": 200, "final_url": "", "text": "Welcome"},
                                                           "https://lib.example/": {"status": 200, "final_url": "", "text": "Library"}}))
    assert [b["url"] for b in f1["broken"]] == ["https://gone.example/"]
    assert f1["ended"] == [{"item": "Y", "closes": "2026-11-01"}]
    assert not f1["changed"] and not f1["hints"]
    second, f2 = check_sources.check(data, first, day, fake({"https://a.example/": {"status": 200, "final_url": "", "text": "Applications closed for 2026"},
                                                             "https://lib.example/": {"status": 200, "final_url": "", "text": "Library"}}))
    assert [c["url"] for c in f2["changed"]] == ["https://a.example/"]
    assert f2["hints"] == [{"url": "https://a.example/", "item": "X", "current": "unknown", "page_says": ["closed"]}]
    md = check_sources.report(f2, day)
    assert "Nothing was changed or published" in md and "X: recorded `unknown`" in md


def test_a_working_link_is_not_a_status():
    assert check_sources.hints_in("Welcome to our course page") == []
    assert check_sources.hints_in("التسجيل مفتوح الآن") == ["open"]


def test_visible_text_drops_scripts():
    assert check_sources.visible_text("<p>Hi</p><script>var x='apply now'</script>") == "Hi"


def test_social_sources_are_kept_apart_and_honest():
    import social_data
    soc = DATA["social"]
    ids = [r["id"] for r in soc["resources"]]
    assert len(ids) == len(set(ids)) == 5
    fields = set(build_data.build()["fields"]) if "fields" in DATA else None
    for r in soc["resources"]:
        assert r["url"].startswith("https://") and r["checked"] <= "2026-12-11"
        assert r["free"] in (True, None)  # "free" only when the page says so
        assert r["id"] not in {c["id"] for c in DATA["catalog"]}  # never mixed into the verified catalog
    assert [r["id"] for r in soc["resources"] if r["free"]] == ["S01"]
    assert social_data.POSTS[0]["tips_ar"] and len(social_data.POSTS[0]["tips_ar"]) == len(social_data.POSTS[0]["tips_en"])
