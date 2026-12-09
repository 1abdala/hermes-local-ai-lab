"""Automatic scoring. Every score is in [0, 1]; the rules are deliberately simple and visible.

* extract_deadlines: F1 between predicted and gold (date, time) pairs, exact match.
  Also reported: whether the reply was valid JSON, and F1 on dates only.
* classify_urgency: 1 if the label matches, else 0 (plus valid-JSON flag).
* summarize: rubric = 0.6 x key-fact coverage + 0.2 x length limit (<= 60 words)
  + 0.2 x "no invented dates" (every date in the summary appears in the announcement).
* draft_reply: rubric = 0.6 x coverage of required points + 0.15 x <= 120 words
  + 0.15 x signed "Alex" + 0.1 x no template placeholders such as "[Your Name]".

Key facts and required points are lists of alternative phrasings matched case-insensitively,
so the rubric measures *whether the information is there*, not writing style. It is a proxy for
human judgment, which is why summaries and replies are also shown side by side in
results/examples.md.
"""

from __future__ import annotations

import json
import re

MONTHS = (
    "january february march april may june july august september october november december"
).split()
_MON = {m[:3]: i + 1 for i, m in enumerate(MONTHS)}
_DATE_RE = re.compile(
    r"\b(\d{1,2})(?:st|nd|rd|th)?\s+(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\b"
    r"|\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+(\d{1,2})(?:st|nd|rd|th)?\b"
    r"|\b(\d{1,2})/(\d{1,2})(?:/\d{2,4})?\b",
    re.I,
)


def parse_json(text: str) -> dict | None:
    """First JSON object in a reply (tolerates ```json fences and text around it)."""
    dec = json.JSONDecoder()
    for m in re.finditer(r"\{", text or ""):
        try:
            obj, _ = dec.raw_decode(text[m.start() :])
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict):
            return obj
    return None


def _norm_time(t: object) -> str | None:
    if t in (None, "", "null", "None"):
        return None
    s = str(t).strip().lower().replace(".", ":")
    m = re.match(r"^(\d{1,2})(?::(\d{2}))?\s*(am|pm)?$", s)
    if not m:
        return s
    h, mi, ap = int(m.group(1)), int(m.group(2) or 0), m.group(3)
    if ap == "pm" and h < 12:
        h += 12
    if ap == "am" and h == 12:
        h = 0
    return f"{h:02d}:{mi:02d}"


def _f1(pred: set, gold: set) -> float:
    if not pred and not gold:
        return 1.0
    if not pred or not gold:
        return 0.0
    tp = len(pred & gold)
    if tp == 0:
        return 0.0
    p, r = tp / len(pred), tp / len(gold)
    return 2 * p * r / (p + r)


def score_deadlines(text: str, gold: list[list]) -> dict:
    data = parse_json(text)
    valid = isinstance(data, dict) and isinstance(data.get("deadlines"), list)
    pred = set()
    if valid:
        for d in data["deadlines"]:
            if isinstance(d, dict) and d.get("date"):
                pred.add((str(d["date"]).strip()[:10], _norm_time(d.get("time"))))
    g = {(d, t) for d, t in gold}
    return {
        "score": _f1(pred, g),
        "valid_json": valid,
        "date_only_f1": _f1({d for d, _ in pred}, {d for d, _ in g}),
        "pred": sorted(pred, key=str),
    }


def score_urgency(text: str, gold: str) -> dict:
    data = parse_json(text)
    label = str((data or {}).get("urgency", "")).strip().lower()
    return {"score": float(label == gold), "valid_json": data is not None, "pred": label}


def covered(text: str, groups: list[list[str]]) -> list[bool]:
    t = (text or "").lower()
    return [any(alt.lower() in t for alt in group) for group in groups]


def dates_in(text: str) -> set[tuple[int, int]]:
    """(month, day) pairs mentioned in text, e.g. '5 January', 'Jan 5', '21/12'."""
    out = set()
    for m in _DATE_RE.finditer(text or ""):
        if m.group(1):
            out.add((_MON[m.group(2).lower()[:3]], int(m.group(1))))
        elif m.group(3):
            out.add((_MON[m.group(3).lower()[:3]], int(m.group(4))))
        else:
            out.add((int(m.group(6)), int(m.group(5))))
    return out


def words(text: str) -> int:
    return len(re.findall(r"\b\w[\w'-]*\b", text or ""))


def score_summary(text: str, source: str, gold_facts: list[list[str]]) -> dict:
    cov = covered(text, gold_facts)
    coverage = sum(cov) / len(cov)
    length_ok = words(text) <= 60
    src_dates = dates_in(source)
    # "5 to 9 January" style ranges: a bare day next to a known month also counts as source
    invented = sorted(d for d in dates_in(text) if d not in src_dates)
    no_new_dates = not invented
    score = 0.6 * coverage + 0.2 * length_ok + 0.2 * no_new_dates
    return {
        "score": score,
        "coverage": coverage,
        "length_ok": length_ok,
        "no_new_dates": no_new_dates,
        "words": words(text),
        "missed": [g[0] for g, ok in zip(gold_facts, cov, strict=True) if not ok],
    }


def score_reply(text: str, gold_must: list[list[str]]) -> dict:
    cov = covered(text, gold_must)
    coverage = sum(cov) / len(cov)
    length_ok = words(text) <= 120
    signed = "alex" in (text or "").lower()[-80:]
    no_placeholder = not re.search(r"\[[^\]]{2,40}\]", text or "")
    score = 0.6 * coverage + 0.15 * length_ok + 0.15 * signed + 0.1 * no_placeholder
    return {
        "score": score,
        "coverage": coverage,
        "length_ok": length_ok,
        "signed": signed,
        "no_placeholder": no_placeholder,
        "words": words(text),
        "missed": [g[0] for g, ok in zip(gold_must, cov, strict=True) if not ok],
    }


def score_case(case: dict, text: str) -> dict:
    """Dispatch to the scorer for the case's task."""
    g = case["gold"]
    if case["task"] == "extract_deadlines":
        return score_deadlines(text, g["deadlines"])
    if case["task"] == "classify_urgency":
        return score_urgency(text, g["urgency"])
    if case["task"] == "summarize":
        return score_summary(text, case["input"], g["facts"])
    if case["task"] == "draft_reply":
        return score_reply(text, g["must"])
    raise ValueError(case["task"])
