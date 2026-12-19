# Splitwise: Splitwise: Efficient generative LLM inference using phase splitting
- patel2023splitwise / phase-splitting / 2023 / ISCA 2024

## Problem
A request has a compute-heavy prompt phase (prefill) and a memory-heavy token phase (decode). Even with good batching and scheduling, the token phase underuses compute. It does not need the newest GPUs and could run with less power and cost.

## Mechanism
The two phases run on separate machines: prompt machines and token machines, plus a mixed pool for load swings. After the first token, the KV cache moves to a token machine over InfiniBand with MSCCL++, per layer for large prompts. A cluster scheduler and a machine scheduler route requests. A simulator sizes clusters for throughput, cost or power.

## Step budget part
Prefill stalling decode steps. Prefill runs on other machines, so token machines only run decode steps.

## Evaluated under
- Hardware: two DGX-A100 and two DGX-H100 Azure VMs on InfiniBand for real runs. Cluster designs are evaluated in an event-driven simulator with a profiled performance model (under 3% mean error).
- Models: Llama2-70B and BLOOM-176B on vLLM, 8 GPUs per machine.
- Workload: Azure production traces for coding and conversation (prompt and output token distributions; Poisson arrival rate tuned for load). A scaled-down 2 requests/s trace for single-machine runs.
- SLO: P50, P90 and P99 limits on TTFT, TBT and end-to-end latency, each a slowdown against a request alone on DGX-A100. All nine must hold.
- Baselines: Baseline-A100 and Baseline-H100, clusters of only DGX-A100 or only DGX-H100 machines without phase splitting. The real-hardware runs use vLLM with mixed continuous batching added by the authors.

## Results
- Up to 1.4x higher throughput at 20% lower cost than current designs.
- Or 2.35x more throughput at the same power and cost.

## Limits
- Gains come from simulated cluster designs, not a deployed fleet (R09:L43).
- No fleet-wide GPU utilization numbers (R09:L43).
- No speculative decoding, which makes decode more compute-heavy and may weaken the case for low-power decode machines (R06:L206).
- A cluster-level design; it needs at least two machines and a fast link.

## Stated future work
not found

## Engine support
merged in vLLM and SGLang as prefill-decode disaggregation (R05:L31, R05:L47, R04:L65). The paper's own KV transfer was built on vLLM and released as open source.

## Sources
- R09:L43 (venue per Azure dataset page), R06:L206, R09:L44, R05:L31, R05:L47, R04:L65
- https://arxiv.org/html/2311.18677 (abstract, Sec. IV, V-A, V-B, VI)
