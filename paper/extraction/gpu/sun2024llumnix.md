# Llumnix: Llumnix: Dynamic Scheduling for Large Language Model Serving
- sun2024llumnix / scheduling / 2024 / OSDI 2024

## Problem
Requests differ and their memory and latency needs cannot be known at arrival. With several instances of one model, a fixed dispatch at arrival leads to preemptions on loaded instances, memory fragmentation across instances, interference, and no way to favor high-priority requests.

## Mechanism
Requests are rescheduled at run time across model instances by live migration of the request and its KV cache. The copy runs in stages alongside decode steps and relies on KV being append-only, so downtime is the copy of one step's KV. One policy built on "virtual usage" covers load balance, defragmentation, priorities and autoscaling. Built on vLLM.

## Step budget part
Idle time. It moves requests off full instances so free KV memory on other instances is used and queued requests start sooner.

## Evaluated under
- Hardware: 16 A10 (24 GB) GPUs on 4 Alibaba Cloud VMs (4 GPUs each, PCIe 4.0, 64 Gb/s network).
- Models: LLaMA-7B on 1 GPU; LLaMA-30B on 4 GPUs with tensor parallelism. 16-bit. Maximum sequence length 2k.
- Workload: 10,000 requests per trace. Poisson and Gamma arrivals at varied rates and burstiness. Lengths from ShareGPT (GPT4) and BurstGPT (GPT4-Conversation), plus generated distributions.
- SLO: none fixed. Metrics are per-request latencies (prefill, decode, queueing) and preemption loss, at P50 and P99.
- Baselines: round-robin dispatch, INFaaS++ (load-aware, tuned by the authors), and Llumnix-base (priority-agnostic). All use vLLM as the engine.

## Results
- Tail latency better by an order of magnitude.
- High-priority requests up to 1.5x faster.
- Up to 36% cost saving at similar P99 latency through autoscaling.
- Migration downtime is about 20 to 30 ms and near constant in sequence length (R03:L5).

## Limits
- A multi-instance mechanism. On one GPU with one instance there is nothing to migrate to (R03:L5 calls cross-instance migration "not doable on one laptop").
- The high-priority headroom of 1,600 tokens was picked by hand without a sweep; migration thresholds are not stated (R03:L5).
- Evaluated with LLaMA at up to 2k tokens and a single model type (R03:L5).
- No test under correlated surges or adversarial mixes (R01:L212). Migration with speculative decoding is unchecked (R04:L59).

## Stated future work
"We also plan to explore the interplay between the global scheduling across instances with local scheduling techniques inside each instance (e.g., preemptive and fair scheduling) as future works." Also: "We plan to extend Llumnix to support multiple model types in future work."

## Engine support
research code only (github.com/AlibabaPAI/llumnix, a layer on vLLM). No ledger row shows request live migration merged in an engine.

## Sources
- R01:L212, R03:L5, R03:L6 (venue), R04:L59
- https://arxiv.org/html/2406.03243 (abstract, Sec. 6.1, 8); arXiv comment "To appear at OSDI '24"
