"""The recommendation and eligibility rules, offline: no network, no model, no key."""
import pytest

import manara
from rules import check_eligibility, recommend_programs
from matching_cases import matching_cases


@pytest.mark.parametrize("field,goal,level,status,fmt,cost,city,expected", matching_cases)
def test_hand_labelled_matching_cases(field, goal, level, status, fmt, cost, city, expected):
    found = recommend_programs(field, goal, level, status, fmt, cost, city)
    actual = found["results"][0]["id"] if found["status"] == "ok" else found["status"]
    assert actual == expected


def test_missing_field_and_goal_asks_instead_of_guessing():
    found = recommend_programs(status="employee")
    assert found == {"status": "need_info", "results": [], "missing": ["field_or_goal"]}


def test_ineligible_programs_are_removed_not_ranked():
    # KAUST Academy is for Saudi university students and recent graduates
    found = recommend_programs(field="ml", goal="bootcamp", level="intermediate", status="employee")
    assert all(r["id"] != "KAUST-ACAD-AI" for r in found["results"])


def test_unknown_status_is_undecided_not_false():
    item = manara.ProgramCatalog().get("KSU-MSC-AI")
    assert check_eligibility(item, None) is None
    assert check_eligibility(item, "recent_graduate") is True
    assert check_eligibility(item, "high_school") is False


def test_free_filter_keeps_funded_programs():
    found = recommend_programs(field="cv", goal="degree", level="intermediate", status="recent_graduate", cost="free")
    assert [r["id"] for r in found["results"]] == ["KAUST-MS-CS"]


def test_every_result_carries_a_citation_and_an_official_link():
    found = recommend_programs(field="general", goal="course", level="beginner")
    for r in found["results"]:
        assert r["ref"] and r["url"].startswith("https://")
