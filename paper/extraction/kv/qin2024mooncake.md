# Mooncake: Mooncake: A KVCache-centric Disaggregated Architecture for LLM Serving
- qin2024mooncake / offload-transfer / 2024 / FAST 2025
## Problem
Long-context chat requests reuse earlier KV, but GPU memory cannot hold it. Prefill and decode have different needs, and the service is often overloaded.
## Mechanism
Separate prefill and decode clusters. A distributed KV cache pool uses idle CPU, DRAM and SSD in the GPU cluster, with prefix blocks hashed at 512 tokens (R03:L3). A KV-centric scheduler places requests by cache location and load, and a prediction-based policy rejects requests early under overload.
## Step budget part
Prefill repeated across requests. Cached prefix blocks are fetched instead of recomputed.
## Evaluated under
Cluster nodes with 8 NVIDIA A800-SXM4-80GB each, NVLink, RDMA up to 800 Gbps. A dummy model with the LLaMA2-70B architecture. Replayed real traces; one test uses 8 prefill and 8 decode instances with 23,000 real requests. Baseline: a vLLM-based cluster without the disaggregated cache. Not a single-node setup.
## Results
Up to 525% more throughput than baseline in simulated scenarios while meeting SLOs; 75% more requests handled under real workloads. Eviction comparison on the Kimi trace at 10k blocks: LRU 0.46 hit rate versus LFU 0.40 and LengthAware 0.40 (R03:L3).
## Limits
Ledger: eviction compared by hit rate only, one trace, three simple policies; the 512-token block is not studied; overload is handled by rejection with no worst-case analysis of the predictor; no tenant fairness (R01:L202, R03:L3). A vLLM advisory reports a resource leak in the Mooncake transfer path (R01:L73).
## Stated future work
"In the future, we plan to explore more opportunities along this path, particularly the potential use of heterogeneous accelerators." "The exploration of request-level prediction is left for future work."
## Engine support
merged in vLLM for KV transfer in disaggregated prefill and decode: the advisory for vLLM through 0.29.0 names Mooncake transfer placeholders (R01:L73). LMCache also lists Mooncake Store as a backend (LMCache paper).
## Sources
R01:L202, R03:L3, R03:L4 (FAST 25 venue page, title "Mooncake: Trading More Storage for Less Computation"), R01:L73; https://arxiv.org/html/2407.00079.
