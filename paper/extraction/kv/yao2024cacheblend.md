# CacheBlend: CacheBlend: Fast Large Language Model Serving for RAG with Cached Knowledge Fusion
- yao2024cacheblend / prefix-reuse / 2024 / arXiv
## Problem
In RAG the reused text chunks are usually not the prompt prefix. Their precomputed KV ignores attention to the preceding chunks, so plain reuse hurts quality and plain prefix caching rarely hits.
## Mechanism
Concatenate the precomputed KV of each chunk, then recompute the KV of a small subset of tokens that deviate most, to restore cross-chunk attention. The recompute is pipelined with loading KV from storage, so slower storage can be used without extra delay.
## Step budget part
Prefill repeated across requests. Most chunk tokens skip prefill.
## Evaluated under
Runpod node with 2 NVIDIA A40, 128 GB RAM, 1 TB NVMe SSD (4.8 GB/s). 1 GPU for Mistral-7B and Yi-34B, 2 GPUs for Llama-70B; Yi-34B and Llama-70B use 8-bit weights. Datasets: 2WikiMQA, Musique, SAMSum, MultiNews. Baselines: full KV recompute, prefix caching, full KV reuse. Throughput is measured under varying request rates; a sensitivity test varies batch size.
## Results
TTFT 2.2 to 3.3x lower and throughput 2.8 to 5x higher than full KV recompute, with negligible quality drop (conclusion).
## Limits
Stated: applies only to transformer models; not tested with other quantization settings; not tested on newer engines or across compute nodes. Ledger: the recompute-fraction knob and quality limits are not covered by the abstract (R03:L20).
## Stated future work
"We leave investigation of architectures other than transformer such as Mamba and Griffin for future work." "We leave the integration of CacheBlend into these novel inference frameworks for future work."
## Engine support
research code only. The authors integrated it in vLLM and released it at https://github.com/LMCache/LMCache (paper conclusion); no ledger row shows a merge into an engine.
## Sources
R03:L20; https://arxiv.org/html/2405.16444.
