# Hermes Local AI Lab

An honest, reproducible experiment: **which of my personal-assistant tasks can a small local
model handle, and how do I route just those tasks to it while everything else stays on a cloud
model?**

I run [Hermes Agent](https://github.com/NousResearch/hermes-agent) as my personal assistant.
This repo benchmarks a local Qwen model (served by Ollama on the same machine) against the
cloud model Hermes normally uses, on 20 *fictional* student-email tasks, and then routes one
Hermes task to the local OpenAI-compatible endpoint.

> **Hardware is the main limitation:** everything runs on a 2-vCPU cloud VM with 3.8 GB RAM
> and **no GPU**, so the local model is a 1.5B-parameter one. The results describe *this* setup,
> not what a 7B-32B Qwen model on a GPU with vLLM would do. See [Limitations](#limitations).

## Results in short

| | Local `qwen2.5:1.5b` (Ollama, CPU) | Cloud `claude-opus-5-5` |
|---|---|---|
| Summaries usable as is (manual check) | 3/5 | 5/5 |
| Reply drafts usable as is (manual check) | 3/5 | 5/5 |
| Deadline extraction (exact date+time F1) | 0.76 | 1.00 |
| Urgency classification (accuracy) | 0.40 (labelled *everything* "high") | 1.00 |
| Mean time per prompt | 8.5 s | 3.2 s |
| Cost for the 20 prompts | $0 extra (VM already running) | ≈ $0.19 at API list prices* |
| RAM | ≈ 1.1 GB (runner peak 1.16 GB) | none locally |

\* Estimate reported by the Claude Code CLI (`total_cost_usd`). My Hermes uses a Claude
subscription, so these calls are not billed per request; the number shows what the same calls
would cost on the pay-per-token API.

**Conclusion:** routine *summaries* can move to the local model, with a link to the original so
mistakes can be caught; *reply drafts* are acceptable only as drafts a human edits. *Deadline
extraction* and *urgency triage* must stay on the cloud model: the local model resolved
relative dates wrongly and labelled a club newsletter "high urgency". Details in
[Conclusion](#conclusion-which-tasks-can-move-to-local).

## What Hermes does for me

Hermes is an open-source AI agent that runs 24/7 on the VM and talks to me through chat apps.
In plain language, it:

- **Chats on Telegram** (main channel) and **WhatsApp** (backup), including voice notes, which
  it transcribes locally with Whisper.
- **Watches my email**: a scheduled job (set up, not yet run at the time of writing) checks
  my inbox every 2 hours, read-only, and alerts me on Telegram when something important
  arrives (deadlines, interviews, university notices).
  It never sends or deletes mail without my explicit OK.
- **Helps with job hunting**: a daily internship digest and tailored CVs.
- **Builds and pushes code** to GitHub, using one deploy key per repository (this repo included).
- **Runs scheduled jobs** (cron) and reusable **skills** (step-by-step procedures it loads when
  relevant).

There is no university LMS integration. All the data in this repo is fictional.

## Architecture

```mermaid
flowchart LR
    subgraph You[Me]
        TG[Telegram]
        WA[WhatsApp]
    end
    subgraph VM["Azure VM: 2 vCPU, 3.8 GB RAM, no GPU"]
        GW[Hermes gateway<br/>chat, tools, skills]
        CRON[Hermes cron scheduler]
        J1[email-watch<br/>every 2 h]
        J2[announcement-digest-local<br/>every 2 h, script-only]
        OLL[(Ollama<br/>qwen2.5:1.5b<br/>/v1 OpenAI-compatible)]
        INBOX[/announcements inbox<br/>.txt files/]
    end
    CLOUD[(Cloud model<br/>claude-opus-5-5)]
    MAIL[(Email)]
    GH[(GitHub)]

    TG <--> GW
    WA <--> GW
    GW -- "every chat turn" --> CLOUD
    CRON --> J1 -- agent run --> CLOUD
    J1 -. reads .-> MAIL
    CRON --> J2 -- "POST /v1/chat/completions" --> OLL
    INBOX --> J2
    J2 -- summary --> TG
    GW -- deploy keys --> GH
```

Only the announcement digest uses the local model. Every chat turn and every other job uses the
cloud model.

## The local model

`qwen2.5:1.5b` (Q4_K_M, about 1 GB on disk) on Ollama 0.40.21, CPU only. I picked the largest
model with clear RAM headroom: about 2.2 GB was free next to Hermes and its other jobs, and
background jobs on this VM run under a ~2 GB memory limit. `qwen2.5:3b` (1.9 GB on disk) is
pulled but was not benchmarked for that reason. Settings: one request at a time, 4K context
(the model supports 32K), 8-bit KV cache (see [docs/setup.md](docs/setup.md)).

Measured with `python -m benchmark.measure_local` ([raw](results/local_model_metrics.json)):

| Metric | Value |
|---|---|
| Cold load (disk → RAM) | 7.8 s |
| Prompt processing (uncached) | 33.6 tokens/s |
| Generation | 14.2 tokens/s |
| Response time, 192-token prompt → ~109-token summary | 12.8 s uncached; 8.0 s when the prompt is cached |
| Runner RAM after load / peak | 1,076 MB / 1,098 MB |

Prompt processing, not generation, dominates: a 1,000-token email would take about 30 s to
read before the first word of the answer.

## Benchmark method

- **20 fictional prompts** ([benchmark/prompts.jsonl](benchmark/prompts.jsonl)), 5 per task:
  1. summarise a university announcement (≤ 3 bullets, ≤ 60 words),
  2. extract assignment deadlines as JSON (incl. traps: relative dates such as "this Friday",
     a moved deadline, an email with no deadlines, an event start date that is not a deadline),
  3. draft a short reply that follows a given intent,
  4. classify urgency (high / medium / low) as JSON.
- **Same instructions for both models** ([benchmark/tasks.py](benchmark/tasks.py)), temperature
  0 for the local model. The cloud model is called through the Claude Code CLI with all tools
  disabled and a custom system prompt.
- **Scoring** ([benchmark/scoring.py](benchmark/scoring.py), unit-tested):
  - deadlines: F1 on exact (date, time) pairs; urgency: exact label;
  - summaries: 0.6 × key-fact coverage + 0.2 × length limit + 0.2 × no invented dates;
  - replies: 0.6 × required points covered + 0.15 × length + 0.15 × signed + 0.1 × no
    placeholders.
- **Manual check**: the rubric only checks that facts are *present*, so every summary and reply
  was also read against its input ([results/manual_review.md](results/manual_review.md)).
  This mattered: two local summaries scored 0.88 and 1.00 but contained false statements.
- **Speed**: wall-clock time per prompt. Local is measured on the VM; cloud includes the
  network round trip and CLI start-up (≈ 0.5-1 s).
- **Cost**: local = no extra cost (the VM runs anyway; electricity/VM time is not split out);
  cloud = the CLI's list-price estimate per call.

## Results

From [results/summary.md](results/summary.md) (all rows in [results/scores.csv](results/scores.csv),
answers side by side in [results/examples.md](results/examples.md)):

| Task | Quality local | Quality cloud | Time local (s) | Time cloud (s) | Valid JSON local | Cost cloud (USD, 5 prompts) |
|---|---|---|---|---|---|---|
| Summarise announcement | 0.94 | 1.00 | 10.6 | 4.4 | - | 0.066 |
| Extract deadlines | 0.76 | 1.00 | 10.7 | 2.8 | 5/5 | 0.046 |
| Draft reply | 0.97 | 1.00 | 7.8 | 3.3 | - | 0.045 |
| Classify urgency | 0.40 | 1.00 | 4.9 | 2.4 | 5/5 | 0.036 |
| **All 20** | 0.77 | 1.00 | 8.5 | 3.2 | 10/10 | 0.193 |

### Side-by-side example (S1, library opening hours)

| Local qwen2.5:1.5b (rubric 0.88, **contains an error**) | Cloud claude-opus-5-5 (rubric 1.00) |
|---|---|
| - Library hours extended to **24 hours** from 5 January to 23 January 2027.<br>- Study room on Level 2 closed for maintenance from 5 to 9 January.<br>- Show student card after **10:0 PM** to enter the library. | - Main Library (Block C) has extended hours from 5 to 23 January 2027: 8:00 AM–2:00 AM on weekdays and 9:00 AM–10:00 PM on weekends.<br>- The Level 2 24-hour study room will be closed for maintenance from 5 to 9 January.<br>- After 10:00 PM, show your student card at the entrance. |

The source says 8 AM–2 AM; "24 hours" comes from the name of the *study room*.

### What went wrong locally

- **Relative dates**: "closes this Friday" in an email dated Wed 9 Dec → 15 Dec (correct:
  11 Dec); "two weeks from today" → 22 Dec (correct: 23 Dec).
- **Urgency**: labelled all 5 emails "high", including a photography-club newsletter.
- **Replies**: one was addressed to "Hi Alex" (the student's own name) instead of the
  coordinator; one said "I am excited to join" when replying to an *interview* invitation.
- **Format**: JSON was always valid, but wrapped in Markdown code fences.

## Conclusion: which tasks can move to local

| Task | Move to local? | Why |
|---|---|---|
| Summarise announcements | **Yes, with a link to the original** | 3/5 fully correct, the rest had one wrong detail; low risk because the original is one tap away; it runs on a schedule, so ~10 s latency does not matter; free and private |
| Draft replies | **Only as drafts I edit** | Usable wording, but 2/5 had errors I would not send; never auto-send |
| Extract deadlines | **No** | Wrong relative-date arithmetic; a missed deadline is the costliest mistake |
| Classify urgency | **No** | No better than always answering "high"; triage is what the email-watch alert depends on |

A bigger local model (Qwen2.5-7B/14B on a GPU with vLLM) would probably close much of the gap;
that is the next experiment, not a result of this repo.

## Routing one Hermes task to the local model

**Task:** summarise university announcements. **How:** a Hermes *script-only* cron job
(`--no-agent`) whose script calls the local OpenAI-compatible endpoint; Hermes delivers the
script's output to Telegram. Chat and every other job stay on the cloud model.

Configuration added to `~/.hermes/config.yaml` (the only change; the main model is untouched):

```yaml
model:                                    # unchanged: all chat stays on the cloud model
  provider: claude-subscription-directsdk-experimental
  default: claude-opus-5-5
providers:                                # added: the local endpoint
  ollama:
    base_url: http://127.0.0.1:11434/v1   # Ollama's OpenAI-compatible API, no key needed
    model: qwen2.5:1.5b
platforms:
  telegram:
    enabled: true                         # bot token lives in ~/.hermes/.env as
                                          # TELEGRAM_BOT_TOKEN=<TELEGRAM_BOT_TOKEN>
```

The cron job ([routing/install.sh](routing/install.sh)):

```bash
hermes cron create "every 2h" --name announcement-digest-local \
  --script summarize_announcements.py --no-agent --deliver telegram
```

[`routing/summarize_announcements.py`](routing/summarize_announcements.py) reads new `.txt`
announcements, sends each to `POST http://127.0.0.1:11434/v1/chat/completions` with the same
instruction as the benchmark, and prints the summaries. If the endpoint is down it prints a
warning instead, and leaves the file unprocessed so the next run retries it.

### Sample run (fictional input: [routing/sample_inbox](routing/sample_inbox))

```text
$ hermes cron run 82c4e61fd7c5
Triggered job: announcement-digest-local (82c4e61fd7c5)
  Ran now: succeeded.

--- delivered output ---
📢 2 new announcement(s), summarised locally by qwen2.5:1.5b:

*Career Fair 2027 - registration now open* (14 s)
- **Date and Time:** Thursday, 21 January 2027, 10:00 AM to 4:00 PM, Main Hall.
- **Companies Attending:** Over 40 companies, including internships for March 2027.
- **Registration:** Free but compulsory; register on the student portal by 15 January 2027.
- **CV Review Clinic:** 13 January 2027, 2:00 PM, Room CC2.

*Scheduled water supply interruption - Hostel Block D* (8 s)
- Hostel Block D will experience a water supply interruption from 9:00 AM to 5:00 PM on Monday, 14 December 2026.
- Residents should store water the night before and use washrooms in Block E during the disruption.
- Emergency contacts are available at the hostel office.
```

Both summaries are correct; the first leaves out "bring printed copies of your CV".
For the demo the job delivers to a local file (`--deliver local`), because the inbox only
contains fictional files.

Endpoint down (simulated with a closed port):

```text
📢 1 new announcement(s), summarised locally by qwen2.5:1.5b:

⚠️ Scheduled water supply interruption - Hostel Block D: local model unavailable (URLError); not summarised. Ask the main agent to summarise it instead.
```

### Why not run the whole Hermes agent on the local model?

I tried: `hermes chat --provider ollama -m qwen2.5:1.5b -q "Summarise in one sentence: …"`
stops immediately with *"This conversation has grown too long for me to read all at once"*,
because Hermes' own system prompt and tool definitions are larger than the 4,096-token
context Ollama serves here. Hermes' documentation asks for at least a 64K context for agent
work. On this CPU, prompt processing runs at ≈ 34 tokens/s, so a prompt of that size would take
minutes per turn even if the RAM allowed it. A per-job route (`hermes cron create … --provider
ollama --model …`) has the same requirement, which is why this repo routes a *script* to the
local endpoint instead. With a GPU and vLLM serving a 64K-context Qwen model, the same
`providers:` entry (with `base_url` pointing at vLLM) would let whole agent jobs run locally.

## Limitations

- **One small model on a CPU.** 1.5B parameters, 4K context, no GPU. Not representative of
  Qwen on vLLM with a GPU.
- **20 prompts, one run each.** Enough to find failure patterns, not to give precise rates;
  e.g. "3/5 usable" could easily be 2/5 or 4/5 on another set.
- **I wrote the prompts and the gold answers**, so they reflect my idea of what matters.
- **Rubric scores are proxies.** They miss false statements (hence the manual check). The manual
  check was done by one reader.
- **Cloud timing includes the CLI's start-up** and depends on network and server load at that
  moment; the cloud cost is a list-price estimate, not a bill.
- **Cloud model not swapped out.** Only one cloud model was tested (the one Hermes uses).

## Reproduce

See [docs/setup.md](docs/setup.md). Short version:

```bash
uv venv -p 3.11 .venv && uv pip install -p .venv -r requirements.txt && . .venv/bin/activate
python -m pytest -q
python -m benchmark.measure_local --model qwen2.5:1.5b
python -m benchmark.run_benchmark --backend local --model qwen2.5:1.5b
python -m benchmark.run_benchmark --backend cloud --model claude-opus-5-5
python -m benchmark.make_report
bash routing/install.sh local
```

## Privacy

No secrets or personal data are in this repo. All test emails are fictional ("Northbridge
University", "Alex Tan"). Every commit was checked by [scripts/scan_secrets.py](scripts/scan_secrets.py),
run as a git pre-commit hook. It blocks API keys, tokens, private keys, `.env` files, email
addresses, phone numbers and WhatsApp IDs, plus a git-ignored list of my own private strings.

## Repository layout

```text
benchmark/   prompts.jsonl (20 fictional cases), tasks.py, backends.py, scoring.py,
             run_benchmark.py, measure_local.py, make_report.py
results/     raw_*.jsonl, scores.csv, summary.md, examples.md, manual_review.md,
             local_model_metrics.json
routing/     summarize_announcements.py (cron script), install.sh, sample_inbox/
scripts/     scan_secrets.py (privacy scan / pre-commit hook)
docs/        setup.md
tests/       scoring and privacy-scan tests
```
