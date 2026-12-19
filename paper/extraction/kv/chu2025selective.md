# SafeKV: Selective KV-Cache Sharing to Mitigate Timing Side-Channels in LLM Inference
- chu2025selective / sharing-risks / 2025 / arXiv
## Problem
Global KV sharing leaks through TTFT. Full per-user isolation removes the leak but loses the reuse benefit.
## Mechanism
Blocks are private by default. A three-tier asynchronous detector (rules, a small classifier, context-aware validation) marks blocks as shareable off the inference path. A radix-tree memory manager with path compression and sensitivity-aware eviction enforces visibility. A runtime safeguard tracks the Reuse Diversity Ratio and demotes blocks whose reuse looks like probing.
## Step budget part
None, it is a safety cost. It measures how much prefix-reuse saving remains under the defense.
## Evaluated under
1 server with 8 NVIDIA H20 (96 GB each). Models include Llama-2-13B and Llama-2-70B as backends; compact Qwen3 and Llama-3 models for the detector. Workloads: pii-masking samples; Single-Request PII, Multi-Turn Chat, and System Prompt patterns. Adversary: black-box, API-only, multiple accounts, observes TTFT. Baselines: the isolation baselines Cache-Partition and Shared-System-Prompt. Request rates: not found in the fetched sections.
## Results
TTFT overhead versus full isolation cut by up to 40.58%; throughput up to 2.66x over per-user isolation.
## Limits
Stated: no cryptographic secrecy; no defense against privileged attackers or side channels other than TTFT; detector false negatives remain possible. Ledger: its own sensitivity-aware eviction is not analyzed as a leak channel (R01:L5). A later paper measures higher TTFT for SafeKV because semantically checked prefixes cannot be reused across users (CacheSolidarity, arXiv 2603.10726).
## Stated future work
not found
## Engine support
research code only (prototype). Shipped alternative: vLLM cache_salt per trust group (R01:L87, R01:L22).
## Sources
R01:L5, R05:L243, R01:L87, R01:L22; https://arxiv.org/html/2508.08438; https://arxiv.org/html/2603.10726.
