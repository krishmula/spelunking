# CacheSolidarity (earlier title PrefixWall): CacheSolidarity: Preventing Prefix Caching Side Channels in Multi-Tenant LLM Serving Systems
- pennas2026cachesolidarity / sharing-risks / 2026 / arXiv
## Problem
Automatic prefix caching makes hits faster than misses, so users can probe each other's prompts. Current defenses disable sharing or isolate every user, which costs all users the reuse benefit.
## Mechanism
Monitor prefix reuse across users. Flag a cache entry when a different user reuses it in a suspicious way, then isolate only that prefix. An online estimator uses request rate and average prompt length to decide whether the timing gap is distinguishable at all.
## Step budget part
None, it is a safety cost. It measures the prefix-reuse saving kept under the defense.
## Evaluated under
vLLM 0.8.5, block size 16. 1 NVIDIA A100 40GB for small models (LLaVA-0.5B, Llama2-7B, Llama2-13B); a server with 4 H100 for larger ones (Llama3-70B at TP=2). ShareGPT prompts with masked private words, varied prefix overlap and intra-user and inter-user reuse. Request rates such as 10 and 40 requests per second. Baselines: user-level isolation and SafeKV.
## Results
Up to 70% higher cache reuse and 30% lower inference latency than user-isolation defenses (abstract). Hit and miss timing distributions overlap more at higher request rates and on H100 than on A100, so the channel is harder to exploit there.
## Limits
Stated: it does not protect the first cache entry of a request or entries that are not flagged. Ledger: hit and miss probing only; no eviction-driven channel; no adaptive attacker who evades or exhausts the monitor (R01:L7, R05:L288).
## Stated future work
not found
## Engine support
research code only, implemented on vLLM 0.8.5. Shipped alternative: vLLM cache_salt (R01:L87).
## Sources
R01:L7, R05:L288, R01:L87; https://arxiv.org/html/2603.10726.
