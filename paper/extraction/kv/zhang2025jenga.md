# Jenga: Jenga: Effective Memory Management for Serving LLM with Heterogeneity
- zhang2025jenga / paged-memory / 2025 / arXiv
## Problem
PagedAttention assumes one embedding size and one access pattern. Newer models mix embedding sizes, attention types and token-dependency patterns, which causes fragmentation and blocks layer-specific caching.
## Mechanism
Two-level allocator. Large pages are sized as the least common multiple (LCM) of the embedding sizes, then split into small pages per layer type. Request-aware allocation limits internal fragmentation. An API lets each layer type state its own caching and eviction logic.
## Step budget part
Memory that limits batch size. Less fragmentation and freeing of out-of-window state leave room for more requests.
## Evaluated under
1 NVIDIA H100 80GB (default) and 1 NVIDIA L4 24GB. Models: Llama 3.2 Vision 11B, Gemma-2 27B/9B, Ministral 8B, Jamba-1.5 52B, a character.ai style 70B/8B model, PyramidKV on Llama 70B/8B, Llama 3.1 70B/8B (some with FP8). Datasets: MMLU-pro, MMMU-pro, arXiv-QA. Baseline: vLLM v0.6.3 with only the memory manager changed; a breakdown also compares with the memory managers of SGLang and TGI. Batch size is not fixed; latency is reported versus request rate.
## Results
Up to 79.6% better GPU memory utilization. Throughput up to 4.92x (1.80x average) on H100 and up to 3.29x (1.69x average) on L4, versus vLLM.
## Limits
Hamba is not evaluated because it lacks GPU kernels. Ledger: abstract-level numbers; NVIDIA only; whether vLLM's shipped hybrid manager matches the LCM design is not stated; the SOSP 2025 venue was not confirmed (R03:L18, R03:L67).
## Stated future work
"We leave the full support of serving multiple models as a future work."
## Engine support
unknown. The authors implemented it on vLLM v0.6.3. vLLM has a Hybrid KV Cache Manager (R03:L68) and a merged PR for KV cache groups with different block sizes (R03:L156), but no ledger row links them to this paper.
## Sources
R03:L18, R03:L67, R03:L68, R03:L156; https://arxiv.org/html/2503.18292; arXiv API comment "16 pages, 19 figures" (no venue).
