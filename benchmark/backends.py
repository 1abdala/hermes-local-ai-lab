"""The two backends being compared.

* ``OllamaBackend``: a local model served by Ollama on this machine. The native ``/api/chat``
  endpoint is used for the benchmark because it reports load time, prompt and generation token
  counts and durations (the OpenAI-compatible ``/v1`` endpoint, used for routing, does not).
* ``ClaudeCliBackend``: the cloud model Hermes normally uses (Claude via the Claude Code CLI on
  a subscription). Called with no tools and a custom system prompt so the request contains
  little beyond the benchmark prompt. The CLI reports token usage and ``total_cost_usd``, its
  own API-list-price estimate; on a subscription the marginal cost is not billed per call.
"""

from __future__ import annotations

import json
import subprocess
import tempfile
import time
from dataclasses import asdict, dataclass

import httpx


@dataclass
class Result:
    """One model answer plus measurements (no account data is stored)."""

    text: str
    wall_s: float
    input_tokens: int | None = None
    output_tokens: int | None = None
    gen_tokens_per_s: float | None = None
    load_s: float | None = None
    cost_usd: float | None = None
    error: str | None = None

    def to_dict(self) -> dict:
        return asdict(self)


class OllamaBackend:
    name = "local"

    def __init__(
        self,
        model: str,
        base_url: str = "http://127.0.0.1:11434",
        num_ctx: int = 4096,
        max_tokens: int = 400,
        timeout: float = 600,
    ) -> None:
        self.model, self.base_url = model, base_url.rstrip("/")
        self.options = {"temperature": 0, "num_ctx": num_ctx, "num_predict": max_tokens}
        self.client = httpx.Client(timeout=timeout)

    @property
    def label(self) -> str:
        return f"{self.model} (Ollama, local)"

    def unload(self) -> None:
        """Remove the model from memory so the next call measures a cold load."""
        self.client.post(
            f"{self.base_url}/api/generate", json={"model": self.model, "keep_alive": 0}
        )

    def chat(self, system: str, user: str) -> Result:
        t0 = time.perf_counter()
        try:
            r = self.client.post(
                f"{self.base_url}/api/chat",
                json={
                    "model": self.model,
                    "stream": False,
                    "keep_alive": "30m",
                    "options": self.options,
                    "messages": [
                        {"role": "system", "content": system},
                        {"role": "user", "content": user},
                    ],
                },
            )
            r.raise_for_status()
            d = r.json()
        except Exception as exc:
            return Result("", time.perf_counter() - t0, error=f"{type(exc).__name__}: {exc}")
        wall = time.perf_counter() - t0
        ev_n, ev_ns = d.get("eval_count"), d.get("eval_duration")
        return Result(
            text=d["message"]["content"],
            wall_s=wall,
            input_tokens=d.get("prompt_eval_count"),
            output_tokens=ev_n,
            gen_tokens_per_s=(ev_n / (ev_ns / 1e9)) if ev_n and ev_ns else None,
            load_s=(d.get("load_duration") or 0) / 1e9,
            cost_usd=0.0,
        )


class ClaudeCliBackend:
    name = "cloud"

    def __init__(
        self, model: str = "claude-opus-5-5", cli: str = "claude", timeout: float = 300
    ) -> None:
        self.model, self.cli, self.timeout = model, cli, timeout
        self.workdir = tempfile.mkdtemp(prefix="bench-cloud-")  # empty dir: no project files

    @property
    def label(self) -> str:
        return f"{self.model} (cloud, Claude Code CLI)"

    def chat(self, system: str, user: str) -> Result:
        cmd = [
            self.cli,
            "-p",
            user,
            "--output-format",
            "json",
            "--model",
            self.model,
            "--system-prompt",
            system,
            "--tools",
            "",
            "--no-session-persistence",
        ]
        t0 = time.perf_counter()
        try:
            out = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=self.timeout,
                cwd=self.workdir,
                check=False,
            )
            d = json.loads(out.stdout)
        except Exception as exc:
            return Result("", time.perf_counter() - t0, error=f"{type(exc).__name__}: {exc}")
        wall = time.perf_counter() - t0
        if d.get("is_error"):
            return Result("", wall, error=str(d.get("result"))[:200])
        u = d.get("usage") or {}
        inp = sum(
            u.get(k) or 0
            for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")
        )
        out_tok = u.get("output_tokens")
        api_s = (d.get("duration_api_ms") or 0) / 1000
        return Result(
            text=d.get("result", ""),
            wall_s=wall,
            input_tokens=inp,
            output_tokens=out_tok,
            gen_tokens_per_s=(out_tok / api_s) if out_tok and api_s else None,
            cost_usd=d.get("total_cost_usd"),
        )
