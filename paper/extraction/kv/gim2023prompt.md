# Prompt Cache: Prompt Cache: Modular Attention Reuse for Low-Latency Inference
- gim2023prompt / prefix-reuse / 2023 / MLSys 2024
## Problem
Prompts repeat text segments such as system messages, templates and documents, and each request recomputes their attention states.
## Mechanism
A schema declares reusable segments ("prompt modules") with fixed position ranges. The server precomputes and stores their attention states and concatenates them when a prompt uses the modules. Uncached text is computed as usual.
## Step budget part
Prefill repeated across requests. TTFT falls; the paper states the per-token decode time is unchanged.
## Evaluated under
GPUs: 1 RTX 4090, 1 A40, 1 A100 (models that fit in one 40 GB GPU). CPUs: Intel i9-13900K and AMD Ryzen 9 7950X. Models: Llama2, CodeLlama, MPT, Falcon. Workload: LongBench, 4K to 10K context, documents defined as modules. Baseline: regular KV cache (full prefill). Single-request latency only; no batch size above 1 or request rate is reported.
## Results
TTFT improvement from 8x on GPU to 60x on CPU (abstract). Example: RTX 4090, Llama 7B, 3K context, TTFT 900 ms to 90 ms; time per later token stays at 32 ms on average.
## Limits
Needs an explicit schema from the user. No cache replacement or prefetching; no multi-request serving system. Ledger: no rows.
## Stated future work
"For future work, we plan on using Prompt Cache as a building block for future LLM serving systems", with "GPU cache replacement strategies", "compression techniques in the KV cache", and "GPU primitives for sharing attention states across concurrent requests".
## Engine support
research code only (the paper calls it a prototype implementation). No ledger row.
## Sources
https://arxiv.org/html/2311.04934; arXiv API comment "To appear at MLSys 2024". No ledger rows.
