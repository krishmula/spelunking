# Sweep K: serving new architectures and modalities

Area: hybrid attention/SSM and linear-attention serving, diffusion LLM serving, multimodal and omni serving, diffusion transformer (image/video) serving. All pages fetched 2026-12-02. Ledger: `frontier/K.tsv` (L1101 to L1131).

## Scale audit

| id | paper | eval hardware (GPUs x nodes) | largest model | workload realism | limitation / future-work quote | scale-sensitive effect left untested |
|---|---|---|---|---|---|---|
| L1101 | Marconi (MLSys 2025) | 8 A100-40GB x 1 (Jamba on 4) | Jamba-1.5-Mini 52B (12B active) | Real datasets (LMSys, ShareGPT, SWE-Agent), synthetic arrival timing | "we only evaluate Mamba/SSMs, a representative architecture." | Cache pressure from many tenants and long agent sessions; interaction with preemption, CPU tiering, PD transfer of atomic state |
| L1102 | Jenga | 1 H100 or 1 L4 | 70B-class (FP8); Jamba 52B | Benchmarks plus 20-request burst | "We leave the full support of serving multiple models as a future work." | Fragmentation from large LCM pages when many layer types and many requests share memory |
| L1111 | Fast-dLLM | 1 A100-80GB | LLaDA/Dream (~8B) | Benchmarks, batch 1 to 32 | LLaDA "throughput plateaus after batch size 8" | Serving under arrivals; whether compute-bound dLLM decode loses its edge over AR at production batch |
| L1112 | dLLM-Cache | RTX 4090 (1 for TPS) | LLaDA 8B | Benchmarks, batch 8/1 | "Without memory management systems such as PagedAttention, caching intermediate features increases memory overhead" | Feature-cache memory at many concurrent long requests |
| L1113 | dLLM-Serve | 1 RTX 4090 or 1 L40S | LLaDA-8B | LiveBench, OSC, BurstGPT at set RPS | "Future work will explore a Budgeting-Aware Scheduler that incorporates look-ahead planning." | TP/multi-GPU, MoE dLLMs (100B), scheduler beyond FCFS |
| L1118 | ModServe | 128 A100 (16 DGX) | 90B in characterization; 26B end-to-end | Production inter-arrival times and image counts | "production deployments may involve even larger model sizes affecting image encoding ratios in TTFT, which we defer to future work." | Encode/prefill ratio shifts with larger LMs and newer GPUs |
| L1119 | EPD disaggregation | 8 A100 (node count not stated) | InternVL2-26B | Synthetic plus NextQA/Video-MME | "traditional aggregated serving can outperform disaggregated approaches due to superior GPU utilization" | Cross-node visual-token migration cost; heterogeneous encoder hardware |
| L1120 | ElasticMM | 8 A800 x 1 | Llama3.2-Vision-11B | Poisson plus production trace | "In future work, we plan to extend our evaluation to large-scale, multi-node clusters." | Inter-node communication for elastic reallocation |
| L1121 | HydraInfer | 32 H20 x 4 | 7B | Production inter-arrival times | "The disaggregation method and number of instances are fine-tuned for a particular workload pattern." | Drifting workloads; larger LMs |
| L1124 | Cornserve | 16 A100 x 2 | InternVL 3 38B | Partly reconstructed real multimodal dataset; Poisson for text | "Optimizing latency SLO or goodput is a non-goal for this work and can be a good future direction." | SLO-aware scheduling across thinker/talker/vocoder; planner tractability at many GPUs |
| L1125 | vLLM-Omni | 2 x 80GB devices (virtualized) | Qwen3-Omni (30B thinker) | First 100 queries per dataset, no arrivals | "vLLM and SGLang only support their thinker part" | Concurrency and arrivals; comparison against strong baselines |
| L1126 | xDiT | 2 x 8 L40 (Ethernet); 8 A100 x 1 | Flux.1-dev 12B | Single-request latency | "PipeFusion encountered NCCL timeout issues when scaled to 16 GPUs, resulting in missing data." | Any arrival-driven serving |
| L1127 | DDiT | 8 H800 x 1; 8 servers emulated | STDiT-v3 1.1B (+4.8B T5) | Synthetic arrivals | "no open-source real-world T2V workload trace was available" | Real multi-node step-level DoP changes; larger video DiTs (14B) |
| L1128 | TetriServe | 8 H100 x 1; 4 A40 x 1 | FLUX.1-dev | Poisson, DiffusionDB prompts | "requests arrive following Poisson processes" | Video, multi-node, bursty arrivals |
| L1129 | GenServe | 8 RTX PRO 6000 Blackwell x 1 | Wan2.2-T2V-5B | 100-request synthetic Poisson/bursty traces | "the longest-running videos accumulate multiple preemption cycles, each incurring state-save and context-switch overhead" | Preemption cost with 14B video models and cross-GPU state |
| L1130 | GF-DiT | 4 H20 x 1; 8 A100 x 1 | Wan2.2-5B, Qwen-Image | Synthetic calibrated traces | "latency results for policies with failures are optimistic" | Multi-node; real traces |

Engineering sources (L1103 to L1107, L1117, L1123, L1131) are listed in the ledger and cited under seeds.

## Seeds

### K1. Recurrent-state cache tiering and preemption for hybrid models
- **Source kind:** future work and small-scale eval (Marconi on 8 A100 with a 7B hybrid; SGLang names HiCache for linear layers as future work).
- **Question:** When a hybrid model (Gated DeltaNet / Mamba-2 plus attention) serves many concurrent long agent sessions, which recurrent-state snapshots should live in HBM, which should move to CPU or SSD, and when a request is preempted, should its multi-MiB state be swapped, recomputed, or rebuilt from a nearby checkpoint? Neither vLLM nor SGLang has a stated policy. vLLM keeps one snapshot per block (528 to 672 tokens), and those snapshots fill the pool ([L1107]). Short prompts get near-zero hits ([L1106]). SGLang lists HiCache support as open ([L1103], [L1105]). Preemption is not on either roadmap.
- **Why open / scale-sensitive:** One Mamba state is about 2.57 MiB per sequence ([L1104]), and one page equals the bytes of about 4K attention tokens. So the swap-or-recompute tradeoff differs from KV paging, and it gets worse as concurrency, session length and tenant count grow. Marconi measured hit rate on one node with synthetic arrival timing. It did not test memory pressure from many sessions or tiering.
- **Follow-up searches:** "arxiv 2025 hybrid model Mamba state serving prefix caching memory management vLLM SGLang"; "vLLM mamba prefix caching align mode hybrid model preemption CPU offload Mamba state github issue 2026".
- **Later work:** SuffixReplay [L1108] reports 2.3 to 4.3x SGLang throughput when the working set exceeds HBM, but it rebuilds states approximately (91 to 100% quality). FrontierReplay [L1109] places exact checkpoints at turn and branch boundaries. LinearKV [L1110] targets position-independent reuse. These papers cover checkpoint placement and approximate rebuilds. None covers exact multi-tier placement or a preemption policy for recurrent state, as far as the abstracts show. Partly answered.
- **Smallest hardware:** 1 GPU (24 to 80 GB) with a 4B to 12B hybrid (Qwen3.5-4B, Nemotron-Nano-12B-v2) and host memory. Replay multi-turn agent sessions until HBM overflows.

### K2. Diffusion LLM serving beyond one GPU and one 8B model
- **Source kind:** small-scale eval and future work (Fast-dLLM, dLLM-Cache, dLLM-Serve all use 1 GPU; "Budgeting-Aware Scheduler" is future work).
- **Question:** Do the serving gains for dLLMs hold for a 100B MoE dLLM (LLaDA2.0-flash) under tensor parallelism and real arrivals? The gains come from block-level continuous batching, elastic block size, and amortized CPU dispatch. Each forward pass is compute-bound and works on a whole block, so the batch that saturates the GPU and the step-time variance change with TP and with MoE expert routing.
- **Why scale-sensitive:** Fast-dLLM finds dLLM throughput plateaus at batch 8 while AR keeps scaling ([L1111]). The characterization study finds that only 24% of single-request time is GPU compute on one H200 ([L1116]). With TP8, kernels get smaller and synchronization more frequent, so the CPU-dispatch share and the convergence spread could grow or shrink. No source measures this.
- **Follow-up searches:** "arxiv 2025 diffusion language model serving system batching engine throughput dLLM inference system"; "SGLang diffusion language model LLaDA support serving batching multi-GPU 2026 blog".
- **Later work:** BlockServe [L1114], Optimus [L1115], dLLM-Serve [L1113] and the characterization study [L1116] cover single-GPU batching and scheduling for 7B to 8B models. SGLang serves LLaDA2.0-flash at TP8 on 8 H20 but reports only single-stream speed, and batching was "reviewing" ([L1117]). Answered for one GPU. Open for TP and MoE under load.
- **Smallest hardware:** 1 GPU for the 8B regime. To keep the TP and MoE effect, use 4 to 8 GPUs in one node (LLaDA2.0-mini or flash).

### K3. When encoder disaggregation pays: a crossover model for EPD
- **Source kind:** limitation (EPD: aggregated serving "can outperform"; vLLM: "benefit depends on load and resource allocation").
- **Question:** Can the EPD win or loss be predicted from encode/prefill compute ratio, concurrency, embedding transfer cost, and embedding-cache hit rate, and can the split be adapted online? vLLM's GB200 run is worse at concurrency 16, breaks even at 32, and wins at 64 to 128 ([L1123]). Its cross-encoder reuse result is a single best-case run, and asynchronous publication still duplicates cold work.
- **Why scale-sensitive:** The crossover moves with LM size (ModServe defers larger models, [L1118]), GPU generation, and intra-node vs cross-node transfer (EPD names visual-token migration as a bottleneck, [L1119]). ElasticMM [L1120] and the cross-tier paper [L1122] are single-node or 2 to 4 GPU studies. HydraInfer [L1121] tunes its config to one workload pattern.
- **Follow-up searches:** "vLLM encoder disaggregation EPD multimodal encoder cache transfer RFC github"; "arxiv 2026 multimodal LLM serving vision encoder disaggregation multi-node heterogeneous GPUs embedding transfer".
- **Later work:** vLLM EPD [L1123] (production path, load-dependent results, no model of the crossover). HydraInfer [L1121] picks a hybrid split offline. No source found builds an online crossover model. Open.
- **Smallest hardware:** 2 to 4 GPUs in one node with a shared-storage or TCP EC connector is enough to see the crossover. The cross-node transfer part needs 2 nodes.

### K4. Step-level DiT serving across nodes with real arrivals
- **Source kind:** small-scale eval (all DiT serving papers use one node and synthetic arrivals; DDiT emulates multi-node).
- **Question:** Do step-level parallelism schedulers (TetriServe, DDiT, GF-DiT, GenServe) keep their SLO gains when degree-of-parallelism changes cross nodes or an NVL72 domain, and when video and image requests arrive in bursts?
- **Why scale-sensitive:** Gains come from changing SP degree per step. Cross-node SP adds communication: xDiT hit NCCL timeouts at 16 GPUs ([L1126]), and TetriServe's SP2/SP4 is worse over PCIe ([L1128]). Preemption state-save costs grow with video length ([L1129]). The NVL72 work is single-request only ([L1131]).
- **Follow-up searches:** "arxiv 2025 serving system diffusion transformer video generation SLO scheduling"; "multi-node video diffusion transformer serving cluster production trace scheduling sequence parallelism 2026 arxiv".
- **Later work:** GenServe [L1129] and GF-DiT [L1130] are still single-server with synthetic traces. TRT-LLM NVL72 [L1131] does single-stream latency only. Open, but a thesis budget may not reach it.
- **Smallest hardware:** 2 nodes x 8 GPUs with RDMA, or one NVL72 domain. A single node does not preserve the effect.

### K5. SLO-aware scheduling for omni (thinker/talker/vocoder) pipelines
- **Source kind:** future work (Cornserve: SLO/goodput "a non-goal"; vLLM-Omni tests on two devices against HF Transformers).
- **Question:** How should a multi-stage speech-output pipeline share GPUs between stages when audio has real-time-factor deadlines and arrivals are bursty?
- **Why open:** Cornserve [L1124] optimizes throughput on 2 nodes. vLLM-Omni [L1125] reports gains against weak baselines with no arrival process. Cross-stage queueing is untested.
- **Follow-up searches:** one ("arxiv 2025 omni model serving speech audio multimodal disaggregated thinker talker inference system"). Lower priority, so it got fewer follow-up checks.
- **Later work:** none found that does SLO scheduling across these stages. Open.
- **Smallest hardware:** 2 to 4 GPUs with Qwen2.5-Omni-7B or Qwen3-Omni-30B-A3B.

## Coverage

- **Searched:** hybrid/Mamba prefix caching (papers, vLLM and SGLang blogs, issues, PRs); dLLM caching, parallel decoding and serving; multimodal EPD and encoder disaggregation; omni any-to-any serving; DiT image and video serving; NVL72 video scaling.
- **Read only at abstract level:** L1108, L1109, L1110, L1114, L1115, L1116. Their hardware and limitations are not confirmed.
- **Not opened:** EPD-Serve (2601.11590), Latent Parallelism (2512.07350), StreamFusion (2601.20273), dKV-Cache, Nemotron 3.5 (2610.38095, seen only as a search snippet about Mamba page size), and the vLLM EPD tracker issue. They appear in search results only and are not in the ledger.
- **Venue caveats:** TetriServe's venue (ASPLOS '26 per a search snippet) did not appear on the page I opened, so it is recorded as arXiv. Marconi's MLSys 2025 venue was confirmed on its abs page.
- **Fetch failures:** none.
