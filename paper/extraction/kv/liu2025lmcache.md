# LMCache: LMCache: An Efficient KV Cache Layer for Enterprise-Scale LLM Inference
- liu2025lmcache / offload-transfer / 2025 / arXiv
## Problem
Stored KV cache has grown far beyond GPU memory, and reuse across queries and engines needs the cache outside the GPU. No efficient open solution existed for offload and transfer (abstract).
## Mechanism
A layer that extracts KV cache from the engine and stores it in CPU memory, local disk or remote backends, then loads it back on a prefix hit. Batched data movement with compute and I/O pipelining, a modular connector per engine, and a control API to move, pin or evict caches. Also used for prefill-decode disaggregation. Default chunk size 256 tokens (R03:L21).
## Step budget part
Prefill repeated across requests. Evicted or remote KV is loaded instead of prefilled again.
## Evaluated under
Single node: an 8 x H100 server, using the minimum number of H100 per model; for example Qwen3-32B on 2 H100 (TP=2) with CPU offload. Multi-node: same GPUs plus a central remote store in CPU memory. Models: Llama-3.1-8B, Llama-3.1-70B, Qwen2.5-Coder-32B, Qwen2.5-72B, Qwen3-Coder-480B-A35B-FP8 and others. Workloads: emulated multi-round QA (starts with 40 users, more join at a set QPS), LongBench long-context QA, vLLM's random benchmark. Baselines: built-in prefix caching of open-source engines and commercial inference APIs.
## Results
Up to 15x higher throughput with vLLM on multi-round QA and document analysis, and at least 2x lower latency across local prefix caching, distributed reuse and PD disaggregation.
## Limits
Ledger: chunk size choice is not studied; deployment insights are not a controlled shift study; no worst-case or tenant-interference test; context truncation roughly halves prefix hit ratio in deployments (R01:L207, R03:L21). SGLang's LMCache tier ignored per-request cache_salt, giving a cross-tenant hit (R01:L105). An L1 eviction race can drop chunks before offload (R01:L233).
## Stated future work
not found (the conclusion names "KV cache reuse in recommendation systems and lossy compression in open-ended chatbots" as new opportunities seen in deployments).
## Engine support
merged in SGLang as an external storage tier (R01:L105), and used with vLLM through the LMCache connector (R03:L21; vLLM v0.8.5 with LMCache v0.2.1 is a baseline in R03:L10). LMCache itself is a separate open-source project.
## Sources
R01:L207, R03:L21, R01:L105, R01:L233, R03:L10; https://arxiv.org/html/2510.09665; arXiv API abstract. The MLSys 2026 venue in the ledger is unverified.
