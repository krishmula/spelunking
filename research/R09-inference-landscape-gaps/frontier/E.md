# Sweep E: mixture-of-experts inference

All sources were fetched on 2026-12-02. Quotes come from the fetched page text. Some quotes are partial clauses because the fetch tool truncates long sentences.

## Scale audit table

| id | Paper | Eval hardware (GPUs x nodes) | Largest model | Workload realism | Limitation / future-work quote | Scale-sensitive effect left untested |
|---|---|---|---|---|---|---|
| L501 | MegaScale-Infer (2025) | 8 x 8 Ampere 80GB; also an H20/L40S cluster of unstated size | Mixtral 8x22B in the fetched text | Dataset taken from production | "does not reduce the per-token latency for an individual micro-batch." | Static popularity-based redundancy is untested under routing drift. Larger FFN pools, where per-connection volume shrinks, are untested. |
| L502 | Step-3 (2025) | 32 to 48 Hopper GPUs on RoCE; node count not stated | Step-3 (DSv3 cited, not rerun) | Fixed 4K/8K context; cost section is analytical | "today's interconnect limits the sparsity of MoE FFN if the goal is efficient decoding." | AFD versus a rerun wide-EP baseline with natural routing imbalance. Interconnect-bound sparsity limit on NVL72-class domains. |
| L503 | Insights into DeepSeek-V3 (ISCA '25) | Not given for inference | DeepSeek-V3 | Production system, no numbers | "Offloading these tasks to dedicated communication hardware could free up SMs" | Hardware asks are not evaluated. |
| L504 | MoE-Lightning (2024) | 1 T4/L4; 2 to 4 T4; one node | DBRX 132B | MTBench, HELM (offline batch) | "HRM presented in this work is limited to hardware within a single node." | GPU-GPU and multi-node transfer, and disk tier. |
| L505 | Semantic Parallelism / Sem-MoE (2026 v5) | 8 GPUs x 1 node (96GB) | Qwen3-30B-A3B | MMLU, LMSYS-chat, ShareGPT | "a 100% LAR may not be achieved in theory" | Multi-node locality, where cross-node traffic costs much more than in one server. |
| L506 | Occult (2025) | 4 PCIe A6000 x 1 node (inference) | DeepSeek-MoE (16B class) | Benchmarks | "some problems remain unsolved, such as workload balancing." | NVLink/IB, larger EP, and large models. Its PCIe-only win may shrink on NVLink. |
| L507 | CloudMatrix384 (2025) | 384 NPUs; decode EP320 | DeepSeek-R1 671B | Production design | "We discuss the future work of unifying VPC and RDMA planes" | The EP load-balancing evaluation was not in the readable text. |
| L508 | GRACE-MoE (2026 v3) | Up to 2 nodes x 4 RTX 3090/4090; PCIe and 25GbE | Qwen3-30B-A3B | Datasets; batch 128, 64 in / 16 out | "Our evaluation has been confined to academic hardware setups and moderate models." | Beyond 2 nodes, NVLink/IB, large models, and runtime drift. |
| L509 | CRAFT (2026) | 6 to 12 nodes x 8 A100 80GB NVLink | Kimi-K2 1T | Offline datasets | "As cluster size increases, overall load balancedness decreases and replication becomes more effective." | Live arrivals; decode-only behavior. |
| L510 | Baidu AFD study (2026) | Analytical; specs from H20 to GB300; only GEMM microbenchmarks measured | DeepSeek-V3 / Kimi-K2 configs | None (model) | "a promising approach for specific hardware-model combinations rather than a universal solution" | Any end-to-end AFD versus EP measurement with real routing. |
| L511 | JANUS (2026 v3) | Up to 4 nodes x 8 H100, IB 400G | DeepSeek-V2 and scaled-DS variants | ShareGPT with synthetic arrivals, plus a 24-hour production scaling trace | "Janus primarily targets state-of-the-art MoE models with many small-to-moderate-sized experts." | Above 32 GPUs and coarse-expert models. |
| L512 | ProMoE (2025 v3) | 1 RTX 4090, PCIe 4.0 | Mixtral (INT4) | ShareGPT; batch 1 to 4 | "designed specifically for low-latency, single-request LLM inference on edge devices." | Many requests: activated experts grow near-linearly with batch, so prefetch gains shrink. |
| L513 | Caching analysis, Lin et al. (2025) | Not stated in abstract | Not stated | Released traces | "prior work stopped at suboptimal caching algorithm and offered limited insights." | Batch > 1 and multi-GPU. |
| L514 | NCCL EP (2026 v3) | H100 EOS, 1 to 8 nodes (64 GPUs) | Qwen3-30B-A3B in vLLM | Synthetic token sizes | "NCCL EP currently only supports the hybrid NVLink-RDMA path." | NVL72 domains, beyond 8 nodes, and the HT mode. |
| L515 | Moebius (2026) | 8 H200 x 1 node NVLink | Qwen3-235B-A22B | Bursty vLLM-generator trace; Azure trace as motivation | "a direct path over RDMA remains future work" | The TP/EP crossover and switch cost across nodes. |
| L516 | UltraEP (2026 v3) | 64-GPU racks; serving prefill on 1 rack | DeepSeek-V3 671B | Poisson arrivals | "For memory-bound decode, the impact of compute-side imbalance is largely diluted by memory access latency." | Decode balancing, which is asserted to be unimportant but is not measured. |
| L517 | PreScope (2025) | V100/A100 32GB; GPU count not stated | Mixtral-8x7B | Batch 4 to 64 | "Future work will generalize the PreScope cost model to multi-GPU domains" | Multiple GPUs sharing PCIe root and NUMA. |
| L518 | Expert-as-a-Service (2025) | 16 x 8 Hopper, RoCE 8x400G | DeepSeek-R1 671B | ShareGPT capped at 768 output tokens; simulated failures | "We will also explore load-balancing algorithms specifically designed for EaaS in future works." | Expert balancing in a disaggregated expert pool; weak scaling beyond 64 GPUs. |
| L519 | Huawei Cloud MaaS / xDeepServe (2025 v6) | 288 to 480 NPU dies; production on 16 servers | DeepSeek (671B class) | Fixed 2K ShareGPT prompts; production inputs from 0 to 64K | "Load imbalance among experts leads to performance degradation." | No controlled split of dispatch/combine wait time into expert imbalance and attention imbalance. |
| L520 | Capacity-Aware Inference (2026 v5) | 8 H20 x 1 node, EP8 | Mixtral-8x7B / Qwen3-MoE | Offline batches of 8K x 512 | "maintaining performance becomes challenging under excessively low capacity factors" | Decode serving and EP > 8. |
| L521 | Afore (2026), follow-up | 2 x 8 A100 | GLM-4.5-Air 110B | Replayed drifting traces | "skewed routing reduces normalized throughput by 11.9% under monolithic execution and by 20.1% under AFD." | How the AFD skew penalty grows with FFN pool size. |
| L522 | Per-step LB engine (2026), follow-up | Trace-driven; analytic layer time; kernel, RTL, FPGA | Qwen3-30B-A3B traces | Real routing traces (GSM8K, WildChat) | "averages 0.42 at G=16" (mean/max per-rank load) | End-to-end decode step time on real multi-node EP. |
| L523 | METRO (2025), follow-up | 8 A100 real; 8/16 B200 simulated | Qwen3-30B-A3B real; DeepSeek-V3 simulated | Datasets | "balancing the number of tokens processed per GPU increases the number of activated experts" | Real measurement above 8 GPUs and on large models. |
| L524 | vLLM wide-EP blog (2025) | H200 cluster on IB, size not given | DeepSeek | Community benchmark | (no limitation stated) | No published per-step decode imbalance breakdown. |
| L525 | vLLM AFD plugin (2026) | Ascend 910C | DeepSeek-V3.2 W8A8 | Forced-balanced expert IDs | "needs more large-scale testing across different hardware backends." | AFD under natural routing. |
| L526 | vLLM-Ascend EPLB docs | n/a | n/a | n/a | "around 8 experts per die, the EPLB benefit may be comparable to its overhead." | Data behind the threshold is not published. |
| L527 | Adaptive multi-GPU offloading (2026), follow-up | 2 to 8 L4 / PRO 6000 / B200 per host | GLM-5.2 | AIME, SWE-bench agentic | (no limitations section) | Uses TP and rejects EP, so offloading under EP is still unmodeled. |
| L528 | RankCast (2026), follow-up | 2 x 8 H800 RoCE, SGLang+DeepEP | Qwen3.5-397B-A17B | WildChat, ShareGPT | "experiments use at most 16 GPUs" (paraphrase of the untested-scope note) | Decode gain at EP > 16, and combination with placement. |

## Seeds

### E1: Expert load balancing inside an attention-FFN disaggregated (AFD) FFN pool
- **Source kind:** future work (L518 EaaS) plus small-scale eval (L521 Afore).
- **Question:** As the FFN pool grows from 16 to 64 or more GPUs, how does the extra throughput loss that AFD suffers from routing skew change? Does replication, live reconfiguration, or neither recover it under real, drifting routing?
- **Why scale-sensitive or open:**
  - EaaS defers load balancing for disaggregated experts to future work [L518].
  - MegaScale-Infer uses static popularity-based redundancy [L501].
  - Afore measures a skew penalty of 20.1% under AFD versus 11.9% monolithic, but on only 16 A100s and one model [L521].
  - Baidu's analytical study says AFD tolerates imbalance less well than large EP [L510].
  - The vLLM AFD plugin benchmarks use forced-balanced expert IDs [L525].
  - With more FFN ranks there are fewer experts per rank, so skew should hurt more; CRAFT shows this trend for plain EP [L509].
- **Follow-up searches:** "expert load balancing for attention-FFN disaggregated MoE serving redundant experts FFN pool"; "SGLang attention FFN disaggregation AFD expert load balancing RFC 2026".
- **Later work:**
  - Afore [L521] and JANUS [L511] address it at 16 to 32 GPUs.
  - The vLLM AFD plugin [L525] avoids the question.
  - No source measures the penalty as a function of pool size. Partly answered.
- **Smallest hardware:** One 8-GPU node split into 4 attention and 4 FFN ranks, with real routing traces, can measure the skew penalty at small pool size. A trace-driven step model, calibrated on that node, can extrapolate to larger pools. Two 8-GPU nodes (Afore's scale) would confirm the trend.

### E2: What should decode balancing target at wide EP, and does it matter?
- **Source kind:** small-scale eval and conflicting claims.
- **Question:** As EP grows from 8 to 64 GPUs, how does decode step time split into these parts?
  - The weights matmul on the busiest rank, driven by activated experts per rank.
  - Token-count imbalance.
  - Dispatch/combine waiting.
- At which experts-per-rank ratio does EPLB stop paying?
- **Why scale-sensitive or open:**
  - UltraEP asserts that decode imbalance is "largely diluted" by memory access and does not balance decode [L516].
  - METRO shows that token balancing raises the number of activated experts and loses 11 to 22% to activated-expert balancing. It used 8 real A100s; its 16-B200 results are simulated only [L523].
  - On real routing traces, the mean-to-max per-rank load falls from 0.42 at G=16 to 0.24 at G=64 [L522].
  - xDeepServe reports dispatch/combine latency variance up to about 10x at EP288 [L519].
  - vLLM-Ascend says EPLB is roughly break-even at about 8 experts per die [L526].
  - RankCast gets a 6 to 11% decode TPOT gain at 16 GPUs [L528].
  - No source measures a decode step budget across EP degree. As EP grows, each rank holds fewer experts, so the memory-bound argument may flip.
- **Follow-up searches:** "decode stage expert load imbalance wide expert parallelism EPLB effectiveness measurement vLLM SGLang"; "github vllm OR sglang issue EPLB decode imbalance rebalance interval wide-EP benchmark results".
- **Later work:** [L522] [L523] [L528] [L524] [L526]. Each covers one piece at 8 to 16 GPUs or in simulation. Not answered.
- **Smallest hardware:**
  1. Capture real routing traces on one GPU (Qwen3-30B-A3B).
  2. Measure the per-rank weights matmul cost as a function of activated experts and tokens on one GPU.
  3. Replay the traces for G = 8 to 64.
  4. Validate on one 8-GPU node, plus 2 nodes if available.

  This preserves the phenomenon because the busiest rank's cost is a local kernel cost.

### E3: Offloading cost model for several GPUs that share host memory and PCIe, under EP
- **Source kind:** future work (L517 PreScope; L504 MoE-Lightning, single node only).
- **Question:** When 2 to 8 GPUs on one host fetch experts from shared CPU DRAM, how do PCIe switch sharing, NUMA, and EP routing change the best caching and prefetch policy? Do single-GPU cost models mispredict?
- **Why scale-sensitive or open:**
  - PreScope names a multi-GPU extension as future work [L517].
  - ProMoE's gain shrinks with batch size [L512].
  - The 2026 multi-GPU offloading paper sidesteps the question by using TP. It rejects EP as "prone to load imbalance" and profiles contention only for its own TP scheme [L527].
  - Contention grows with GPUs per PCIe switch.
- **Follow-up searches:** "MoE expert offloading multi-GPU expert parallelism prefetching cost model 2026 arxiv"; "offloading MoE experts across multiple GPUs node CPU memory pool expert parallel serving PCIe contention 2026".
- **Later work:** [L527] covers TP only. Harvest (NVLink peer caching) appeared in search results but was not opened. Not answered for EP.
- **Smallest hardware:** 2 to 4 GPUs in one host, ideally two behind one PCIe switch and two behind separate switches. Consumer or L4 GPUs suffice.

### E4: Do affinity grouping and locality routing still pay on NVLink/IB clusters with large models?
- **Source kind:** limitation (L508 GRACE-MoE, L506 Occult).
- **Question:** GRACE-MoE ran on PCIe and 25GbE and Occult on PCIe A6000s, so their wins may come from slow links. Does the gain shrink on NVLink plus 400G IB with DeepEP-class kernels and 256 to 384-expert models? CRAFT says imbalance grows with cluster size [L509].
- **Follow-up searches:** None beyond the replication search that surfaced CRAFT. Lower confidence.
- **Smallest hardware:** One 8-GPU NVLink node versus the same GPUs with peer-to-peer disabled, to separate the link-speed effect.

### E5: Measured AFD versus wide-EP crossover with real routing
- **Source kind:** small-scale or analytical eval (L510 is analytical; L502 has a cited baseline; L525 uses forced balance).
- **Question:** For a fixed model, which side wins at equal GPU count when routing is natural, not forced-balanced? Does the crossover follow Baidu's prediction about expert granularity?
- **Why open:** No source in this sweep runs both designs end to end on the same cluster with natural routing.
- **Follow-up:** No dedicated searches. JANUS [L511] and Afore [L521] compare against EP baselines at 16 to 32 GPUs.
- **Smallest hardware:** 2 nodes x 8 GPUs. Below that, AFD's network cost is not representative.

## Coverage
- **Searched:** expert replication and load balancing; attention-FFN disaggregation; offloading and caching; DeepEP and all-to-all; decode EPLB effectiveness; AFD load balancing; multi-GPU offloading.
- **Opened:** every row L501 to L528.
- **Fetch failures:**
  - The Moebius PDF and the RankCast PDF returned unreadable binary; their HTML versions were read instead.
  - CloudMatrix384's evaluation-setup section and the closing part of MegaScale-Infer were not readable in the fetched slices. Their rows rely on the design section and the first slice.
- **Not opened:** Harvest (2602.00328), MoE-Prefill (2605.02960), AFD-Ledger (2608.04502), optimal A/F ratios (2601.21351), ISER-MoE (2611.09008), predictive replication (2605.11537), DALI, ExpertFlow, MoE-Infinity, Fiddler, the SGLang EPLB docs, and DeepEP itself.
