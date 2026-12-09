"""Score the raw runs and write the results tables.

Reads ``results/raw_local.jsonl`` and ``results/raw_cloud.jsonl`` (university suite) and
``results/raw_local_property.jsonl`` and ``results/raw_cloud_property.jsonl`` (property suite)
and writes:

* ``results/scores.csv`` / ``results/scores_property.csv``: one row per (case, backend) with
  every measurement and score
* ``results/summary.md`` / ``results/summary_property.md``: per-task averages for both backends
* ``results/examples.md`` / ``results/examples_property.md``: answers side by side

Usage: python -m benchmark.make_report [--suite university|property|both]
"""

from __future__ import annotations

import argparse
import csv
import json
import statistics as st
from pathlib import Path

from benchmark.scoring import score_case
from benchmark.tasks import load_prompts, load_property_prompts

RESULTS = Path(__file__).resolve().parents[1] / "results"

UNI_TASKS = ["summarize", "extract_deadlines", "draft_reply", "classify_urgency"]
UNI_TASK_NAMES = {
    "summarize": "Summarise announcement",
    "extract_deadlines": "Extract deadlines",
    "draft_reply": "Draft reply",
    "classify_urgency": "Classify urgency",
}

PROP_TASKS = ["summarize_lead", "extract_lead_info", "draft_reply", "classify_priority"]
PROP_TASK_NAMES = {
    "summarize_lead": "Summarise lead enquiry",
    "extract_lead_info": "Extract lead info",
    "draft_reply": "Draft WhatsApp reply",
    "classify_priority": "Classify lead priority",
}


def load_raw(backend: str, suite: str) -> dict[str, dict]:
    suffix = "_property" if suite == "property" else ""
    path = RESULTS / f"raw_{backend}{suffix}.jsonl"
    if not path.exists():
        return {}
    with open(path, encoding="utf-8") as f:
        return {r["id"]: r for r in map(json.loads, f) if r}


def _mean(xs: list) -> float | None:
    xs = [x for x in xs if x is not None]
    return st.mean(xs) if xs else None


def _fmt(x: float | None, nd: int = 2, suffix: str = "") -> str:
    return "n/a" if x is None else f"{x:.{nd}f}{suffix}"


def generate_report(suite: str) -> None:
    if suite == "university":
        cases = load_prompts()
        tasks = UNI_TASKS
        task_names = UNI_TASK_NAMES
        suffix = ""
    else:
        cases = load_property_prompts()
        tasks = PROP_TASKS
        task_names = PROP_TASK_NAMES
        suffix = "_property"

    raw = {b: load_raw(b, suite) for b in ("local", "cloud")}
    meta = {
        b: json.loads(p.read_text())
        for b in raw
        if (p := RESULTS / f"meta_{b}{suffix}.json").exists()
    }
    rows = []
    for case in cases:
        for backend, runs in raw.items():
            r = runs.get(case["id"])
            if not r:
                continue
            s = score_case(case, r["text"]) if not r.get("error") else {"score": 0.0}
            rows.append(
                {
                    "id": case["id"],
                    "task": case["task"],
                    "backend": backend,
                    "model": r["model"],
                    "score": round(s["score"], 3),
                    "valid_json": s.get("valid_json"),
                    "wall_s": round(r["wall_s"], 2),
                    "input_tokens": r.get("input_tokens"),
                    "output_tokens": r.get("output_tokens"),
                    "gen_tokens_per_s": round(r["gen_tokens_per_s"], 1)
                    if r.get("gen_tokens_per_s")
                    else None,
                    "cost_usd": r.get("cost_usd"),
                    "error": r.get("error"),
                    "details": json.dumps(
                        {k: v for k, v in s.items() if k != "score"}, default=str
                    ),
                }
            )

    # scores CSV
    csv_path = RESULTS / f"scores{suffix}.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    # summary table
    present = [b for b in ("local", "cloud") if raw[b]]
    lines = [f"# Benchmark summary ({suite} suite)", ""]
    for b in present:
        m = meta.get(b, {})
        lines.append(
            f"- **{b}**: {m.get('label', b)}; finished {m.get('finished', '?')}"
            + (
                f"; runner peak RAM {m['runner_peak_rss_mb']:.0f} MB"
                if m.get("runner_peak_rss_mb")
                else ""
            )
        )
    lines += [
        "",
        "Quality is 0-1 (see `benchmark/scoring.py`). Time is wall-clock seconds per "
        "prompt on this machine (2 vCPU, no GPU, for local; network round trip for "
        "cloud). Cost for cloud is the CLI's API-list-price estimate.",
        "",
        "| Task | Quality local | Quality cloud | Time local (s) | Time cloud (s) "
        "| Valid JSON local | Cost cloud (USD, 5 prompts) |",
        "|---|---|---|---|---|---|---|",
    ]

    def pick(task: str | None, backend: str, key: str) -> list:
        return [
            r[key] for r in rows if r["backend"] == backend and (task is None or r["task"] == task)
        ]

    for task in [*tasks, None]:
        name = task_names.get(task, f"**All {len(cases)}**")
        vj = [v for v in pick(task, "local", "valid_json") if v is not None]
        cost = sum(c or 0 for c in pick(task, "cloud", "cost_usd"))
        lines.append(
            f"| {name} | {_fmt(_mean(pick(task, 'local', 'score')))} "
            f"| {_fmt(_mean(pick(task, 'cloud', 'score')))} "
            f"| {_fmt(_mean(pick(task, 'local', 'wall_s')), 1)} "
            f"| {_fmt(_mean(pick(task, 'cloud', 'wall_s')), 1)} "
            f"| {f'{sum(vj)}/{len(vj)}' if vj else '-'} | {cost:.3f} |"
        )
    tps = _mean(pick(None, "local", "gen_tokens_per_s"))
    lines += [
        "",
        f"Local generation speed: {_fmt(tps, 1)} tokens/s (mean over prompts, "
        "decode only, from Ollama's eval_count / eval_duration).",
    ]
    (RESULTS / f"summary{suffix}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # side-by-side examples
    ex = [
        f"# Answers side by side ({suite} suite)",
        "",
        "All inputs are fictional. Scores come from `benchmark/scoring.py`.",
        "",
    ]
    for case in cases:
        ex += [
            f"## {case['id']} · {task_names[case['task']]}",
            "",
            "<details><summary>Input</summary>",
            "",
            "```text",
            case["input"],
            "```",
            *([f"Intent: {case['intent']}"] if case.get("intent") else []),
            "</details>",
            "",
        ]
        for b in present:
            r = raw[b].get(case["id"])
            if not r:
                continue
            sc = next(x for x in rows if x["id"] == case["id"] and x["backend"] == b)
            ex += [
                f"**{b}** ({r['model']}) · score {sc['score']:.2f} · {r['wall_s']:.1f} s",
                "",
                "```text",
                (r["text"] or f"ERROR: {r.get('error')}").strip(),
                "```",
                "",
            ]
    (RESULTS / f"examples{suffix}.md").write_text("\n".join(ex), encoding="utf-8")
    print((RESULTS / f"summary{suffix}.md").read_text())


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--suite", choices=["university", "property", "both"], default="both")
    a = p.parse_args()
    if a.suite in ("university", "both"):
        generate_report("university")
    if a.suite in ("property", "both"):
        generate_report("property")


if __name__ == "__main__":
    main()
