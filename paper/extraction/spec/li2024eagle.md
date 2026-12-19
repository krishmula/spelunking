# EAGLE: Speculative Sampling Requires Rethinking Feature Uncertainty
- bibkey: li2024eagle / group: self-draft / year: 2024 / venue: arXiv
## Problem
Token-level drafting with a small head is inaccurate. Predicting the next hidden feature is easier but uncertain because the sampled token is not known.
## Mechanism
A one-layer decoder (the draft head) autoregresses on the target's second-to-top-layer features. It also takes the token sequence shifted by one step, which removes the sampling uncertainty. The target LM head turns predicted features into draft tokens. Drafts form a tree and are verified losslessly.
## Step budget part
Adds forward passes of a one-layer draft head (0.24B to 0.99B parameters for 7B to 70B targets, R04:L4), its one-layer KV cache, and a wider verification pass over the draft tree. The paper says EAGLE "requires slightly more CUDA memory".
## Evaluated under
- Hardware: a single RTX 3090 for the gpt-fast and batch tests; hardware for the main latency tables: not found.
- Targets: Vicuna 7B, 13B, 33B; LLaMA2-Chat 7B, 13B, 70B; Mixtral 8x7B Instruct.
- Tasks: MT-bench, HumanEval, GSM8K, Alpaca.
- Batch size: most experiments at batch 1. A throughput test on one RTX 3090 (24 GB) with Vicuna 7B allows at most batch 8 for the baseline and batch 7 for EAGLE.
- Prompt length: not found.
- Sampling: temperature 0 and temperature 1.
- Baselines: vanilla autoregressive decoding, Lookahead, Medusa.
## Results
LLaMA2-Chat 70B: 2.7x to 3.5x latency speedup. MT-bench: 2.1x to 3.8x over autoregressive decoding, 1.7x to 2.1x over Lookahead, 1.5x to 1.6x over Medusa. Acceptance length on MT-bench 3.62 to 3.98 at temperature 0 (R04:L4). Throughput about doubles: 1.97x for Vicuna-7B on the RTX 3090 (R04:L4).
## Limits
The authors state "the speedup ratio diminishes with increasing batch size". Ledger (R04:L4, R08:L3): the batch study is tiny (at most batch 7 or 8); no draft KV memory figure; no treatment of rollback or preemption; it does not show where the speedup reaches zero on datacenter GPUs.
## Stated future work
On the draft tree: "as batch size increases and redundant computational resources decrease, a smaller tree might be preferable. Tuning the draft structure could potentially lead to improved performance."
## Engine support
merged in vLLM and SGLang. vLLM docs list it as a speculative decoding feature (R04:L128, R04:L27); SGLang adaptive speculative decoding docs cover EAGLE and EAGLE3 (R04:L46).
## Sources
- Ledger rows for this paper: R04:L4, R08:L3
- Fetched in this run: https://arxiv.org/html/2401.15077 ; arXiv API record for arxiv:2401.15077
- Engine and other ledger rows: R04:L128, R04:L46
