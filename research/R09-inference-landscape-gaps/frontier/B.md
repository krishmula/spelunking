# Sweep B: P/D disaggregation, KV transfer, KV storage tiers

Ledger: `frontier/B.tsv`, rows L201 to L234. All rows fetched 2026-12-02. Quotes come from pages opened with WebFetch, or from PDFs converted with pdftotext (IMPRESS, PolarKV, EuroMLSys '26).

## Scale audit table

| id | Paper | Eval hardware (GPUs x nodes) | Largest model | Workload realism | Limitation / future-work quote | Scale-sensitive effect left untested |
|---|---|---|---|---|---|---|
| L201 | DistServe (2024) | 8 A100 x 4 nodes, 25 Gbps cross-node | OPT-175B | ShareGPT/HumanEval/LongBench, Poisson arrivals | "We leave both as future work." (fault tolerance, preemption); "the dependency between prefill and decoding instances introduces the risk of fault propagation" | Failure blast radius grows with the number of P instances feeding one D and with decode batch size. Not measured. |
| L202 | TetriInfer (2024) | 4 V100 x 1 node, emulated network | OPT-13B | ShareGPT-derived, synthetic mix | "we cannot explore either of these ideas in this work due to limited access to high-end hardware" | Real cross-node transfer. Interference at multi-node scale. |
| L203 | DéjàVu (2024) | 2 A100 per VM, 40 Gbps between VMs, pipeline stages | BLOOM-176B | Poisson, LMSys output lengths | "Due to limited budget, we use our simulator to model a large number of machines." | Planner and fault-tolerance gains at many machines are simulated, not measured. |
| L204 | CachedAttention (2024) | 4 A100 x 1, 128 GB DRAM, 10 TB SSD | LLaMA-2 70B | ShareGPT, Poisson arrivals | No limitations or future-work section | Many engines sharing a tier. Remote or pooled tier. |
| L205 | MemServe (2024) | 8 H800 x 1 | Llama2-13B | ShareGPT/LooGLE/ReAct, Poisson | "We have not implemented RDMA-based transmission because we only have a single AI machine." | Global prompt-tree staleness and pool traffic across nodes. |
| L206 | Mooncake (2024; v5 2026) | 8 A800 per node, RDMA up to 800 Gbps, up to 10P+10D | dummy LLaMA2-70B architecture | 23,000-request real trace + Poisson | "we plan to dynamically balance prefill and decoding instances." | Dynamic P/D balance. Answered later by others (see B4). |
| L207 | P/D-Serve (2024) | Ascend NPUs, tens of thousands in production, hundreds in mirror | Pangu (size not given) | Real-service data | "not consider request migration in this paper due to maintained streaming" | Recovery of in-flight requests on failure. |
| L208 | KVDirect (2024) | 8 H100 x up to 4, 400 Gbps RDMA per GPU | Mistral-Large 123B (random weights) | arXiv/ShareGPT, Poisson | "we propose to occasionally switch the role of prefill and decode workers" | Role switching. Idle prefill memory used as a prefix cache. |
| L209 | HexGen-2 (2025) | ~20 mixed GPUs (H100/A100/L40/A6000), rented | Llama-2 70B | Azure Conversation, scaled rate | No explicit limitations; optimality checked on one small case | Placement quality on larger heterogeneous pools. |
| L210 | Adrenaline (2025) | 8 A100 x 1, NVLink | Llama-2 13B | ShareGPT/OpenThoughts | "the benefits for TPOT diminish when the request rate is higher than 3" | Attention offload across nodes, not just over NVLink. |
| L211 | FlowKV (2025) | 8 A100 x 1; L20+H20 over ENI | Llama-3.1-70B | LongBench + synthetic, Poisson | No limitations or future-work section | Transfer at multi-node scale on RDMA. |
| L212 | DynaServe (2025) | 4 A100 x 2, RoCE | Qwen-2.5-72B | Real length traces, Poisson; one BurstGPT replay | No limitations section | Elastic split at more than 2 nodes. |
| L213 | semi-PD (2025) | up to 32 A100-40G x 4; 8 H200 | DeepSeek-V3 671B | ShareGPT/LongBench/MATH, Poisson | "The limitation of such a scheme is the parallel patterns have to be the same for prefill and decode phases." | Real bursty arrivals. |
| L214 | TaiChi / "Aggregation or Disaggregation?" (2025) | 8 A100 x 1 | Qwen2.5-32B | ShareGPT/arXiv, Poisson | "Due to single-node limitations" (model choice) | Multi-node results come only from Vidur simulation. |
| L215 | Strata (2025) | 8 H200 x 1 (1.6 TB DRAM); GH200 | Llama-3.1-70B | Real datasets, Poisson | "Strata focuses on memory management and scheduling within single compute instances." | Shared or remote tier across instances. Disk tier not benchmarked. |
| L216 | LMCache (2025) | 8 H100 x 1; remote store at 15 Gbps | Qwen3-Coder-480B FP8 | Two company traces (time-compressed) + benchmarks | "the loading delay may even surpass the prefill delay, particularly when the input context is short or model is small" | Many engines contending for one remote store. Adaptive load-vs-prefill. |
| L217 | IMPRESS (FAST '25) | 1 A100, one 5 GB/s SSD | OPT-30B | Synthetic prefix reuse from few-shot prompts | "Due to the lack of open-source, real-world datasets for prefix reuse" | Multi-GPU, multi-SSD, shared storage. |
| L218 | Tutti (2026) | 2 H100 x 1, 4 NVMe SSDs | GLM-4-9B-1M (TP2) | LEval/LooGLE, Poisson | "Our current prototype does not yet optimize this remote path." | Remote or multi-node SSD-backed KV. |
| L222 | Remote KV tiers for CP prefill (2026) | 8 B300 per node, PCP8, one engine | GLM-5.3 FP8 MoE | Production request replay | "contention from several engines on shared instances is estimated, not measured." | Multi-engine contention. The predicted prompt-length threshold is unmeasured. |
| L224 | Management Scaling Paradox (EuroMLSys '26) | 2 RTX 4090 nodes, 200 Gbps BlueField-2 | Llama-3.1-8B | Four synthetic workload shapes | "grows to 79% of achievable TTFT as the cache warms" | How coordination overhead grows past 2 nodes. |

Follow-up sources (L219-L221, L223, L225-L234) are listed in the seeds that use them.

## Seeds

### B1. Recovering in-flight requests when a P or D instance fails

- **Source kind:** future work (DistServe [L201]: fault tolerance "We leave both as future work") and limitation (P/D-Serve [L207] does not migrate requests). GhostServe [L225] says it directly: "how to provide fault tolerance for both prefill and decode workers remains an open question."
- **Question:** A prefill instance, a decode instance, or the KV transfer between them can fail. In each case, can the in-flight requests resume from KV that already exists somewhere (prefill HBM, transfer staging, a shared Mooncake/LMCache store)? Today they are aborted. What does resuming cost in steady state (replication or retained-KV overhead) compared with re-prefill on recovery?
- **Why scale-sensitive or open:** The number of requests lost per failure grows with decode batch size and with the P:D fan-in. Failure frequency grows with instance count. Whether retained-KV recovery beats re-prefill depends on store bandwidth against prefill rate (the B*=sR condition in [L222]). Production stacks only detect, abort, time out, and restart: [L228] "fails any in-flight requests bound to it". Leak and crash bugs are still open or were closed unfixed ([L229] HBM leak on P crash, closed as not planned; [L230] decode segfault after prefill restart, open).
- **Follow-up searches:** "fault tolerance for prefill-decode disaggregated LLM serving, recovering from decode instance failure, KV cache replication, 2025 paper"; "decode instance failure during KV cache transfer in vLLM or SGLang PD disaggregation, request recovery, GitHub issue or RFC".
- **Later work found:** KevlarFlow and RaidServe (search results only, not opened) address TP/pipeline failures, not P/D. LUMEN [L226] handles generic worker-failure recovery, but its abstract never mentions P/D. GhostServe [L225] is intra-node only and calls P/D open. KVQuake [L227] is a fault-injection tool (one host, 63 requests) with no recovery design. The xLLM tech report claims P/D fault recovery (search snippet only, not opened). **Not answered.**
- **Smallest hardware:** one 8-GPU node running 2P+2D with an LMCache/Mooncake CPU store, killing processes, keeps the semantics and the blast-radius-versus-batch-size curve. Reproducing the RDMA/NIXL endpoint failure modes in [L230] needs 2 nodes with RDMA NICs.

### B2. Many engines contending for one shared remote KV tier, and when to load versus recompute

- **Source kind:** limitation and small-scale evaluation. [L222]: "contention from several engines on shared instances is estimated, not measured". [L216] calls for adaptive load-vs-prefill but does not build it. [L215] covers a single instance only. [L218] leaves the remote path unoptimized. [L204], [L217] each used one GPU or one node.
- **Question:** As N engines share one remote KV tier (Valkey, Mooncake Store, LMCache server), how do per-hit load time and tail TTFT change with N? Does a per-request load-or-recompute rule, based on predicted B per request against B*=sR and the fixed per-hit cost T0, keep the hit-rate gain without the unstable queue that [L222] saw (p99 83 s with GPUs 7% busy)?
- **Why scale-sensitive:** Pooling raises hit rate with more engines, but delivered bandwidth per engine falls. [L222] also shows that the server thread count, not the media, set B. B* grows with prefill speed R, so on faster GPUs (B300 versus A100) remote hits pay off less. The paper estimates only that six engines would draw about 2 GB/s.
- **Follow-up searches:** "shared remote KV cache pool across many inference instances network bandwidth contention evaluation, distributed KV cache store multi-node 2025 2026"; "multiple vLLM engines sharing one LMCache or Mooncake store, measured throughput as number of engines increases, KV load or recompute decision under bandwidth contention".
- **Later work found:** PolarKV [L223] (production cloud pool) finds KV loading network-bound, but the excerpts read did not include a contention-versus-engine-count study or a load-or-recompute policy. An LMCache RFC (search snippet only) measured 3 CPU instances over TCP on one host and says "cross-node Mooncake is not yet measured". **Partly open:** no measured N-engine contention curve and no evaluated load-or-recompute admission rule.
- **Smallest hardware:** 1 node with 4-8 GPUs running one small engine per GPU against one store process, with store bandwidth throttled (single server thread or `tc`) so that B is near B*=sR for that GPU and model. The phenomenon depends on the B/B* ratio, not on absolute scale.

### B3. Coordination-plane overhead of cross-node prefix sharing as node count grows

- **Source kind:** small-scale evaluation. [L224] measures user-space management overhead (RPCs, per-chunk locks, copies, fragmentation) reaching "79% of achievable TTFT as the cache warms", on 2 RTX 4090 nodes. [L205] notes that the global prompt tree goes stale because the scheduler "is unaware of local eviction events".
- **Question:** How do lookup and coordination latency and directory hot-spotting grow with the number of P and D nodes and with hot-prefix skew? Does a coordination-free addressing scheme (content-hashed placement, as in [L224]) keep its advantage past 2 nodes?
- **Why scale-sensitive:** Per-transfer RPCs to one directory/master and per-chunk locking grow with node count and request rate. Two nodes cannot show a central-coordinator bottleneck. The LMCache-Mooncake blog (search snippet only) reports lookup p99 inflation from a shared worker pool, a contention effect that worsens under load.
- **Follow-up searches:** covered by the two B2 queries, which surfaced [L224] and the LMCache/Mooncake engineering posts. No dedicated third query was run.
- **Later work found:** none that scales [L224]'s measurement. **Open, but evidence is thin.** It rests on one workshop paper.
- **Smallest hardware:** 4 or more nodes with RDMA NICs (consumer GPUs are fine, since the model is 8B). One node cannot reproduce cross-node directory traffic.

### B4. Dynamic P/D ratio and role switching (mostly answered)

- **Source kind:** future work. Mooncake [L206]: "we plan to dynamically balance prefill and decoding instances". KVDirect [L208]: "switch the role of prefill and decode workers". Small evaluations: [L212] (8 GPUs), [L214] (single node).
- **Follow-up searches:** "dynamic adjustment of prefill and decode instance ratio in disaggregated LLM serving, role switching between prefill and decode instances, 2025 paper"; "NVIDIA Dynamo planner documentation dynamically scaling prefill and decode workers based on SLA".
- **Later work found:** Arrow [L219] (role flipping, replayed service traces, 16 H20); FluidPD [L220] (in-place elasticity, Azure traces); Dynamo Planner [L221] (replica scaling in production). DOPD, TokenScale and BanaServe appeared in search results but were not opened. **Largely answered.** The remaining sliver: flip cost when in-flight decode KV must move across nodes under bursts, at more than 2 nodes. This overlaps sweep G (autoscaling); deprioritize.
- **Smallest hardware:** 2 nodes x 8 GPUs, as in [L219].

### B5. Network break-even for disaggregation with modern attention (mostly answered)

- **Source kind:** small-scale evaluation. [L201] used 25 Gbps; [L202] emulated the network; [L203] used 40 Gbps VMs; [L209] rented GPUs with uneven bandwidth; [L210] tested NVLink only.
- **Follow-up searches:** "prefill decode disaggregation over commodity Ethernet without RDMA, KV cache transfer bandwidth requirement GQA MLA, when disaggregation stops paying off".
- **Later work found:** Prefill-as-a-Service [L231] measured hybrid-attention KV over Ethernet at 13 Gbps for a 96-GPU deployment. [L232] derives the crossover analytically (74-111 Gbps per stream for 70B MHA; much lower for GQA/MLA). NetKV [L233] studies network-aware placement in a 64-GPU simulation. **Largely answered.** One measured gap remains: dense GQA models over a fluctuating commodity link with bursty arrivals.
- **Smallest hardware:** 2 nodes with a throttleable Ethernet link.

## Coverage

- **Searched:** P/D disaggregation systems (2024-2026), KV transfer engines (NIXL, Mooncake, KVDirect, FlowKV), KV storage tiers (CachedAttention, IMPRESS, Strata, Tutti, LMCache, PolarKV), dynamic P/D ratio, fault tolerance in P/D serving, shared-store contention, and cross-datacenter KV transfer. Engineering sources: Dynamo Planner docs, NIXL repo, llm-d docs, and vLLM issues.
- **Opened but only partly read:** WebFetch read the first 100k characters of long arXiv HTML pages, so tails of DistServe, Mooncake, LMCache, CachedAttention, Strata, Tutti, DéjàVu, TaiChi and Arrow (mostly references and appendices) were not read. FluidPD, LUMEN and NetKV: abstract pages only. The IMPRESS, PolarKV and EuroMLSys PDFs were unreadable through WebFetch; they were read after pdftotext conversion.
- **Seen only as search snippets (not in ledger, not counted):** DOPD, TokenScale, BanaServe, OOCO, KevlarFlow, RaidServe, Tarragon, xLLM tech report, AdaptCache, HiState, Range, TripleKV, Crusoe MemoryAlloy, LMCache RFC #4266, LMCache-Mooncake blog, SGLang PRs #36612 and #6263, SGLang issue #13054, "Prefill/Decode-Aware Evaluation on Emerging AI Accelerators", and "Revisiting Disaggregated LLM Serving for Performance and Energy".
- **Not covered:** Splitwise (foundational; no seed came from it), MoE expert disaggregation (sweep E), and cluster autoscaling beyond the B4 check (sweep G).
- **Fetch failures:** none left unresolved. Every ledger row has a quote from an opened page.
