# Benchmark summary

- **local**: qwen2.5:1.5b (Ollama, local); finished 2026-12-09 04:05:04 UTC; runner peak RAM 1162 MB
- **cloud**: claude-opus-5-5 (cloud, Claude Code CLI); finished 2026-12-09 03:50:16 UTC

Quality is 0-1 (see `benchmark/scoring.py`). Time is wall-clock seconds per prompt on this machine (2 vCPU, no GPU, for local; network round trip for cloud). Cost for cloud is the CLI's API-list-price estimate.

| Task | Quality local | Quality cloud | Time local (s) | Time cloud (s) | Valid JSON local | Cost cloud (USD, 5 prompts) |
|---|---|---|---|---|---|---|
| Summarise announcement | 0.94 | 1.00 | 10.6 | 4.4 | - | 0.066 |
| Extract deadlines | 0.76 | 1.00 | 10.7 | 2.8 | 5/5 | 0.046 |
| Draft reply | 0.97 | 1.00 | 7.8 | 3.3 | - | 0.045 |
| Classify urgency | 0.40 | 1.00 | 4.9 | 2.4 | 5/5 | 0.036 |
| **All 20** | 0.77 | 1.00 | 8.5 | 3.2 | 10/10 | 0.193 |

Local generation speed: 14.2 tokens/s (mean over prompts, decode only, from Ollama's eval_count / eval_duration).
