# Strata: Strata: Hierarchical Context Caching for Long Context Language Model Serving
- xie2025strata / offload-transfer / 2025 / OSDI 2026
## Problem
Long-context KV exceeds GPU memory, so it is tiered. Loading it back is slow: paged layouts fragment I/O so the link is underused, and schedulers ignore loading delay. With SGLang offloading to CPU memory on LooGLE, 74% of prefill time is blocked on KV transfers.
## Mechanism
GPU-assisted I/O: the GPU and host use different layouts, and GPU kernels gather and scatter pages so transfers are large and contiguous. Cache-aware scheduling: delay-hit deferral, balanced batching of load-heavy and compute-heavy requests, and filling unavoidable stalls with other work. Page size 1 token, delay-hit threshold 100 tokens (R03:L10).
## Step budget part
Prefill repeated across requests. It makes loading cached context faster than recomputing and keeps the GPU busy during loads.
## Evaluated under
Platform 1: node with 8 NVIDIA H200, 1.6 TB DRAM, PCIe 5.0 x16 (64 GB/s). Platform 2: GH200 with 1 H100 and 464 GB LPDDR5X. Models include Qwen2.5-14B, Mistral-24B, Llama-8B, Llama-70B. Datasets: LooGLE, NarrativeQA (up to 128K tokens), ReviewMT, ShareGPT, with Poisson arrivals at varying request rates. Baselines: vLLM v0.8.5, vLLM with LMCache v0.2.1 (chunk 256, page 32), TensorRT-LLM v0.17.0 with and without its CPU offload, SGLang and SGLang HiCache.
## Results
Up to 5x lower TTFT than vLLM plus LMCache and up to 3.75x over TensorRT-LLM on long-context benchmarks, with no loss on short context (abstract). Up to 4x lower disk-load latency (R03:L10).
## Limits
Ledger: no eviction policy named or studied; thresholds fixed without a sweep; single instance only; the disk tier is unused in many benchmarks (R03:L10).
## Stated future work
"Looking ahead, we plan to further reduce the overhead of GPU-assisted kernels, motivating the design of more versatile on-chip memory I/O accelerators."
## Engine support
unknown. The paper says it is built on SGLang and deployed in production. SGLang ships HiCache (R03:L16, R03:L58), but the paper lists SGLang HiCache as a separate baseline and no ledger row shows Strata merged.
## Sources
R03:L10, R03:L11 (OSDI 26 venue page), R03:L16, R03:L58; https://arxiv.org/html/2508.18572. The arXiv comment still says "under peer review".
