# Hermes Local AI Lab

**Portfolio Project for AI Agent Engineer Internship (PropertyLab Technology)**  
**Repository:** [github.com/1abdala/hermes-local-ai-lab](https://github.com/1abdala/hermes-local-ai-lab)

---

## 1. Project Summary & Technology Stack

An open-source, reproducible experimentation lab exploring **local LLM deployment, model benchmarking (local vs. cloud), and task routing** within [Hermes Agent](https://github.com/NousResearch/hermes-agent). 

Designed to answer a core production question for AI engineering teams: *Which personal-assistant and workflow tasks can be offloaded to cost-free, privacy-preserving local models (Qwen via Ollama), and how do we route those tasks without disrupting high-capability cloud agents?*

| Technology | Purpose |
|---|---|
| **Python 3.11** | Core scripting, benchmark runners, and automated scoring engine |
| **Ollama / llama.cpp** | Local model runtime serving OpenAI-compatible REST APIs (`/v1`) |
| **Qwen2.5 (1.5B)** | Open-weight local model evaluated on CPU hardware |
| **Hermes Agent** | Agentic gateway, cron scheduler, and task router |
| **Claude (Opus/Sonnet)** | Hosted cloud baseline model for benchmark comparison |
| **Pytest & Ruff** | Automated test suite (29 tests) and code formatting / linting |
| **Docker (Optional)** | Containerised execution environment for CI/CD and runners |

---

## 2. Architecture & Component Communication

```mermaid
flowchart LR
    subgraph You[Me]
        TG[Telegram]
        WA[WhatsApp]
    end
    subgraph VM["Azure VM / Local Node (2 vCPU, 3.8 GB RAM)"]
        GW[Hermes gateway<br/>chat, tools, skills]
        CRON[Hermes cron scheduler]
        J1[email-watch<br/>every 2 h]
        J2[announcement-digest-local<br/>every 2 h, script-only]
        OLL[(Ollama<br/>qwen2.5:1.5b<br/>/v1 OpenAI-compatible)]
        INBOX[/Enquiries / Inbox<br/>.txt files/]
    end
    CLOUD[(Cloud Model<br/>Claude Opus/Sonnet)]
    GH[(GitHub)]

    TG <--> GW
    WA <--> GW
    GW -- "interactive chat" --> CLOUD
    CRON --> J1 -- agent run --> CLOUD
    CRON --> J2 -- "POST /v1/chat/completions" --> OLL
    INBOX --> J2
    J2 -- delivered digest --> TG
    GW -- deploy keys --> GH
```

- **Interactive Chat & Complex Agents:** Maintained on hosted cloud models for maximum reasoning and tool-calling reliability.
- **Scheduled Digests & Background Triage:** Routed via Hermes script-only cron jobs (`--no-agent`) to the local Ollama endpoint (`http://localhost:11434/v1`), ensuring zero recurring API cost and complete data privacy for routine summaries.

---

## 3. Benchmarks: University Emails vs. Property Enquiries

To demonstrate readiness for PropertyLab's real estate and investment domain, this repository features **two distinct benchmark suites** (40 total synthetic test cases, 20 per suite) evaluated against automated rubric scoring and manual review.

### Suite A: University Student Assistant (20 cases)
- **Tasks:** Announcement summarisation, deadline extraction (JSON), email reply drafting, urgency classification.
- **Key Finding:** Routine summaries work well locally (3/5 usable as-is, minor hallucinations); deadlines and urgency classification require cloud models due to relative date arithmetic errors and false high-urgency triage.

### Suite B: PropertyLab Real Estate Lead Intelligence (20 cases)
- **Tasks:**
  1. **Lead Summarisation (`summarize_lead`):** Extracting budget, location, property type, bedrooms, and timeline from buyer enquiries.
  2. **WhatsApp Reply Generation (`draft_reply`):** Drafting concise, professional agent responses answering price, viewing times, and specs.
  3. **Structured Information Extraction (`extract_lead_info`):** Parsing JSON leads (budgets, locations, MyHome eligibility, freehold preferences).
  4. **Lead Priority Classification (`classify_priority`):** Triage into high, medium, or low priority with transparent reasoning.

---

## 4. Local Model Performance & Hardware Constraints

Evaluated on a constrained CPU-only environment (**2 vCPU AMD EPYC, 3.8 GB RAM, no GPU**):
- **Model:** `qwen2.5:1.5b` (Q4_K_M quantization, ~1 GB on disk).
- **Cold Load Time:** 7.8 s.
- **Memory Footprint:** ~1.1 GB resident RSS (peak 1.18 GB).
- **Throughput:** ~34 tokens/sec prompt processing (uncached), ~14.2 tokens/sec generation.
- **Latency:** ~8–12 s per property enquiry response.

---

## 5. Hermes Routing & Automated Testing

The routing script (`routing/summarize_announcements.py`) implements:
- OpenAI-compatible REST communication via standard library (`urllib.request`).
- State tracking (`announcements_done.json`) to prevent duplicate processing.
- Graceful degradation: if Ollama is offline, it logs a warning and leaves files unprocessed for retry.
- **29 passing unit tests** covering success paths, timeouts, HTTP errors, malformed input, and empty inboxes (`pytest`).

---

## 6. Enterprise Scaling Plan: vLLM & NVIDIA DGX Spark

For production deployments on enterprise hardware (such as PropertyLab's NVIDIA DGX Spark cluster), see [`docs/vllm-dgx-spark-plan.md`](docs/vllm-dgx-spark-plan.md). It details migration to vLLM, PagedAttention, 64K+ context windows, continuous batching, and multi-agent pipeline scaling.

---

## 7. Reproducibility & Setup

See [`docs/setup.md`](docs/setup.md) for step-by-step instructions.

```bash
git clone https://github.com/1abdala/hermes-local-ai-lab.git
cd hermes-local-ai-lab
uv venv -p 3.11 .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m pytest -v
```

---

## 8. Privacy & Security

Every commit is validated by `scripts/scan_secrets.py` (enforced via a git pre-commit hook) to ensure zero exposure of API keys, tokens, emails, phone numbers, or personal metadata.
