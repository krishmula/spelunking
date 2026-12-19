# SnapKV: SnapKV: LLM Knows What You are Looking for Before Generation
- li2024snapkv / token-eviction / 2024 / arXiv
## Problem
The KV cache of a long prompt costs memory and slows every decode step.
## Mechanism
Use an observation window at the end of the prompt. For each attention head, pick the prompt positions that the window attends to most, keep them with their neighbours (clustering by pooling), and drop the rest once after prefill.
## Step budget part
Bytes read per decode step. Decode attends over a short kept cache whatever the prompt length.
## Evaluated under
1 A100 80GB, Hugging Face implementation. Speed test on LWM-Text-Chat-1M at several batch sizes and prompt lengths; Mistral-7B-Instruct-v0.2 for the time breakdown. Quality on LongBench and Needle-in-a-Haystack. Baseline: the uncompressed model.
## Results
3.6x faster generation and 8.2x better memory efficiency at 16K-token inputs (abstract). At 16K and batch 2, decode step time is over 100 ms for baseline and under 40 ms with SnapKV. Up to 380K context tokens on 1 A100 80GB.
## Limits
Stated: it only compresses the KV used during generation; it does not speed up or shrink prompt processing, and it cannot fix a model that is weak on long context. Ledger: selection is query-dependent and fails on later queries over the same context (multi-request score 15.2 versus 37.2 in SCBench, R03:L105); the prompt-end window is user-controlled (R01:L42).
## Stated future work
not found
## Engine support
research code only (Hugging Face implementation per the paper). No engine row in the ledger.
## Sources
R01:L42, R03:L105; https://arxiv.org/html/2404.14469.
