# Slice `serving`: distributed serving above one model instance

Records: 18 full, 37 screen in [serving.jsonl](/Users/krishna/dev/spelunking/research/R17-distributed-parallelism/frontier/serving.jsonl). "Instance" means one copy of the weights.

## 1. Taxonomy

- **Replicate (DP) vs partition (TP/PP).** Assumes a weight copy fits with KV headroom. DP has no communication but repeats weights and does not pool KV; TP pools HBM and pays all-reduce. Mature as a default; the crossover is measured only offline (2605.19775).
- **Runtime layout switching.** Assumes traffic moves faster than redeploys. Emerging: 2509.16495 (SP keeps TP's KV layout), 2602.22593 (block-metadata rescale), 2503.06433 (re-shard via CPU), 2609.04774 (CP4/CP8 workers, split/merge in 1.1-5.1 s).
- **Routing across replicas.** Assumes prefix reuse outweighs balance; affinity makes hot spots. Mature for independent replicas (2407.00023, llm-d blogs); emerging for barrier-coupled DP ranks (2605.06113, 2612.26085, 2606.15177, 2605.21100).
- **Distributed KV pool.** Assumes loading beats recompute, which needs bandwidth above a break-even (2610.21500). Mature mechanism (2407.00079, 2510.09665); layout dependence unstudied.
- **P/D disaggregation for per-phase parallelism.** Assumes cheap KV handoff; costs duplicated weights and ratio tuning. Mature (2401.09670, 2311.18677); mismatched layouts neglected.
- **Multi-model multiplexing.** Assumes skewed popularity. AlpaServe (2302.11665) covered single-pass models; MuxServe (2404.02015) and JigSLO (2509.06261) moved to colocation. I found no autoregressive follow-up of AlpaServe's pipeline-everything design.
- **Fragmentation and gang placement.** Neglected for LLM instance sizes.

## 2. Answers with numbers

**When is replication better than more partitioning?**
- One 8xH200 NVLink node, reasoning workloads, 2K-request batches (2605.19775). 14B: DP=8 332 s vs PP2+TP4 1172 s. 32B: DP=8 857 s, TP=8 686 s, DP4+TP2 484 s. 405B: DP is impossible, TP=8 986 s, PP=8 7537 s. R1-671B: PP4+TP2 1663 s beats TP=8 2047 s.
- The authors attribute the 32B reversal to KV headroom. FP16 32B weights leave about 77 of 141 GB per GPU under DP, versus about 133 GB under TP=8. They say TP's gain "arises primarily from released KV capacity".
- Short outputs flip this (2602.22593, 8xH200, outputs up to 512 tokens): static TP gets 2.03-2.52x lower peak throughput than DP, while DP has 2.31x worse median TPOT on Llama-70B than the switching system.
- Latency target: with TP, priority-request TTFT is 63 ms, with DP 166 ms (2602.22593, Table 1). Tight TTFT favors TP. Throughput favors DP.
- Load: 2401.09670 shows intra-op wins prefill at low rate, inter-op at high rate. 2302.11665 finds partitioning wins at low rate, high burstiness, tight SLO (under about 5x single-device latency) and small memory; replication wins near saturation or when memory holds all models.
- No source gives one crossover over load x size x context x SLO under online arrivals. Flagged as a gap.

**Cache hit rate and memory when KV is split over DP ranks or replicas**
- Stateless balancing hits the prior replica with probability 1/K: 75% miss at 4, 87.5% at 8 (2612.22988, analytic only).
- Prefix-aware routing: 1.5x-14.5x lower average latency than round-robin SGLang (2407.00023, 2-8 GPUs). In llm-d, 8 pods on 16 H100 with KV demand at 73% of cluster capacity gives p90 TTFT 0.542 s with precise routing vs 92.6 s random, and 8,730 vs 4,429 tok/s (llm-d-ai-blog-kvcache-wins-you-can-see).
- Hit rate has a cost. In 16 EP-coupled DPA ranks (2612.26085), cache-aware routing cuts logical P-to-D KV by 53% (62.8 to 29.7 TiB) but raises TTFT p99 by 66%. The two hottest ranks absorb 52.3% of the stalls. Scattering turns "duplicates and fragments prefixes across every rank's KV pool". Capping a prefix at two preferred ranks recovers p99 (22.8 s) at 34.2 TiB.
- Over 50% of cached blocks go unused while some are hit tens of thousands of times, so hot blocks need replicas. Pooled hit ratio rises 34% to 55% from 1,000 to 50,000 blocks, then flattens (2407.00079).
- A shared pool nearly matches a local hit (2609.15021): cross-replica TTFT 0.605 s at 128k vs about 0.49 s local, 31.7 s cold (TP=1, two replicas).
- Memory: TKNP reports up to 2.06x over DP at matched GPUs for 340B-405B decode on 64 H100 (2611.13293, screen).
- Not found: a measurement of hit rate as a function of replica count K with real traces and TP held fixed.

**Different parallelism per phase, and cost of mismatched layout**
- DistServe picked prefill (inter 3, intra 3) and decode (inter 3, intra 4) for OPT-175B on 32 A100s. KV transfer was under 0.1% of latency and under 30 ms for 95% of requests (2401.09670). It kept prefill and decode of the same stage on one node so KV moves over NVLink. OPT-66B needs 1.13 GB per 512-token request.
- Splitwise used TP=8 on both sides; layer-wise transfer cost 0.8% of E2E vs up to 3% serialized (2311.18677).
- Mooncake rejects cross-node TP for long prefill (two RDMA all-reduces per layer) and uses chunked pipeline parallelism (2407.00079).
- vLLM's NIXL path handles P_TP != D_TP: each decode rank reads its 1/TP share, so D_TP=4 moves 4x less per rank (vllm-ai-blog-2026-04-21-hybrid-ssm-disagg). Its only benchmark uses TP=4 on both sides.
- Seesaw re-shards through CPU memory on PCIe boxes: 1.36x average over the best single parallelism (2503.06433). It reports prefill throughput over 6x decode under a spatial split.
- TP and DP KV layouts are incompatible; SP keeps TP's layout (2509.16495: 1.5x throughput over TP at high load, 17% below DP).
- CP replicates KV on every rank; TriShard (2612.26616, screen) reports 6.68x logical HBM under TP8+CP8.
- No source reports a measured cost for mismatched TP or TP-vs-PP handoff. The transfer cost is bounded by KV bytes over link bandwidth, and GQA/MLA shrink the bytes.

**Capacity lost to fragmentation at 4, 8, 16 GPUs**
- No LLM-specific figure found. Shared serverless cluster (2510.11938): 0.02% chance of 4 free GPUs on one server, 8.7% for one GPU with over 85% free memory, 78% of TP requests forced to PP, at 216% GPU subscription.
- Mixed ML cluster at 92% allocation (FGD, ATC'23): about 500 of 6.2k GPUs unallocated, 92% of nodes with under one GPU free. FGD recovers up to 49% of them.
- My arithmetic, not a source: on dedicated 8-GPU nodes, sizes 4 and 8 strand 0%; sizes 3, 5, 6, 7 strand 25%, 37.5%, 25%, 12.5%. A 16-GPU instance needs two whole nodes, so loss comes from partial occupancy.

## 3. Contradictions

- **DP vs TP, 2605.19775 vs 2602.22593.** TP wins from 32B up in the first; DP has 2x peak throughput on a 70B model in the second. Outputs over 10k tokens (KV-bound) vs 64-512 may explain it; I did not record the second paper's DP/TP shapes.
- **Cache-aware routing, 2612.26085 vs llm-d and Preble.** p99 worsened 66% vs 170x better p90. EvoDP's ranks are EP-coupled with per-rank memory limits; llm-d replicas are independent and use a saturation override.
- **Imbalance cost.** 2605.06113 says it grows with G because of the step barrier and calls independent-replica routers not comparable.
- **Spatial P/D split.** Seesaw (PCIe, offline) rejects it; DistServe and Splitwise (NVLink/IB, online goodput) adopt it.

## 4. Gap leads

1. **Heterogeneous-TP handoff cost.** What does P_TP != D_TP, or TP-vs-PP, add to TTFT per KV head count, link, and context? Evidence: vllm-ai-blog-2026-04-21-hybrid-ssm-disagg, 2401.09670, 2311.18677, 2612.26616. Class H. Matters because per-phase parallelism is the main reason to disaggregate. Closest: the vLLM post supports it but benchmarks only equal TP. Killed if measured handoff stays under 1% of TTFT.
2. **Hit rate vs replica count at fixed GPUs.** For fixed GPUs and sticky routing, how do hit rate and p99 move with K replicas of TP=g? Evidence: 2612.22988, 2407.00023, llm-d blogs, 2612.26085. Class B. Closest: those papers fix K. Killed if hit rate is flat in K once routing is sticky.
3. **Online crossover.** Where do DP, TP, hybrids cross under Poisson arrivals, with SLOs and context sweeps? Evidence: 2605.19775 (offline), 2602.22593 (synthetic), 2302.11665 (single pass). Class K. Killed if free KV headroom predicts the crossover within about 10%.
4. **Gang-size fragmentation.** What fraction of a dedicated or autoscaled GPU fleet strands for 4/8/16-GPU instances with churn? Evidence: 2510.11938, FGD, 2511.14116. Class G. Closest: the two traces above, neither with fixed LLM gang sizes. Killed if whole-node placement keeps stranding under 5%.
5. **Barrier-coupled vs independent DP.** When does EP coupling make imbalance dominate? Evidence: 2605.06113, 2612.26085, 2604.01621, 2605.21100. Class E. Killed if imbalance cost stays small up to G=16.
6. **Autoregressive multiplexing with partitioning.** Does AlpaServe's gain survive KV and decode? Evidence: 2302.11665, 2404.02015, 2509.06261. Class M. Killed if colocation beats partitioned multiplexing at every burstiness level.
7. **Pool vs affinity.** When does a shared pool beat sticky routing? Evidence: 2609.15021, 2610.21500, 2407.00079. Class C. Killed if affinity wins whenever sessions do not migrate.
8. **Switching beyond one node.** Can Shift/Flying-style switching work across nodes with prefix cache? Evidence: 2509.16495, 2602.22593 (intra-node by author statement). Class D. Killed if cross-node re-layout cost exceeds the benefit.

## 5. Coverage

- arXiv: 24 distinct queries logged in hits/serving.jsonl, plus 6 that returned nothing; over the 15-query guide. Web searches: 7. New hits stopped after DistServe, Mooncake, LMCache, Preble, AlpaServe and MuxServe kept recurring.
- Not read: DistServe appendices B and C, AlpaServe appendix, vLLM NixlConnector docs, NVIDIA Dynamo docs. Mooncake's final venue is not stated in the fetched text. Id 2412.14959 fetched a wrong paper and is excluded.
- Two-column PDFs interleave text; quotes were chosen from contiguous lines and verified by check.py (0 problems). Screen records read abstract plus a skim.
