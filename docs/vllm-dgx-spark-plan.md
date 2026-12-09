# vLLM & NVIDIA DGX Spark Deployment Plan

## 1. Executive Summary

This document outlines the migration and scaling plan from our baseline local inference setup (`qwen2.5:1.5b` via Ollama on a 2-vCPU, CPU-only Azure VM) to a high-throughput, GPU-accelerated production inference server powered by **vLLM** on an enterprise **NVIDIA DGX Spark** (or multi-GPU cluster).

While our baseline project proved the feasibility of routing specific asynchronous assistant tasks (such as announcement and lead digests) to a local OpenAI-compatible endpoint while keeping interactive chat on cloud models, a 1.5B CPU setup is constrained by memory bandwidth (~34 token/s prompt throughput, ~14 token/s generation) and a 4K active context limit. Deploying Qwen2.5-7B/14B or Qwen3 models via vLLM on enterprise NVIDIA hardware unlocks sub-second latency, 64K+ context windows, continuous batching, and high-concurrency multi-agent execution.

---

## 2. Architecture Comparison: Ollama (CPU) vs. vLLM (NVIDIA DGX Spark)

| Dimension | Baseline (Ollama + CPU VM) | Production Target (vLLM + NVIDIA DGX Spark) |
|---|---|---|
| **Hardware** | 2 vCPU, 3.8 GB RAM, No GPU | NVIDIA DGX Spark (Multi-GPU Tensor Core, high-bandwidth VRAM) |
| **Serving Engine** | llama.cpp / Ollama (`llama-server`) | vLLM (PagedAttention, continuous batching, FlashAttention-2) |
| **Model Scale** | 1.5B parameters (Quantized Q4_K_M) | 7B to 32B+ parameters (BF16 or AWQ/GPTQ 4-bit quantization) |
| **Context Window** | Restricted to 4,096 tokens (to fit 4 GB RAM) | Native 32K to 128K tokens with PagedAttention zero memory waste |
| **Concurrency** | Single request sequential processing | High concurrency continuous batching (tens of simultaneous client requests) |
| **Throughput** | ~14 tokens/sec generation | 100+ tokens/sec per stream, aggregate 1000+ tokens/sec |
| **Hermes Integration** | Script-only cron jobs (`--no-agent`) | Full agentic tool-calling loop, browser agents, multi-agent pipelines |

---

## 3. vLLM Deployment Guide for NVIDIA DGX Spark

### 3.1 Server Setup & Containerisation
Deploy vLLM via the official NVIDIA NGC container or Docker with GPU passthrough:

```bash
docker run --gpus all \
  --ipc=host \
  --port 8000:8000 \
  vllm/vllm-openai:latest \
  --model Qwen/Qwen2.5-7B-Instruct \
  --tensor-parallel-size 1 \
  --max-model-len 32768 \
  --gpu-memory-utilization 0.90 \
  --enforce-eager
```

### 3.2 Health Check & OpenAI-Compatible API Verification
vLLM provides an instant OpenAI-compliant REST API at `http://localhost:8000/v1`:

```bash
curl http://localhost:8000/v1/models
```

---

## 4. Hermes Integration & Provider Routing

To route Hermes tasks to the new vLLM endpoint, update `~/.hermes/config.yaml`:

```yaml
model:
  provider: claude-subscription-directsdk-experimental
  default: claude-opus-5-5

providers:
  vllm-qwen:
    base_url: "http://localhost:8000/v1"
    model: "Qwen/Qwen2.5-7B-Instruct"
    api_key: "no-key-required"
```

For agentic workflows requiring full tool calling and memory (such as the Scout research agent or PropertyLab lead qualification pipeline):

```bash
hermes chat --provider vllm-qwen --model Qwen/Qwen2.5-7B-Instruct
```

---

## 5. Production Monitoring, Scaling & Security

1. **Prometheus & Grafana Metrics:** vLLM exposes `/metrics` for tracking time-to-first-token (TTFT), token generation throughput, GPU VRAM allocation, and queue depth.
2. **Security & Data Privacy:** In enterprise property tech (PropertyLab), client enquiries and financial data must never leave local infrastructure. Running vLLM entirely on-premise ensures zero data leakage to cloud providers.
3. **Failover & Fallback:** Configure Hermes fallback providers so that if local vLLM experiences maintenance downtime, requests automatically failover to cloud models with zero user disruption.
