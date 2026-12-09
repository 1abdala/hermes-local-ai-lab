"""Hermes cron script: summarise new university announcements with the LOCAL model.

This is the one Hermes task routed to the local endpoint. Hermes runs it on a schedule as a
script-only job (``hermes cron create ... --script ... --no-agent``); whatever it prints is
delivered to the chosen channel (Telegram here). Hermes' main agent, chat and every other job
keep using the cloud model, so no conversation data reaches the local model unless it is put in
the inbox folder below.

How it works:
1. Read ``*.txt`` announcements from the inbox folder that were not summarised before.
2. Send each one to the local OpenAI-compatible endpoint (Ollama ``/v1/chat/completions``).
3. Print the summaries; remember which files were done in a small state file.
4. If the local endpoint is down, print a short notice instead of failing silently, so the
   user knows the summaries are missing (they can then ask the cloud agent instead).

Settings (environment variables, all optional):
    LOCAL_LLM_BASE_URL   default http://127.0.0.1:11434/v1
    LOCAL_LLM_MODEL      default qwen2.5:1.5b
    ANNOUNCE_INBOX       default ~/.hermes/lab/announcements
    ANNOUNCE_STATE       default ~/.hermes/lab/announcements_done.json

Only the standard library is used, because Hermes runs cron scripts with its own Python.
"""

from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path


def get_base_url() -> str:
    return os.environ.get("LOCAL_LLM_BASE_URL", "http://127.0.0.1:11434/v1").rstrip("/")


def get_model() -> str:
    return os.environ.get("LOCAL_LLM_MODEL", "qwen2.5:1.5b")


def get_inbox() -> Path:
    return Path(os.environ.get("ANNOUNCE_INBOX", "~/.hermes/lab/announcements")).expanduser()


def get_state_path() -> Path:
    return Path(
        os.environ.get("ANNOUNCE_STATE", "~/.hermes/lab/announcements_done.json")
    ).expanduser()


# Same instruction as the benchmark's "summarize" task, so the benchmark score applies.
SYSTEM = (
    "You summarise university announcements for a busy student. Write at most 3 bullet "
    "points and at most 60 words in total. Keep every date, time, place and required "
    "action. Do not add information that is not in the announcement."
)


def chat(text: str, timeout: float = 300) -> tuple[str, float]:
    """One request to the OpenAI-compatible endpoint; returns (answer, seconds)."""
    body = json.dumps(
        {
            "model": get_model(),
            "temperature": 0,
            "max_tokens": 200,
            "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": text}],
        }
    ).encode()
    req = urllib.request.Request(
        f"{get_base_url()}/chat/completions",
        data=body,
        headers={
            "Content-Type": "application/json",
            # Ollama ignores the key; OpenAI clients require one
            "Authorization": "Bearer local-no-key",
        },
    )
    t0 = time.perf_counter()
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = json.load(r)
    return data["choices"][0]["message"]["content"].strip(), time.perf_counter() - t0


def main() -> int:
    state_path = get_state_path()
    inbox = get_inbox()
    done = set(json.loads(state_path.read_text())) if state_path.exists() else set()
    new = sorted(p for p in inbox.glob("*.txt") if p.name not in done)
    if not new:
        return 0  # empty stdout = Hermes delivers nothing
    out = [f"📢 {len(new)} new announcement(s), summarised locally by {get_model()}:"]
    for p in new:
        text = p.read_text(encoding="utf-8")
        subject = next(
            (ln[8:].strip() for ln in text.splitlines() if ln.lower().startswith("subject:")),
            p.stem,
        )
        try:
            summary, secs = chat(text)
        except (urllib.error.URLError, TimeoutError, KeyError, ValueError) as exc:
            out.append(
                f"\n⚠️ {subject}: local model unavailable ({type(exc).__name__}); "
                "not summarised. Ask the main agent to summarise it instead."
            )
            continue  # not marked done, so the next run retries it
        out.append(f"\n*{subject}* ({secs:.0f} s)\n{summary}")
        done.add(p.name)
    state_path.parent.mkdir(parents=True, exist_ok=True)
    state_path.write_text(json.dumps(sorted(done)))
    print("\n".join(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
