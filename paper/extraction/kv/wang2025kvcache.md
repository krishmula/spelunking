# KVCache in the Wild: KVCache Cache in the Wild: Characterizing and Optimizing KVCache Cache at a Large Cloud Provider
- wang2025kvcache / policy / 2025 / USENIX ATC 2025
## Problem
Eviction policy quality depends on the workload, but earlier studies used synthetic workloads. Nobody had published how KV reuse looks in production.
## Mechanism
Characterize traces from a large provider (Alibaba Bailian per R03:L29): who reuses, how soon, and how much capacity is needed. Then a workload-aware eviction policy: at eviction time, give each block a priority from the profiled reuse-probability distribution of its request category, and evict the lowest.
## Step budget part
Prefill repeated across requests. Better eviction keeps blocks that will be hit, which lowers queueing and TTFT.
## Evaluated under
Two production traces, A and B (B is the API trace, R03:L29). Policy evaluation on 1 server with 8 NVIDIA A800 80GB by trace replay. Baselines: workload-agnostic policies such as LRU and LFU (the paper also mentions GDFS and S3-FIFO). Models: not found in the fetched sections. Batch size and request rate of the replay: not found.
## Results
Ideal hit rates 62% (Trace A) and 54% (Trace B). 80% of reuse happens within 10 minutes in Trace A and within 10 seconds in Trace B. Single-turn requests give 97% of hits in Trace B. A cache of about 2x per-GPU memory approaches the ideal hit rate. Workload-aware eviction: 1.5 to 3.9% higher hit rate than the best baseline, 28.3 to 41.9% lower queueing TTFT, up to 41.4% better mean response time than LRU or LFU (R01:L201, R03:L29).
## Limits
Ledger: hit-rate gain over the best baseline is only a few points; policy tuned on the same traces; no test under category-mix shift; datacenter scale, not a single device; only a 2-hour trace sample released (R01:L201, R03:L29).
## Stated future work
"LLM serving workloads are evolving, with new workloads like reasoning emerging. We leave the characterization of these newer workloads to future work." Also: global scheduling policy "could also benefit from our findings, and we leave other explorations as future work".
## Engine support
research code only. No ledger row shows the policy merged; vLLM and SGLang default to LRU (R03:L13, R03:L34).
## Sources
R01:L201, R03:L29, R03:L13, R03:L34; https://arxiv.org/html/2506.02634; arXiv API comment "Accepted by USENIX ATC'25".
