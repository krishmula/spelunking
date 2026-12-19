# Speculative Decoding: Performance or Illusion?
- bibkey: liu2025speculative / group: under-load / year: 2025 / venue: arXiv
## Problem
Published speedups come from research prototypes at batch 1. Their value in a production engine at realistic batch sizes is unclear.
## Mechanism
A measurement study in vLLM of n-gram, EAGLE, EAGLE-3, draft model and MTP speculation across workloads, model sizes and batch sizes. It breaks down time into drafting and verification, measures acceptance by position, request and dataset, and computes an upper bound with an oracle that adapts per step.
## Step budget part
A study, not a method. It measures the cost split: verification by the target takes 42% to 95% of execution time; EAGLE drafting takes under 20% (R06:L213). Per-token KV grows from 320 KiB to 352 KiB for Llama3-70B with a 1B draft and from 144 KiB to 256 KiB for Qwen3-8B with a 0.6B draft (R05:L62).
## Evaluated under
- Hardware: NVIDIA H100 80 GB; one GPU for 8B models and four GPUs with tensor parallel size four for 70B and 106B models.
- Engine: vLLM (0.10.1.1 per R05:L135).
- Models: Llama3.1-8B, Llama3-70B, Qwen3-8B and others.
- Datasets: GSM8K, ShareGPT and reasoning workloads.
- Batch size: fixed batch sizes from batch 1 to batch 128 (closed loop).
- Prompt length: not found.
- Sampling: temperature 0, no top-p or top-k truncation.
- Baseline: vLLM without speculative decoding.
## Results
Every variant beats the baseline, but relative speedup falls as batch size grows. EAGLE on Llama3.1-8B with GSM8K: 1.73x at batch 1 down to 1.21x at batch 128. EAGLE on ShareGPT from batch 1 to batch 32: 1.68x to 1.61x for Llama3.1-8B, and 1.96x to 1.72x for Llama3-70B. A 21 token tree falls below 1x at batch 64 on all workloads while a chain stays above 1x (R06:L46). An oracle that combines methods adaptively reaches up to 4.9x over no speculation.
## Limits
Ledger (R06:L46): closed-loop fixed batch sizes; no arrival process, TTFT, queueing or tail. Ledger (R05:L62): reasoning workloads can trigger preemption once KV fills, so experiments stayed at medium batch; no measurement of maximum batch size with and without speculation. Ledger (R04:L33): the oracle ignores predictor cost; the paper does not report the batch size where speculation becomes slower. Ledger (R08:L172): H100 only; no production traffic.
## Stated future work
"developing an accurate yet lightweight predictor capable of adapting to varying levels of acceptance behavior across workloads, requests and token positions". Also, for n-gram: an analysis of overlap with the evolving context is left for future work.
## Engine support
merged in vLLM: the study measures features that vLLM already ships (n-gram, EAGLE, EAGLE-3, draft model, MTP; R04:L128). The paper itself adds only profiling and simulator code.
## Sources
- Ledger rows for this paper: R04:L33, R04:L125, R04:L162, R05:L62, R05:L135, R06:L46, R06:L213, R08:L20, R08:L172
- Fetched in this run: https://arxiv.org/html/2601.11580 ; arXiv API record for arxiv:2601.11580
- Engine and other ledger rows: R04:L128
