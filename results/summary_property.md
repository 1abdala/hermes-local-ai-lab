# Benchmark summary (property suite)

- **local**: qwen2.5:1.5b (Ollama, local); finished 2026-12-09 06:03:59 UTC; runner peak RAM 1183 MB
- **cloud**: claude-opus-5-5 (cloud, Claude Code CLI); finished 2026-12-09 06:04:40 UTC

Quality is 0-1 (see `benchmark/scoring.py`). Time is wall-clock seconds per prompt on this machine (2 vCPU, no GPU, for local; network round trip for cloud). Cost for cloud is the CLI's API-list-price estimate.

| Task | Quality local | Quality cloud | Time local (s) | Time cloud (s) | Valid JSON local | Cost cloud (USD, 5 prompts) |
|---|---|---|---|---|---|---|
| Summarise lead enquiry | 0.95 | 0.00 | 10.4 | 1.9 | - | 0.000 |
| Extract lead info | 0.56 | 0.00 | 15.5 | 1.7 | 5/5 | 0.000 |
| Draft WhatsApp reply | 0.91 | 0.00 | 11.8 | 1.8 | - | 0.000 |
| Classify lead priority | 0.40 | 0.00 | 4.7 | 1.8 | 5/5 | 0.000 |
| **All 20** | 0.70 | 0.00 | 10.6 | 1.8 | 10/10 | 0.000 |

Local generation speed: 14.2 tokens/s (mean over prompts, decode only, from Ollama's eval_count / eval_duration).
