# TriForce: Lossless Acceleration of Long Sequence Generation with Hierarchical Speculative Decoding
- bibkey: sun2024triforce / group: separate-draft / year: 2024 / venue: COLM 2024
## Problem
With long contexts the KV cache is read for every token and becomes a bottleneck next to the weights. KV compression alone loses quality.
## Mechanism
Three levels. The target model with a small retrieved part of its own KV cache acts as a middle draft. A tiny model with a StreamingLLM cache drafts for that middle draft. The full target verifies. Output stays lossless.
## Step budget part
Adds forward passes of a tiny draft model and extra target forward passes that read only a small part of the KV cache (the ledger gives a 1K token budget for the tiny draft cache at 122K prompts and a retrieval cache budget up to 4K, R04:L222). The full KV cache is read less often.
## Evaluated under
- Hardware: one A100 (on Hugging Face with CUDA graphs); two RTX 4090 for the offloading setting.
- Target: Llama2-7B-128K. Tiny draft: Llama-68M with StreamingLLM cache.
- Context: prompts around 122K tokens (R04:L222); dataset PG-19.
- Batch size: main results are single-request; Table 4 reports batch 6 with 19K token contexts on A100.
- Sampling: offloading table uses temperature 0.6; the paper also discusses how draft acceptance changes with temperature.
- Baseline: autoregressive decoding; a 68M draft with StreamingLLM cache.
## Results
Up to 2.31x on one A100 for Llama2-7B-128K. 7.78x on two RTX 4090 with offloading, reaching 0.108 s per token. 1.9x at batch 6 with 19K contexts. Ledger (R04:L222): acceptance of the naive tiny draft is 0.27 to 0.46 depending on temperature.
## Limits
Ledger (R08:L110): batching is shown only up to batch 6 at 19K; serving under continuous batching is not tested. Ledger (R04:L222): the draft is a separate small model, not EAGLE or MTP.
## Stated future work
not found
## Engine support
research code only (github.com/Infini-AI-Lab/TriForce).
## Sources
- Ledger rows for this paper: R04:L23, R04:L222, R08:L110
- Fetched in this run: https://arxiv.org/html/2404.11912 ; arXiv API record for arxiv:2404.11912
