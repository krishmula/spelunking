# When Fancy Eviction Fails: When Fancy Eviction Fails: Rethinking Cache Replacement For LLM Prefix Reuse
- liu2026when / policy / 2026 / arXiv
## Problem
It is unknown whether decades of cache-replacement work transfer to prefix caches for agents and conversations.
## Mechanism
Collect production traces with over 20 billion tokens from two organizations. Build a simulator (PrefixSim) and run 14 eviction algorithms (recency, frequency, learned) at GPU-memory-limited and large-pool capacities. Explain the result by workload structure, then test targeted changes: quick demotion of one-hit entries, compute-aware eviction, and eviction granularity by capacity tier.
## Step budget part
Prefill repeated across requests. Eviction order decides how many prompt tokens must be prefilled again.
## Evaluated under
Mostly simulation on the FreeInference trace (10.5B tokens, agent-heavy) and the Chutes trace (9.7B tokens), plus Qwen traces and AgentX, at capacities from 24 GiB to 1 TiB. One corpus without timestamps is replayed at a steady 16 concurrent sessions. End-to-end check: 10,000 FreeInference requests replayed on vLLM with Qwen3-Coder-30B on 1 NVIDIA H200 at a 48 GiB cache. Baselines: LRU and Belady's optimum.
## Results
LRU is within 0.4 points of the best online algorithm on every trace by 1 TiB. At 24 GiB on one Qwen trace S3-FIFO reaches 0.491 hit ratio versus 0.403 for LRU. 84.9% of single-turn prompt blocks are accessed exactly once. Session-level eviction costs LRU 10.5 points at 24 GiB. Compute-aware partial-node eviction in vLLM cut TTFT by 19.9% at 48 GiB (R03:L30).
## Limits
Ledger: simulation with no feedback between misses and load; no bursts or mix shift over time; datacenter capacities of 24 GiB and up, not small unified memory; the small-capacity S3-FIFO win and the compute-aware win are open edges, not settled (R01:L242, R03:L30, R03:L80).
## Stated future work
not found (the conclusion recommends keeping recency and adding quick demotion, compute-aware eviction, and capacity-dependent granularity).
## Engine support
research code only (simulator at https://github.com/cacheMon/PrefixSim per the arXiv comment; the compute-aware change was made in the authors' vLLM build). Related open or closed vLLM PRs on eviction policy: R03:L141, R03:L143.
## Sources
R01:L242, R03:L30, R03:L80, R03:L141, R03:L143; https://arxiv.org/html/2609.28870; arXiv API comment.
