# Frontier sweep B: prefill/decode handling and disaggregation

All sources fetched 2026-12-02 unless marked. Ledger rows are in `B.tsv` (L101-L126).

## Scale audit table

| id | paper | eval hardware (GPUs x nodes) | largest model | workload realism | limitation / future-work quote (short) | scale-sensitive effect left untested |
|---|---|---|---|---|---|---|
| L101/L102 | DistServe (OSDI '24) | 8 A100 x 4 nodes, NVLink in node, 25 Gbps cross-node | OPT-175B | Dataset lengths, Poisson arrivals | "We leave both as future work." (preemption, fault tolerance) | PD ratio is chosen offline for a fixed Poisson rate; never tested under bursty real arrivals. Low-affinity placement keeps KV on NVLink, so the cost of cross-node KV transfer when pools outgrow one node is not measured. |
| L103 | Splitwise | 2 DGX-A100 + 2 DGX-H100 VMs over InfiniBand; cluster scale simulated | BLOOM-176B | Real Azure production traces | "Designing safe and efficient failure recovery is out of scope for our paper." | Pool sizing and KV transfer at cluster scale come from a simulator; a 10x slower link is argued, not measured. ISCA venue not seen on the page. |
| L104 | Sarathi-Serve | 4 A100 x 2 nodes (100 Gbps Ethernet), 8 A40 x 1 | Falcon-180B | Dataset lengths, Poisson | "We leave a quantitative comparison between Sarathi-Serve and disaggregation-based solutions for future work." | Static token budget; dynamic budget and comparison vs disaggregation at multi-replica scale untested. |
| L105 | NanoFlow | 8 A100 x 1 node | LLaMA-2-70B (plus Mixtral, QWen2-72B) | Splitwise/LMSYS/ShareGPT lengths, exponential arrivals | (no future-work section) compute utilization 68.5% because of kernel interference | Single node only; load balancing deferred to "an external control plane". |
| L106 | TetriInfer | 4 V100 x 1 node, network emulated | OPT-13B | ShareGPT mixes, 128 requests | "leave the chunk-level transfer to future work" | KV transfer cost is mocked; nothing about real network at any scale. |
| L107 | Llumnix | 4 A10 x 4 VMs (64 Gb/s); 64-instance test simulated | LLaMA-30B | Poisson/Gamma synthetic arrivals | "we replace the real GPU execution in vLLM with a simple sleep command" (64-instance test) | Migration traffic contention with many instances on a real fabric. OSDI venue not seen on page. |
| L108 | semi-PD | 8 GPU x 1 node (A100/H200/A800); 8 A100 x 4 nodes for 405B PP=4 | Llama3.1-405B, DeepSeek-V3 | Poisson; synthetic 95/5 mix for cluster test | "the parallel patterns have to be the same for prefill and decode phases" | No dedicated multi-node scaling study; router test is Dynamo on one 8-GPU server. |
| L109 | Bullet (v4 retitled) | 8 GPU x 1 node (A100, H100, H20) | Qwen3-235B-A22B-FP8 | Azure-Code/ShareGPT lengths, Poisson | "Bullet's co-located approach may not match dedicated solutions' peak performance." | No multi-node; no router across many co-located instances. |
| L110 | Nexus | 2 L20 x 1 workstation | Qwen2.5-14B | Poisson | "plan to integrate Semi-PD in a future update" | Datacenter GPUs, multi-node, real arrivals. |
| L111 | DuetServe | 2 H100 x 1 node | Qwen3-14B | Azure/Mooncake lengths, Poisson | (no future-work section) | Comparison vs 1P+1D only; PD ratios above 1:1 and multi-node untested. |
| L112 | DynaServe | 4 A100 x 2 nodes (4x200 Gbps RoCE) | Qwen2.5-72B | Poisson, plus one 42-min BurstGPT replay with real timestamps | (no limitations section) | Split can cause 3x more KV transfer; not analyzed at more nodes. |
| L113 | MegaScale-Infer | 8 Ampere x 8 nodes (8x200 Gbps IB/node); heterogeneous H20/L40S; production ~10k GPUs | Scaled-MoE 317B | Production length dataset | "introduces cross-node communication at every layer, which affects latency" | Already at production scale; open part is published sensitivity of AFD to fabric oversubscription. |
| L114 | Step-3 | 32 Hopper GPUs (2A2F), RoCE | Step-3 (MoE) | Fixed 4K/8K context, batch 6144 | "We are still working on a few implementation details to reduce jitter" | Cost analysis assumes full overlap and ignores network bottlenecks. |
| L115 | Arrow | 8 H20 x 2 nodes, 2x200 Gbps IB | Llama-3.1-70B | Real production traces, time-scaled | "Scenarios in which both prefill and decode tasks are overloaded are not the primary optimization target" | Ratio adaptation beyond 2 nodes. |
| L116 | TokenScale | 4 A100 x 16 nodes; 8 H100 x 2 nodes | Qwen-2.5-32B | Resampled Azure/BurstGPT traces | "Co-designing TokenScale with hierarchical KVC architectures is an important future direction." | Concludes network "rarely becomes a bottleneck", but with no prefix caching and a non-oversubscribed fabric. |
| L119 | Beyond the Buzz (NVIDIA) | Simulator only | n/a (normalized) | Constant ISL/OSL | "our simulation with constant ISL and OSL represents an approximation of dynamic traffic" | Claims provisioned bandwidth suffices for KV transfer; unmeasured. |
| L120 | NetKV | Simulated 64 GPUs (extrapolated to 1024) | Llama-3-70B | Mooncake production traces | real-cluster validation named as the most important next step | Everything is simulated. |
| L121 | Optical KV cache network | Simulated H100 clusters | Llama-3.1-70B | Real serving traces, measured prefill times | "the hourly mean KV transfer time is a median 1.10 times the prefill time over one week" | Packet-fabric contention is simulated, not measured. |
| L126 | Revisiting Disaggregated Serving | 2 A100 x 1 node | Llama-3.2-3B | Synthetic, infinite rate | (no future-work section) | Single node only. |

Engineering and abstract-only sources: L117 HeteroScale (production, tens of thousands of GPUs, abstract only), L118 FluidPD (abstract only), L122 RAPID-Serve (abstract only, AMD), L123 SGLang PD-Multiplexing blog (1xH200 and one 8xA100 node), L124 Dynamo planner guide.

## Seeds

### B1. PD ratio under real arrivals at cluster scale
- **Source kind:** small-scale eval and future work (DistServe offline ratio with Poisson; Splitwise simulated pool sizing; Sarathi-Serve "dynamically varying the token budget"; Beyond the Buzz "optimal context-to-generation GPU ratio exhibits significant variation").
- **Question:** How far from optimal is a static PD ratio over a day of real arrivals, and does an adaptive ratio still win once role switches cost KV moves across nodes?
- **Why scale-sensitive:** With 1P+1D (DuetServe, L111) the ratio cannot be tuned at all. Burst smoothing improves with more instances, so the gap between static and adaptive may shrink with pool size.
- **Follow-up searches:** "prefill decode ratio autoscaling disaggregated serving bursty production trace 2025 arxiv"; "NVIDIA Dynamo planner prefill decode worker ratio SLA-based scaling documentation".
- **Later work found:** Arrow (L115, 2 nodes, real traces), TokenScale (L116, up to 16 nodes), HeteroScale (L117, production tens of thousands of GPUs), FluidPD (L118), Dynamo planner (L124). **Largely answered.** The core question is crowded. The remaining gap is narrow: none of these models KV transfer cost or topology when they pick the ratio (Dynamo page names neither; TokenScale discounts the network).
- **Smallest hardware:** One 8-GPU node running 8 single-GPU instances of an 8B model shows ratio imbalance. The KV-cost interaction needs at least 2 nodes.

### B2. KV transfer contention when PD pools span an oversubscribed fabric (strongest)
- **Source kind:** small-scale eval and limitation. DistServe used NVLink-affine placement on 4 nodes; TetriInfer emulated the network; Splitwise argued a 10x slower link "would likely still be beneficial"; Beyond the Buzz modeled bandwidth as sufficient; TokenScale measured on non-oversubscribed fabric without prefix caching.
- **Question:** On real RDMA hardware, how much TTFT does KV transfer add when many prefill-to-decode transfers share oversubscribed uplinks, especially for multi-turn agent sessions where load-based decode choice moves the whole context?
- **Why scale-sensitive:** Contention grows with the number of concurrent transfers and fabric tiers crossed. Small testbeds put both pools under one switch, which hides it. L121 reports production KV transfer time near prefill time (median 1.10x), which contradicts the "network rarely matters" results measured on small clusters.
- **Follow-up searches:** "KV cache transfer network contention prefill decode disaggregation many nodes RDMA incast measurement 2025 2026"; "measured KV cache transfer latency disaggregated serving oversubscribed fabric real cluster NIXL Mooncake multi-turn migration".
- **Later work found:** NetKV (L120) and the optical network paper (L121) study this but only in simulation; NetKV names real-cluster validation as its most important next step. L126 is one node. **Not answered by measurement.**
- **Smallest hardware:** 2 nodes with RDMA NICs (for example 2 x 4 GPUs), with NIC rate limiting to emulate oversubscription and an agentic multi-turn trace. More nodes give real multi-tier contention, but rate limiting preserves the core effect.

### B3. Intra-GPU SM split behind a cluster router
- **Source kind:** small-scale eval. semi-PD, Bullet, Nexus, DuetServe, SGLang PD-Multiplexing all evaluate on one node with Poisson arrivals (semi-PD has one 4-node PP run but no scaling study). PD-Multiplexing blog lists "PD-disaggregation integration" as roadmap.
- **Question:** When many SM-partitioned instances sit behind a load-aware router with real arrivals, does their advantage over a disaggregated pool with a tuned PD ratio persist, or does pool-level ratio tuning recover most of it?
- **Why scale-sensitive:** Single-node comparisons pit SM partitioning against 1P+1D, where the ratio is fixed and one pool idles (L111). At larger pool sizes the disaggregated baseline gets finer ratio choices, so the gap may shrink. Under TP across GPUs, NCCL kernels also compete for SMs.
- **Follow-up searches:** "intra-GPU prefill decode SM partitioning cluster scale multi-node router comparison disaggregation 2026"; "semi-PD OR Bullet OR Nexus multi-node evaluation SGLang vLLM RFC prefill decode same GPU green context SM split".
- **Later work found:** RAPID-Serve (L122, AMD, abstract only) and PD-Multiplexing (L123), both single node. No multi-node or router-level comparison found. **Open.**
- **Smallest hardware:** One 8-GPU node running several instances behind a router (semi-PD already did a Dynamo routing test this way) preserves the router effect. TP interaction needs at least 2 GPUs per instance.

### B4. Attention-FFN disaggregation sensitivity to the network (weak for a thesis)
- **Source kind:** limitation. Step-3 cost analysis "assumes communication fully overlaps with computation and ignores network bottlenecks"; MegaScale-Infer notes cross-node communication at every layer.
- **Question:** How much does AFD throughput fall when the per-layer attention-to-FFN traffic crosses an oversubscribed or congested fabric?
- **Why scale-sensitive:** Traffic is per layer per micro-batch, so it grows with the number of attention and FFN instances.
- **Follow-up searches:** none beyond the cluster fetches (not one of the top 3 seeds).
- **Smallest hardware:** Step-3 used 32 Hopper GPUs; MegaScale-Infer 64. Below roughly 16 GPUs across 2+ nodes the phenomenon is mostly gone. Likely out of reach for a masters thesis.

## Coverage

- **Opened:** all 11 named candidates except POD-Attention (excluded per brief). Llumnix, Splitwise, Sarathi-Serve, NanoFlow, MegaScale-Infer: only arXiv pages opened, so OSDI/ISCA venues are not recorded as seen (DistServe OSDI '24 confirmed on USENIX page). Bullet v4 is retitled "Boosting LLM Serving through Spatial-Temporal GPU Resource Sharing".
- **Added beyond the candidate list:** Arrow, TokenScale, HeteroScale, FluidPD, Beyond the Buzz, NetKV, optical KV network, RAPID-Serve, SGLang PD-Multiplexing blog, Dynamo planner guide, Revisiting Disaggregated Serving.
- **Abstract-only:** HeteroScale (L117), FluidPD (L118), RAPID-Serve (L122). Their hardware scale is not recorded.
- **Could not open:** Dynamo planner guide at `/latest/` (HTTP 404, L125 marked unverified; v1.2.1 opened instead). The optical KV paper PDF was unreadable via WebFetch; the arXiv abstract page was read through Exa instead. Search-only leads not opened: SplitScaling (IJCAI 2026), BiScale (2602.18755), FlowKV (2504.03775), Drift (2504.14489), BanaServe (2510.13223), Mooncake FAST'25.
- **Long pages:** several fetches covered only the first 100k characters (DistServe, Llumnix, Bullet, Nexus, MegaScale-Infer, Arrow). Limitations or future work in the truncated tail may be missing.
