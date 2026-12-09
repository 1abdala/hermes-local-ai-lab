"""Measure the local model on this machine: load time, speed, response time and RAM.

Steps:
1. Unload the model, then send one short prompt: Ollama's ``load_duration`` for that call is
   the cold load time (reading the weights from disk into RAM).
2. Send the same medium prompt 3 times with the model loaded (warm) and report
   prompt-processing speed (tokens/s), generation speed (tokens/s) and total response time.
3. Sample the runner's resident memory (RSS) the whole time; report idle-after-load and peak.

Writes ``results/local_model_metrics.json``.

Usage: python -m benchmark.measure_local --model qwen2.5:1.5b
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import statistics as st
import time
from pathlib import Path

import httpx

from benchmark.run_benchmark import PeakRss, runner_rss_mb
from benchmark.tasks import SYSTEM, load_prompts

RESULTS = Path(__file__).resolve().parents[1] / "results"


def call(client: httpx.Client, base: str, model: str, system: str, user: str) -> dict:
    t0 = time.perf_counter()
    r = client.post(
        f"{base}/api/chat",
        json={
            "model": model,
            "stream": False,
            "keep_alive": "30m",
            "options": {"temperature": 0, "num_ctx": 4096, "num_predict": 200},
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
        },
    )
    r.raise_for_status()
    d = r.json()
    d["wall_s"] = time.perf_counter() - t0
    return d


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--model", default="qwen2.5:1.5b")
    p.add_argument("--base-url", default="http://127.0.0.1:11434")
    a = p.parse_args()
    client = httpx.Client(timeout=600)
    base = a.base_url.rstrip("/")

    client.post(f"{base}/api/generate", json={"model": a.model, "keep_alive": 0})  # unload
    time.sleep(3)
    sampler = PeakRss()
    sampler.start()

    cold = call(client, base, a.model, "Reply with one word.", "Say OK.")
    idle_rss = runner_rss_mb()
    case = next(c for c in load_prompts() if c["id"] == "S2")
    warm = [call(client, base, a.model, SYSTEM["summarize"], case["input"]) for _ in range(3)]
    peak = sampler.stop()

    def rate(n: int, ns: int) -> float:
        return n / (ns / 1e9)

    metrics = {
        "model": a.model,
        "host": f"{platform.system()} {platform.release()}, {os.cpu_count()} vCPU, no GPU",
        "cold_load_s": round(cold["load_duration"] / 1e9, 2),
        "cold_first_reply_wall_s": round(cold["wall_s"], 2),
        "warm_prompt_tokens": warm[0]["prompt_eval_count"],
        "warm_output_tokens_mean": round(st.mean(w["eval_count"] for w in warm), 1),
        # only run 1 processes the whole prompt; runs 2-3 reuse Ollama's prompt cache
        "prompt_tokens_per_s_uncached": round(
            rate(warm[0]["prompt_eval_count"], warm[0]["prompt_eval_duration"]), 1
        ),
        "prompt_tokens_evaluated_per_run": [w["prompt_eval_count"] for w in warm],
        "prompt_eval_s_per_run": [round(w["prompt_eval_duration"] / 1e9, 2) for w in warm],
        "gen_tokens_per_s": round(
            st.mean(rate(w["eval_count"], w["eval_duration"]) for w in warm), 1
        ),
        "warm_response_s_mean": round(st.mean(w["wall_s"] for w in warm), 2),
        "warm_response_s_runs": [round(w["wall_s"], 2) for w in warm],
        "runner_rss_after_load_mb": round(idle_rss),
        "runner_rss_peak_mb": round(peak),
        "note": "Runs 2-3 hit Ollama's prompt cache, so a new email is closer to run 1.",
    }
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "local_model_metrics.json").write_text(json.dumps(metrics, indent=2) + "\n")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
