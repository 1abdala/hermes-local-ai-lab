# Project Demo Script & Walkthrough (60–90 Seconds)

This script guides a 60–90 second technical video demonstration for the **PropertyLab AI Agent Engineer Internship** interview.

## Video Outline

### 1. Introduction (0:00 – 0:15)
- **Visual:** Show terminal running `git remote -v` and repository `https://github.com/1abdala/hermes-local-ai-lab`.
- **Narration:** *"Hi, I'm Abdalla Hashim. This is my Hermes Local AI Lab project, built to evaluate local LLM inference, benchmarking, and task routing for property tech workflows."*

### 2. Local Model & Benchmark Execution (0:15 – 0:45)
- **Visual:** Show running the benchmark suite:
  ```bash
  python -m benchmark.run_benchmark --backend local --model qwen2.5:1.5b --suite property
  ```
- **Narration:** *"Running entirely on a CPU-only environment with Ollama, we benchmark Qwen2.5 1.5B against cloud models across 4 property-industry tasks: lead summarisation, WhatsApp reply generation, structured information extraction, and lead priority classification. Scoring uses automated rules and unit tests."*

### 3. Hermes Local Routing Workflow (0:45 – 1:15)
- **Visual:** Show `routing/summarize_announcements.py` configuration in `~/.hermes/config.yaml` and running a cron job:
  ```bash
  hermes cron run <job-id>
  ```
- **Narration:** *"For production automation, Hermes routes scheduled background tasks—like lead digests and announcement summaries—to the local OpenAI-compatible endpoint, while interactive chat remains on high-capability cloud models. If the local endpoint is ever offline, it gracefully falls back and logs a warning."*

### 4. Conclusion & Scaling Plan (1:15 – 1:30)
- **Visual:** Open `docs/vllm-dgx-spark-plan.md`.
- **Narration:** *"While this baseline runs on CPU RAM, my vLLM deployment plan details how we scale this architecture to enterprise NVIDIA DGX hardware with PagedAttention and 64K context windows. Thank you!"*
