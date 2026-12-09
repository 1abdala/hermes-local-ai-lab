"""Task definitions: the system prompt and user message for each benchmark task type.

Both models get exactly the same messages, so differences come from the model, not the prompt.
"""

from __future__ import annotations

import json
from pathlib import Path

PROMPTS_FILE = Path(__file__).with_name("prompts.jsonl")
PROPERTY_PROMPTS_FILE = Path(__file__).with_name("property_prompts.jsonl")

SYSTEM = {
    "summarize": (
        "You summarise university announcements for a busy student. Write at most 3 bullet "
        "points and at most 60 words in total. Keep every date, time, place and required "
        "action. Do not add information that is not in the announcement."
    ),
    "extract_deadlines": (
        "Extract every deadline from the email. Reply with JSON only, no other text: "
        '{"deadlines": [{"item": "...", "date": "YYYY-MM-DD", "time": "HH:MM or null"}]}. '
        'Use 24-hour time and null when no time is given. Resolve relative dates ("this '
        'Friday", "in two weeks") using the email\\\'s Date header. If a deadline was moved, '
        "give only the new one. Start dates of events are not deadlines. If there are no "
        'deadlines, reply {"deadlines": []}.'
    ),
    "draft_reply": (
        "You draft short, polite email replies for the student Alex Tan. Follow the intent "
        "exactly, keep it under 120 words, do not invent facts, attachments or links, and sign "
        "off as Alex Tan. Reply with the email body only."
    ),
    "classify_urgency": (
        "Classify how urgently the student must act on this email. "
        "high = action needed within 48 hours of the email date, or a serious consequence "
        "soon; medium = action needed, but the deadline is more than 48 hours away; "
        "low = informational, no action needed. Reply with JSON only, no other text: "
        '{"urgency": "high|medium|low", "reason": "one short sentence"}'
    ),
    "summarize_lead": (
        "You summarise a property buyer's enquiry for a busy agent. Write at most 3 bullet "
        "points and at most 60 words in total. Keep every budget figure, location, property "
        "type, bedroom count, timeline and special requirement. Do not add information that is "
        "not in the enquiry."
    ),
    "extract_lead_info": (
        "Extract structured lead information from the property enquiry. Reply with JSON only, "
        "no other text. Extract: budget_min (int, MYR), budget_max (int, MYR), location (list "
        "of strings), property_type (list of strings), bedrooms (int or list of ints), "
        "timeline (YYYY-MM-DD or null), freehold_preferred (bool), first_time_buyer (bool), "
        "myhome_eligible (bool), nationality (string), and any optional fields present "
        "(bathrooms, leasehold_min_years, target_yield, land_size_sqft_min, zoning, scheme). "
        "If a field is not mentioned, use null or empty list as appropriate."
    ),
    "classify_priority": (
        "Classify the lead priority for a property agent. high = ready to transact within 2 "
        "months, clear budget, pre-approved or strong profile; medium = serious but needs "
        "more time, comparisons, or financing guidance; low = early research, vague "
        "requirements, no timeline. Reply with JSON only, no other text: "
        '{"priority": "high|medium|low", "reason": "one short sentence"}'
    ),
}


def load_prompts(path: Path = PROMPTS_FILE) -> list[dict]:
    """The 20 fictional test cases (one JSON object per line)."""
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def load_property_prompts(path: Path = PROPERTY_PROMPTS_FILE) -> list[dict]:
    """The 20 fictional property test cases (one JSON object per line)."""
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def build_messages(case: dict) -> tuple[str, str]:
    """``(system_prompt, user_message)`` for one test case."""
    user = case["input"]
    if case["task"] == "draft_reply":
        user = f"Email to reply to:\n{case['input']}\n\nIntent: {case['intent']}"
    return SYSTEM[case["task"]], user
