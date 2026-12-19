# KVShare: KVShare: An LLM Service System with Efficient and Effective Multi-Tenant KV Cache Reuse
- yang2025kvshare / prefix-reuse / 2025 / arXiv
## Problem
Exact prefix reuse misses requests that share similar but not identical content. Reuse of similar KV with selective recompute ignores the attention deviation that new tokens add during decode, and mixed hit rates inside one batch hide the gain.
## Mechanism
Dual-Stage High Deviation (DHD) selection: score tokens by cumulative attention times KV deviation, and recompute the top r% during both prefill and decode. A scheduler sorts the queue by KV cache hit rate and forms continuous batches in that order.
## Step budget part
Prefill repeated across requests. Note the paper reports that it adds work to each decode step.
## Evaluated under
1 NVIDIA L40S. Models: Qwen2.5-7B, Llama3.1-8B, Yi1.5-9B. Datasets: SAMSum, GSM8K, DROP. Baselines: full recompute, naive full reuse, CacheBlend, EPIC. Load given as QPS, up to 30 QPS.
## Results
TTFT down by up to 9.39x and throughput up by 20% (conclusion). At 30 QPS TTFT stays below 881 ms. Above 8 QPS throughput averages 1.2x over full recompute.
## Limits
Stated: recomputing extra tokens in each decode step doubles TPOT across QPS levels. Ledger: hit-rate priority can starve low-hit tenants; no fairness or shift evaluation (R01:L227).
## Stated future work
"Future work will focus on further mitigating the impact on TPOT by reducing this load via efficient scheduling and selective token recomputation."
## Engine support
unknown. No engine row in the ledger and no code link found in the fetched page sections.
## Sources
R01:L227; https://arxiv.org/html/2503.16525.
