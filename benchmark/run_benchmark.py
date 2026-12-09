"""Run the fictional prompts through the local and/or the cloud model.

Writes one JSON line per (case, backend) to ``results/raw_<backend>.jsonl`` with the answer
text and measurements. Scoring and the report are separate steps (``make_report.py``), so a
slow local run never has to be repeated just to change the report.

Usage:
    python -m benchmark.run_benchmark --backend local --model qwen2.5:1.5b
    python -m benchmark.run_benchmark --backend cloud --model claude-opus-5-5
    python -m benchmark.run_benchmark --backend local --model qwen2.5:1.5b --suite property
"""

from __future__ import annotations

import argparse
import json
import platform
import threading
import time
from pathlib import Path

from benchmark.backends import ClaudeCliBackend, OllamaBackend
from benchmark.tasks import build_messages, load_prompts, load_property_prompts

RESULTS = Path(__file__).resolve().parents[1] / "results"


def runner_rss_mb() -> float:
    """Resident memory of the Ollama model runner (llama-server) in MB, 0 if not running."""
    total = 0
    for proc in Path("/proc").iterdir():
        if not proc.name.isdigit():
            continue
        try:
            if (proc / "comm").read_text().strip() not in {"llama-server", "ollama_llama_se"}:
                continue
            for line in (proc / "status").read_text().splitlines():
                if line.startswith("VmRSS:"):
                    total += int(line.split()[1])
        except OSError:
            continue
    return total / 1024


class PeakRss(threading.Thread):
    """Samples the runner's memory every 0.5 s and keeps the maximum."""

    def __init__(self) -> None:
        super().__init__(daemon=True)
        self.peak, self._halt = 0.0, threading.Event()

    def run(self) -> None:
        while not self._halt.is_set():
            self.peak = max(self.peak, runner_rss_mb())
            time.sleep(0.5)

    def stop(self) -> float:
        self._halt.set()
        self.join(timeout=2)
        return self.peak


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--backend", choices=["local", "cloud"], required=True)
    p.add_argument("--model", required=True)
    p.add_argument(
        "--suite",
        choices=["university", "property"],
        default="university",
        help="Which benchmark suite to run",
    )
    p.add_argument("--ids", nargs="*", help="only these case ids")
    a = p.parse_args()

    backend = OllamaBackend(a.model) if a.backend == "local" else ClaudeCliBackend(a.model)
    if a.suite == "property":
        cases = [c for c in load_property_prompts() if not a.ids or c["id"] in a.ids]
        out_path = RESULTS / f"raw_{a.backend}_property.jsonl"
        meta_path = RESULTS / f"meta_{a.backend}_property.json"
    else:
        cases = [c for c in load_prompts() if not a.ids or c["id"] in a.ids]
        out_path = RESULTS / f"raw_{a.backend}.jsonl"
        meta_path = RESULTS / f"meta_{a.backend}.json"
    RESULTS.mkdir(exist_ok=True)
    sampler = PeakRss() if a.backend == "local" else None
    if sampler:
        sampler.start()
    print(f"{backend.label}: {len(cases)} cases ({a.suite}) -> {out_path.name}")
    with open(out_path, "w", encoding="utf-8") as f:
        for case in cases:
            system, user = build_messages(case)
            res = backend.chat(system, user)
            row = {
                "id": case["id"],
                "task": case["task"],
                "backend": a.backend,
                "model": a.model,
                "suite": a.suite,
                **res.to_dict(),
            }
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
            f.flush()
            status = "ERROR " + res.error if res.error else f"{res.wall_s:6.1f}s"
            print(f"  {case['id']:<3} {case['task']:<18} {status}  out_tokens={res.output_tokens}")
    meta = {
        "backend": a.backend,
        "label": backend.label,
        "model": a.model,
        "suite": a.suite,
        "host": f"{platform.system()} {platform.release()}",
        "finished": time.strftime("%Y-%m-%d %H:%M:%S %Z"),
    }
    if sampler:
        meta["runner_peak_rss_mb"] = round(sampler.stop(), 1)
    meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(json.dumps(meta))


if __name__ == "__main__":
    main()
