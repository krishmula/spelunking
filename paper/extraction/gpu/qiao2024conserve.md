# ConServe: ConServe: Fine-Grained GPU Harvesting for LLM Online and Offline Co-Serving
- qiao2024conserve / scheduling / 2024 / arXiv

## Problem
Online load varies a lot, so GPUs reserved for the peak sit partly idle. Offline work (such as model benchmarking) could fill the gaps. But engines manage resources per request or per decode step, which is too coarse: offline work in a step delays online tokens and breaks the latency SLO.

## Mechanism
Three parts. (1) A token-level scheduler sizes the offline batch and tokens to fit inside the online latency SLO. (2) Preemption inside a step, between layers, so offline work yields when online load spikes. (3) Incremental KV checkpointing so offline requests can be preempted and resumed at near-zero cost. Built on vLLM 0.8.4 (9,169 changed lines).

## Step budget part
Idle time. Offline tokens fill the part of each step and the gaps between steps that online requests leave unused.

## Evaluated under
- Hardware: one DGX with 8 H100 (NVLink), GPU DVFS off.
- Models: Llama-3.1 8B and Qwen-2.5 14B on 1 H100 each; Llama-3.1 70B on 4 H100 with tensor parallelism. FP16.
- Online workload: a 10-minute BurstGPT trace (prompt mean 2747, P99 3446; output mean 267, P99 481). Synthetic Gamma arrivals with varied rate, burstiness and lengths.
- Offline workload: DuReader (prompt mean 21776), MultiNews (6916), VCSUM (18803).
- SLO: P99 TTFT and TBT of the online-only system times a scale s (s from 1.0 up).
- Baselines, all on vLLM 0.8.4 with chunked prefill: Online-Only, Non-Preemptive, Sarathi-Preemptive, DistServe-Preemptive (best prefill:decode GPU ratio).

## Results
- 2.2x higher throughput and 2.9x lower online tail latency on average against the baselines.
- More than 99% TTFT and TBT attainment whenever s > 1; at least 86% at s = 1.0.
- 93% of the best offline throughput at s = 1.5.
- Real traces: 78% (Llama-3.1 70B) and 88% (Llama-3.1 8B) of the ideal offline throughput while meeting online SLOs.

## Limits
- It does not show how large the idle part of a decode step is at different batch sizes (R09:L28).
- Offline work must be latency-tolerant (R09:L28). It is a co-serving study, not a general preemption policy study (R03:L83).
- Interrupting inside a step "can leave inconsistent states", which is why preemption is only at layer boundaries.

## Stated future work
not found

## Engine support
research code only. vLLM has the building block (priority scheduling, R09:L37) but an RFC for tiers with a per-step token cap was closed as stale (R09:L39), and a fix that lets a waiting high-priority request preempt at `max_num_seqs` was still an open PR (R09:L38). The dossier notes production co-serving with sub-ms preemption in other systems (R09:L84).

## Sources
- R09:L28, R03:L83, R05:L141, R09:L37, R09:L38, R09:L39, R09:L84
- https://arxiv.org/html/2410.01228 (abstract, Sec. 3.1, 5, 6.1, 6.2, 6.3)
