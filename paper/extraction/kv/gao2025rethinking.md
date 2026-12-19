# Rethinking KV compression: Rethinking Key-Value Cache Compression Techniques for Large Language Model Serving
- gao2025rethinking / token-eviction / 2025 / MLSys 2025
## Problem
Many compression methods exist but production use is rare. Papers report memory and accuracy, often with fixed output length and Hugging Face code, so serving speed is unclear.
## Mechanism
A survey of evaluation settings plus measurements of KIVI, GEAR, H2O, StreamingLLM (and SnapKV in the appendix) against FlashAttention and PagedAttention baselines. It measures prefill and decode throughput, output length changes, and per-sample accuracy failures, and proposes three tools.
## Step budget part
Bytes read per decode step. It tests whether fewer KV bytes really shorten the step in an engine. (Placed in token-eviction; it also covers kv-quantization.)
## Evaluated under
1 node with 4 NVIDIA A6000 (NVLink), Intel Xeon Gold 6326. Frameworks: Hugging Face Transformers, FlashAttention, LMDeploy. Models: LLaMA-7B, LLaMA-13B, Mistral-7B. Sweeps over batch size and KV length (1024, 2048, 6144) at TP=1 and TP=2. End-to-end test: LLaMA-7B on 4 A6000 with LMDeploy, 1000 ShareGPT requests, Poisson arrivals at 10 requests per second.
## Results
Prefill speedup 0.86x (GEAR-4) and 0.58x (H2O) at TP=1. Decode up to 1.34x, but H2O falls to 0.69x at TP=2. StreamingLLM's gain vanishes above batch 4 at 1024 tokens. Outputs grow 1.55 to 1.76x longer on average, so end-to-end latency can get worse (FP16 11.4 s versus GEAR 13.4 s) (R03:L98).
## Limits
Ledger: no prefix caching, multi-turn reuse, or speculative decoding; uses research-code integrations, not upstream engine features; the longer-output effect is observed, not induced (R01:L32, R03:L98).
## Stated future work
not found (the conclusion recommends evaluating throughput, length distribution, and negative samples).
## Engine support
research code only. It is an evaluation study; no engine row.
## Sources
R01:L32, R03:L98; https://arxiv.org/html/2503.24000; arXiv API comment "published to MLSys2025".
