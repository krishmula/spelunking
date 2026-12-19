# T-LRU: Tail-Optimized Caching for LLM Inference
- zhang2025tail / policy / 2025 / arXiv
## Problem
LRU ignores conversation length, so it can be arbitrarily bad for tail TTFT: long conversations that lose their cache pay a very long prefill.
## Mechanism
Tail-Optimized LRU, a two-line change to LRU. Keep just enough cached tokens per conversation so its next turn stays under a latency threshold, and evict entries that are unlikely to matter for future turns first. Proven optimal under a stochastic model of conversations.
## Step budget part
Prefill repeated across requests. It chooses which prefixes to keep so the worst-case prefill, and so P90 and P95 TTFT, falls.
## Evaluated under
Trace-driven simulation on WildChat conversations, with turns replayed at their observed timestamps. Latency measurements use Vicuna-7B on 1 A100 through vLLM with prefix caching, TP=1, no mixed batching. Baseline: LRU, plus offline variants with future knowledge. No batch size or live request-rate experiment on an engine was found.
## Results
Up to 27.5% lower P90 TTFT and 23.9% lower P95 TTFT than LRU, and up to 38.9% fewer violations of a 200 ms SLO, on WildChat.
## Limits
Stated: it trades tens of ms at the median for hundreds of ms at the tail; single storage layer only. Ledger: optimality holds under a stochastic model, not under shift or adversaries; one dataset; no multi-tenant test (R01:L230, R03:L32).
## Stated future work
"exploring multi-objective policies that balance tail and median latency differently remains an interesting direction for future work"; "Extending T-LRU to multi-tier KV caching systems ... could unlock further performance gains."
## Engine support
merged in SGLang as --radix-eviction-policy tlru (R03:L34, R03:L32). In vLLM the PR #37825 was auto-closed as stale and the RFC #37823 is closed (R03:L144, R01:L229).
## Sources
R01:L230, R03:L32, R03:L34, R03:L144, R01:L229; https://arxiv.org/html/2510.15152.
