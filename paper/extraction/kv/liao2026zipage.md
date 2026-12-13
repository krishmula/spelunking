# Zipage: Zipage: Maintain High Request Concurrency for LLM Reasoning through Compressed PagedAttention
- liao2026zipage / paged-memory / 2026 / arXiv
## Problem
In reasoning workloads the output KV cache dominates memory and limits how many requests run at once. Existing eviction methods are not integrated with a serving engine.
## Mechanism
Compressed PagedAttention: token-wise KV eviction on top of paged blocks, with a fixed per-request budget. A scheduler handles compression, prefix caching is kept, and compression runs asynchronously. Block size 256, window size 16.
## Step budget part
Memory that limits batch size. A capped KV budget per request lets more requests decode together; fewer kept tokens also cut bytes read per decode step.
## Evaluated under
1 A100 for Qwen3 0.6B/8B/14B and DeepSeek-R1 Distill Llama 8B; 2 A100 with tensor parallelism for Qwen3 32B. Offline inference only (all requests submitted up front, no arrival rate). Workloads: AMC 23, AIME 24, LiveCodeBench v1, a GSM8K plus AMC23 mixture, LongBench, with max output 4096 to 32768 tokens. Metrics: TPOT, tokens per second, pass@1. Baseline: full-KV inference engines.
## Results
About 95% of full-KV task performance with over 2.1x speedup on large-scale math reasoning (abstract).
## Limits
Stated: no online engine yet, so no TTFT; no comparison with RaaS, PagedEviction or KV-Compress in an engine; fixed budget for all requests; supports RoPE-style position encoding only. Ledger: math reasoning only, no mixed workload or tail latency (R01:L155, R03:L118).
## Stated future work
"In the future, we plan to implement an online engine in the open-source project and integrate techniques such as chunked prefilling to optimize TTFT." Also a per-request budget: "We plan to incorporate this feature into Zipage in the future."
## Engine support
research code only. Own engine at https://github.com/microsoft/Zipage (stated in the paper).
## Sources
R01:L155, R03:L118; https://arxiv.org/html/2603.08743.
