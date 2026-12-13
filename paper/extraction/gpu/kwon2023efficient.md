# vLLM: Efficient Memory Management for Large Language Model Serving with PagedAttention
- kwon2023efficient / continuous-batching / 2023 / SOSP 2023

## Problem
High throughput needs many requests in one batch. KV cache memory per request is large and grows as tokens are made. Systems that reserve contiguous KV memory up to the maximum length waste memory through fragmentation and duplication, and that caps the batch size.

## Mechanism
PagedAttention stores each request's KV cache in fixed-size blocks that need not be contiguous, allocated on demand (default block size 16 tokens). Blocks can be shared between requests with copy-on-write. When memory runs out, the engine preempts whole requests (all-or-nothing) and recovers them by swap or recompute. Scheduling is FCFS on top of iteration-level scheduling.

## Step budget part
Requests sharing one decode step (batch size). Less wasted KV memory lets more requests fit in each decode step.

## Evaluated under
- Hardware: Google Cloud A2 instances. 1 A100 (40 GB) for 13B models, 4 A100 for 66B, 8 A100-80GB for 175B.
- Models: OPT-13B, OPT-66B, OPT-175B, LLaMA-13B.
- Workload: prompt and output lengths from ShareGPT and Alpaca. ShareGPT prompts are 8.4x longer and outputs 5.8x longer on average than Alpaca. Arrivals are Poisson at varied request rates because the datasets have no timestamps.
- SLO: none. Metric is normalized latency (mean end-to-end latency divided by output length) against request rate.
- Baselines: FasterTransformer with a custom dynamic-batching scheduler; the authors' own Orca re-implementation in three variants (Oracle, Pow2, Max).

## Results
- 2x to 4x higher throughput at the same latency level against FasterTransformer and Orca (abstract).
- On ShareGPT, 1.7x to 2.7x higher request rate than Orca (Oracle) and 2.7x to 8x higher than Orca (Max) at similar latency.
- The paged attention kernel has 20 to 26% higher latency than FasterTransformer's kernel (R03:L1).
- Recompute cost is never above 20% of swap latency; the two are comparable at block sizes 16 to 64 (R03:L2, R03:L61).

## Limits
- Block size was studied only on A100-class GPUs, OPT and LLaMA in fp16, two traces, with 2023 kernels (R03:L1).
- Eviction is all-or-nothing per request with FCFS; per-block eviction and other victim choices are not studied (R03:L2).
- Swap against recompute was measured over PCIe only (R03:L2).
- No tenant isolation and no adversary model (R01:L74).
- The paper says paging can lower performance for GPU workloads that are compute-bound or have static tensor shapes (Sec. 8).

## Stated future work
No future-work list. Sec. 8 says: "we would be excited to see vLLM's techniques being applied to other workloads with similar properties to LLM serving."

## Engine support
merged in vLLM (the paper is the engine's founding design; R03:L1 quotes "vLLM sets its default block size as 16").

## Sources
- R01:L74, R03:L1, R03:L2, R03:L61, R05:L72
- https://arxiv.org/html/2309.06180 (Sec. 2.3, 6.1, 6.2, 8)
