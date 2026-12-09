"""Scoring rules on tiny hand-checked examples."""

import json

import pytest

from benchmark.scoring import (
    dates_in,
    parse_json,
    score_deadlines,
    score_lead_info,
    score_priority,
    score_reply,
    score_summary,
    score_urgency,
)
from benchmark.tasks import build_messages, load_prompts, load_property_prompts


def test_twenty_prompts_five_per_task() -> None:
    cases = load_prompts()
    assert len(cases) == 20 and len({c["id"] for c in cases}) == 20
    for task in ("summarize", "extract_deadlines", "draft_reply", "classify_urgency"):
        assert sum(c["task"] == task for c in cases) == 5
    system, user = build_messages(next(c for c in cases if c["task"] == "draft_reply"))
    assert "Intent:" in user and "Alex Tan" in system


def test_property_twenty_prompts_five_per_task() -> None:
    cases = load_property_prompts()
    assert len(cases) == 20 and len({c["id"] for c in cases}) == 20
    for task in ("summarize_lead", "extract_lead_info", "draft_reply", "classify_priority"):
        assert sum(c["task"] == task for c in cases) == 5


def test_parse_json_with_fences() -> None:
    assert parse_json('Sure!\n```json\n{"a": 1}\n```') == {"a": 1}
    assert parse_json("no json") is None


def test_deadlines_exact_and_time_normalisation() -> None:
    gold = [["2026-12-22", "17:00"], ["2026-12-30", "23:59"]]
    text = (
        '{"deadlines": [{"item":"poster","date":"2026-12-22","time":"5:00 PM"},'
        '{"item":"logbook","date":"2026-12-30","time":"23:59"}]}'
    )
    assert score_deadlines(text, gold)["score"] == 1.0


def test_deadlines_partial_and_trap() -> None:
    gold = [["2026-12-22", "17:00"], ["2026-12-30", "23:59"]]
    # included the old (moved) deadline and missed the logbook: P=1/2, R=1/2 -> F1=0.5
    text = '{"deadlines": [{"date":"2026-12-15","time":null},{"date":"2026-12-22","time":"17:00"}]}'
    r = score_deadlines(text, gold)
    assert r["score"] == pytest.approx(0.5) and r["valid_json"]


def test_deadlines_empty_gold() -> None:
    assert score_deadlines('{"deadlines": []}', [])["score"] == 1.0
    assert score_deadlines("I found no deadlines.", [])["valid_json"] is False


def test_urgency() -> None:
    assert score_urgency('{"urgency": "High", "reason": "x"}', "high")["score"] == 1.0
    assert score_urgency('{"urgency": "low"}', "high")["score"] == 0.0


def test_priority() -> None:
    assert score_priority('{"priority": "High", "reason": "x"}', "high")["score"] == 1.0
    assert score_priority('{"priority": "low"}', "high")["score"] == 0.0


def test_dates_in_formats() -> None:
    assert dates_in("by 5 January, Jan 23rd and 21/12/2026") == {(1, 5), (1, 23), (12, 21)}


def test_summary_rubric() -> None:
    src = "The exam is on 12 January in Hall B. Bring a calculator."
    facts = [["12 january", "12 jan"], ["hall b"], ["calculator"]]
    good = score_summary("- Exam 12 Jan, Hall B\n- Bring calculator", src, facts)
    assert good["score"] == pytest.approx(1.0)
    bad = score_summary("- Exam on 14 January", src, facts)  # invented date, 0 facts
    assert bad["no_new_dates"] is False and bad["score"] == pytest.approx(0.2)


def test_reply_rubric() -> None:
    must = [["thursday"], ["online", "in person"]]
    r = score_reply("Dear Mei, Thursday works. Is it online?\n\nBest regards,\nAlex Tan", must)
    assert r["score"] == pytest.approx(1.0)
    r2 = score_reply("Thursday is fine.\n[Your Name]", must)
    assert r2["coverage"] == 0.5 and not r2["signed"] and not r2["no_placeholder"]


def test_lead_info_exact_match() -> None:
    gold = {
        "budget_min": 600000,
        "budget_max": 750000,
        "location": ["bangsar"],
        "property_type": ["condo"],
        "bedrooms": 2,
        "timeline": "2027-03-31",
        "freehold_preferred": True,
        "first_time_buyer": True,
        "myhome_eligible": True,
        "nationality": "malaysian",
    }
    text = json.dumps(gold)
    r = score_lead_info(text, gold)
    assert r["score"] == 1.0 and r["valid_json"]


def test_lead_info_partial_match() -> None:
    gold = {
        "budget_min": 600000,
        "budget_max": 750000,
        "location": ["bangsar"],
        "property_type": ["condo"],
        "bedrooms": 2,
        "timeline": "2027-03-31",
        "freehold_preferred": True,
        "first_time_buyer": True,
        "myhome_eligible": True,
        "nationality": "malaysian",
    }
    # Missing some fields, wrong budget_max
    text = (
        '{"budget_min": 600000, "budget_max": 800000, "location": ["bangsar"], '
        '"property_type": ["condo"], "bedrooms": 2, "timeline": "2027-03-31", '
        '"freehold_preferred": true, "first_time_buyer": true, '
        '"myhome_eligible": true, "nationality": "malaysian"}'
    )
    r = score_lead_info(text, gold)
    assert r["score"] == pytest.approx(0.9)  # 10 fields, budget_max wrong


def test_lead_info_list_matching() -> None:
    gold = {
        "location": ["bangsar", "klcc"],
        "property_type": ["condo"],
        "bedrooms": [2, 3],
        "nationality": "malaysian",
    }
    # Order shouldn't matter
    text = (
        '{"location": ["klcc", "bangsar"], "property_type": ["condo"], '
        '"bedrooms": [3, 2], "nationality": "malaysian"}'
    )
    r = score_lead_info(text, gold)
    assert r["score"] == 1.0


def test_lead_info_invalid_json() -> None:
    r = score_lead_info("not json", {})
    assert r["score"] == 0.0 and not r["valid_json"]
