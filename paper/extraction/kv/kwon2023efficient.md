# PagedAttention (vLLM): Efficient Memory Management for Large Language Model Serving with PagedAttention
- kwon2023efficient / paged-memory / 2023 / SOSP 2023
## Problem
The KV cache of each request is large and grows and shrinks as the request runs. Contiguous per-request allocation wastes memory through fragmentation and duplication, and that waste limits the batch size (abstract). For OPT-13B one token needs 800 KB of KV cache, so a 2048-token request needs up to 1.6 GB.
## Mechanism
PagedAttention stores keys and values in fixed-size blocks that need not be contiguous, with a block table per request, as in OS paging. Blocks are allocated on demand and can be shared across sequences with copy-on-write. Under memory pressure vLLM preempts whole sequences (all-or-nothing) and recovers them by swap or recompute (R03:L2). Default block size is 16 tokens (R03:L1).
## Step budget part
Memory that limits batch size. Near-zero KV waste lets more requests share one decode step.
## Evaluated under
NVIDIA A100 on Google Cloud A2 instances: 1 A100 (40 GB) for 13B models, 4 A100 for OPT-66B, 8 A100-80GB for OPT-175B. Models: OPT-13B/66B/175B and LLaMA-13B. Workloads: ShareGPT and Alpaca lengths with Poisson arrivals at varying request rates, 1-hour traces (15 minutes for OPT-175B). Batch size is not fixed; it is set by memory under continuous batching. Baselines: FasterTransformer with a custom dynamic-batching scheduler, and the authors' own reimplementation of Orca (Oracle, Pow2, Max). Metric: normalized latency (end-to-end latency divided by output length).
## Results
2 to 4x throughput at the same latency versus FasterTransformer and Orca (abstract). On ShareGPT, 1.7x to 2.7x higher request rate than Orca (Oracle) and 2.7x to 8x than Orca (Max); up to 22x versus FasterTransformer. For OPT-13B vLLM batches 2.2x more requests than Orca (Oracle). The paged kernel has 20 to 26% higher attention kernel latency than FasterTransformer (R03:L1).
## Limits
The paper says paging can hurt workloads that are compute-bound or have static shapes, because of memory indirection. Ledger: block size was studied only on A100-class GPUs, OPT/LLaMA fp16, 2 traces, 2023 kernels; partial (per-block) preemption and non-FCFS victim choice were not studied; swap versus recompute was measured over PCIe only (R03:L1, R03:L2, R03:L61). No tenant isolation (R01:L74).
## Stated future work
not found (the Discussion section only says the authors "would be excited to see vLLM's techniques being applied to other workloads with similar properties").
## Engine support
merged in vLLM. The paper introduces vLLM itself; current block pool code is in R03:L131 and R03:L132.
## Sources
R01:L74, R03:L1, R03:L2, R03:L61, R03:L131, R03:L132; https://arxiv.org/html/2309.06180; arXiv API comment "SOSP 2023".
