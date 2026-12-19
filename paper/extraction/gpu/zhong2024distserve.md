# DistServe: DistServe: Disaggregating Prefill and Decoding for Goodput-optimized Large Language Model Serving
- zhong2024distserve / phase-splitting / 2024 / OSDI 2024

## Problem
Engines run prefill and decode on the same GPUs and batch them together. The two phases interfere, and they must share one resource and parallelism plan. To meet both a TTFT and a TPOT SLO, the operator has to favor one or over-provision GPUs.

## Mechanism
Prefill and decode run on different GPUs. After prefill, the KV cache moves to a decode instance. Given the TTFT and TPOT SLOs, the system picks the number of instances and the parallelism for each phase, and places them by cluster bandwidth to keep KV transfer cheap.

## Step budget part
Prefill stalling decode steps. Decode steps never share a GPU with prefill, so no prefill can stretch them.

## Evaluated under
- Hardware: 4 nodes, 32 A100-80GB (8 per node on NVLink), 25 Gbps between nodes.
- Models: OPT-13B, OPT-66B, OPT-175B, FP16. OPT uses classic multi-head attention, chosen to stress KV transfer.
- Workload: chatbot on ShareGPT (all three models); code completion on HumanEval and summarization on LongBench (OPT-66B). Poisson arrivals at varied rates.
- SLO: set by the authors per application. For OPT-13B chatbot: TTFT 0.25 s and TPOT 0.1 s; relaxed for larger models. Metric is per-GPU goodput: the highest rate with 90% SLO attainment (99% in the appendix).
- Baselines: vLLM (prefill and decode on the same GPUs) and DeepSpeed-MII (chunked prefill that fills a target token budget).

## Results
- 7.4x more requests, or a 12.6x tighter SLO, with more than 90% of requests inside the latency limits (abstract).
- KV transfer is under 0.1% of total latency even for OPT-175B; 95% of transfers take under 30 ms (R05:L231).

## Limits
Stated in Sec. 7:
- For offline work that only needs throughput, chunked prefill with piggybacking "may be preferred" because it fills every batch.
- With few GPUs or one GPU the design space "is significantly limited" and "simpler architectural choices like non-disaggregated systems" may be better.
- No preemption and no fault tolerance. FCFS in the prefill stage can cause a "convoy effect" where long requests block short ones (Sec. 4.3).
From the ledger:
- Per-GPU goodput, not a fleet utilization measurement; no autoscaling over time (R09:L54).
- Intra-node or fast-link setup from 2024; other deployments report larger transfer shares (R05:L231).

## Stated future work
On preemption and fault tolerance (including fault propagation between prefill and decode instances): "We leave both as future work."

## Engine support
merged in vLLM and SGLang as prefill-decode disaggregation. vLLM: NIXL connector roadmap and merged fixes (R05:L31, R05:L47), measured on vLLM 0.30.0 (R09:L76). SGLang: PD mode (R04:L65; used as the "SGLang-PD" baseline in arXiv 2504.14489v3).

## Sources
- R03:L23, R05:L231, R09:L54, R05:L31, R05:L47, R09:L76, R04:L65
- https://arxiv.org/html/2401.09670 (abstract, Sec. 6.1, 7); arXiv comment "OSDI 2024"
