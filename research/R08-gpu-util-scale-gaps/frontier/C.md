# Frontier sweep C: keeping one GPU busy (megakernels, compute-communication overlap, launch overhead)

Fetched 2026-12-02. Ledger rows L201 to L224 in `frontier/C.tsv`. L201 to L214 are the cluster papers; L215 to L224 are follow-up sources. Rows marked "abstract only" in the TSV were read at the abstract page, not the full text.

## Scale audit

| id | paper | eval hardware (GPUs x nodes) | largest model | workload realism | limitation / future-work quote (short) | scale-sensitive effect left untested |
|---|---|---|---|---|---|---|
| L201 | FLUX (2024) | 8 GPUs x 1 node for inference (A100 PCIe, A100 NVLink, H800); 128 GPUs for training | GPT-3 175B | synthetic shapes; prefill batch 8, seq 2048 | "Flux could perform worse than the non-overlapping baseline in a few extremely small m cases" | Inference overlap across nodes, where comm share is larger; decode at real batch mixes |
| L202 | Comet (2025) | 8 H800 x 1 (NVLink); 8 L20 x 1 (PCIe) | Mixtral 8x7B class | synthetic token distributions (8192 tokens) | adopted "in the production environment of clusters with ten-thousand-scale of GPUs" (no numbers) | Speedup vs EP degree and node count; never reported |
| L203 | TileLink (2025) | 8 H800 x 1; 8 H800 x 2 (DP between nodes) | 8 LLMs, batch 4 seq 8192 | synthetic shapes | "TileLink can be extended to support model-level parallelism (e.g., pipeline parallelism)... We leave this for future work." | TP or EP spanning nodes; more than 2 nodes |
| L204 | Triton-distributed (2025) | H800 8 to 64 GPUs (up to 8 nodes); MI308X x 8; L20 x 16 | kernel benchmarks | synthetic shapes | MoE+RS across nodes: "the scaling is not good." | End-to-end serving at multi-node; DeepEP still wins AllToAll at 128 GPUs |
| L205 | T3 (ASPLOS 2024) | simulated (extended Accel-Sim), TP 8 and 16 | ~500B (PaLM, MT-NLG) sublayers | simulated sublayers | "once the computation is completely overlapped, the remaining communication costs will be exposed" | Real hardware; inter-node links (only discussed, Sec 7.8) |
| L206 | MPK (2025, OSDI 26) | 1 GPU (A100, H100, B200); up to 8 H100 x 1 for TP | Qwen3-30B-A3B | offline batched, prompt 64, decode 1024, batch 1 to 16 | "The improvements are most significant for smaller models and newer GPU generations." | Batch above 16; online arrivals with mixed prefill; trend across TP degree; multi-node |
| L207 | Hazy "No Bubbles" (2025) | 1 H100 (also B200) | Llama-3.2-1B | batch 1, 32-token prompt, 128 output | "We think there's probably more to do on each of these, but that'll have to wait for a future update!" | Anything beyond batch 1 and a 1B model |
| L208 | Hazy TP Llama-70B megakernel (2025) | 8 H100 x 1 | Llama-70B | ShareGPT 65,536 prompts, offline throughput | global work queue hurts at small batch; "research code" | Multi-node; MoE; online latency |
| L209 | ParallelKittens (2025, MLSys 26) | 8 H100 x 1; 8 B200 x 1 | kernel benchmarks | synthetic shapes | "extending these abstractions to inter-node communication remains an important direction for future work." | Inter-node overlap; GPU counts other than 8 |
| L210 | TokenWeave (2025, MLSys 26) | 8 H100 x 1 (TP8, TP4) | Mixtral-8x22B, Qwen2.5-72B | fixed lengths plus ShareGPT | "the gains are lower than 8×H100, as the communication overhead itself is less with fewer GPUs" | Multi-node TP where comm share grows; decode-only batches (not overlapped) |
| L211 | TaxBreak (2026) | 1 H100; 1 H200 | Llama-3.2-3B, OLMoE-1B/7B | synthetic batch 1-16, seq 512-8192, eager | "Our future work will focus on more diverse AI workloads and platforms (NVIDIA GB200/GB300 and AMD MI300A/MI300X)." | Host-bound share with CUDA graphs on; faster GPUs; TP |
| L212 | Memory-Bound but Not Bandwidth-Limited (2026) | 1 GPU each: H100, A100, L40S, L4 | 7-8B | batch 1, ctx 2048-16384 | (abstract only) 44 cells "under a controlled bf16 SDPA setup" | Batch >1; Blackwell; TP |
| L213 | Drift / PD-Multiplexing (SOSP 2025) | 8 A100 x 1, TP8 | Llama-70B | production traces scaled down to one instance, plus Poisson synthetic | green context plus CUDA graph: "743MB of memory usage"; "this cannot be addressed on our side" | Other TP degrees; multi-node; interaction with TP comm kernels |
| L214 | Hybrid JIT-CUDA Graph (venue not seen) | 1 GPU | LLaMA-2 7B | batch 1, prompts 10-500 | "single-GPU, batch-size-one inference" | Any batch above 1 |

## Seeds

### C1. Megakernel benefit under online serving with variable batch and mixed prefill
- **Source kind:** small-scale eval (L206, L207, L215) plus limitation (L216).
- **Question:** For an LLM decode megakernel under continuous batching with real arrival traces, what fraction of decode steps fall in the batch range where the megakernel beats a CUDA-graph kernel chain, and how much of the offline speedup survives once prefill shares the GPU?
- **Why scale-sensitive:** Every LLM megakernel eval is offline or capped: MPK batch 1-16 offline, Hazy batch 1, Cohere "Maximum batch size is 8" and "No mixed prefill and decode", Event Tensor synthetic batch 1-128. Speedup shrinks with batch (Cohere: "As batch size grows, the fraction of pipeline bubbles to total time decreases"; Event Tensor converges to vLLM near batch 128 and TP4 is 0.99x-1.06x). Real traffic moves batch size step to step, so the served speedup depends on the batch-size distribution of the trace, which no paper measures. Cohere's end-to-end gain (1.25x-1.41x) is already below its decode-only gain.
- **Searches run:** "megakernel online serving continuous batching variable batch size LLM inference 2026"; "persistent megakernel speedup vs batch size large models crossover evaluation arxiv"; "vLLM megakernel MPK integration issue OR RFC".
- **Later work found:** Event Tensor (L215) gives the offline batch curve. Cohere (L216) runs a megakernel under continuous batching but only to batch 8, decode only. Nemotron regime-aware megakernels (L218) already switch per pass between megakernel and fused chain using offline crossover points, for an ASR model, with 23% gain at 128 concurrent requests. No vLLM or SGLang RFC for MPK found. **Partly answered.** The per-step switching mechanism exists (L218, ASR); the LLM-decode version under a real trace with mixed prefill is open, but it is a narrow, engineering-heavy gap.
- **Smallest hardware:** one GPU with a fast-launch regime (H100 or A100). An L4 may hide the effect (L212 shows CUDA graphs give 1.03x on L4).

### C2. Where launch overhead still matters: GPU generation x batch x dense vs MoE
- **Source kind:** small-scale eval (L211, L212, L214) plus future work (L211).
- **Question:** With CUDA graphs on, how large is the remaining launch and bubble share of step time across GPU generations, batch sizes and dense vs MoE models, and does it predict where megakernels pay?
- **Why scale-sensitive:** MPK says gains are largest "for smaller models and newer GPU generations"; L212 finds CUDA graphs give 1.26x on H100 but 1.03x on L4 at batch 1; TaxBreak finds MoE decode stays host-bound at batch 16 but measures eager mode only. Each study fixes one axis.
- **Searches run:** "CUDA graphs kernel launch overhead LLM inference characterization arxiv 2025"; "CUDA graph speedup across GPU generations launch-bound decode host overhead Blackwell vs older GPUs study"; "vLLM CUDA graph decode speedup host overhead issue small model fast GPU CPU bound".
- **Later work found:** No study crosses all three axes. Event Tensor (L215) and Cohere (L216) show megakernels help MoE decode most at small batch, which partly answers the MoE half. This seed is a characterization, weak on its own as a thesis mechanism.
- **Smallest hardware:** single GPUs of two generations (for example Colab L4 or T4 and A100). Fits the stated compute.

### C3. Compute-communication overlap for inference when TP or EP spans nodes
- **Source kind:** future work (L209), small-scale eval (L201, L202, L203, L210, L220), limitation (L205 Sec 7.8).
- **Question:** Does fine-grained overlap (FLUX, TokenWeave, ParallelKittens style) still pay for dense TP decode when the TP group crosses nodes, where comm can exceed compute and T3 notes the "remaining communication costs will be exposed"?
- **Why scale-sensitive:** Overlap gain grows with comm share (TokenWeave: lower at TP4 "as the communication overhead itself is less") but is capped by compute available to hide behind. Across nodes, comm share rises and the cap binds. Inference overlap papers stop at one 8-GPU node; TileLink's 2-node run keeps TP inside a node.
- **Searches run:** "multi-node tensor parallel inference compute-communication overlap InfiniBand evaluation 2026 arxiv"; "inter-node expert parallel MoE compute communication overlap kernel evaluation multiple nodes 2025 2026".
- **Later work found:** Perseus (L219) measures MoE megakernels across up to 8 nodes and finds up to 10x regression from proxy RDMA serialization, then fixes it. NVRAR (L221) attacks multi-node TP decode by making the all-reduce faster (1.72x end-to-end, Llama 3.1 405B), not by overlap. Triton-distributed (L204) reports poor MoE+RS scaling across nodes. **MoE part answered (L219); dense TP part partly answered (L221).** The remaining gap, overlap plus a fast all-reduce for cross-node dense TP decode, is real but small.
- **Smallest hardware:** 2 nodes with InfiniBand, at least 2 GPUs each. Compute blocker: unavailable per constraints.

### C4. Green-context SM partitions competing with TP communication kernels
- **Source kind:** limitation (L213, L223) plus small-scale eval (L213 TP8 only).
- **Question:** When a TP group runs green-context PD multiplexing (Drift, SGLang PD-Mux) and its all-reduce also needs SMs and memory bandwidth (TokenWeave uses 2-8 SMs; GC-MoE reserves 20 of 148 SMs), how much of the predicted latency goes wrong, and does the error grow with TP degree?
- **Why scale-sensitive:** LMSYS states green contexts do "not partition memory bandwidth, making contention difficult to model", and Drift reports up to 17% slowdown with predictors trained on solo runs. Both evaluate one TP degree per setup. All-reduce volume and SM demand change with TP degree, so a predictor trained at TP8 may not hold at TP2 or TP4 or across nodes.
- **Searches run:** "green contexts SM partitioning LLM inference prefill decode arxiv 2025"; "green contexts SM partition interference NCCL communication kernels tensor parallel serving SGLang vLLM issue".
- **Later work found:** GC-MoE (L224) already uses green contexts to split EP dispatch from GEMM on one node. Nexus (L222) does PD SM partitioning without stating TP. No source studies PD partitions and comm partitions together. **Open**, though a thesis would need to show the error is large.
- **Smallest hardware:** 2 GPUs with NVLink (for real all-reduce); the bandwidth-contention half can start on one GPU with green contexts.

## Coverage
- **Searched:** MPK, Hazy megakernel posts, ParallelKittens, FLUX, Comet, TileLink, Triton-distributed, T3, Concerto, TokenWeave, CUDA graph and launch-overhead characterization, green-context PD multiplexing, plus the follow-up queries listed per seed.
- **Replacements:** Concerto was not opened. The search found only a personal publication page and the CoCoNeT arXiv entry (2105.05720, which is a different 2021 paper). Replaced by TokenWeave (L210). NanoFlow skipped per brief. FA3/4, FlexAttention, FlashInfer and POD-Attention not redone.
- **Partial reads:** full text read for L201-L206, L209, L210, L211, L213; T3 Sec 7.8 and conclusion read. Abstract or summary only for L212, L217-L222, L224. Event Tensor (L215) evaluation pages read from the PDF. L214 read from the PDF first two pages; its venue and year are not printed on those pages, so the ledger records year n/a and venue unknown.
- **Fetch failures:** none outright. Two PDFs (L214, L215) did not parse through the web fetch and were read from the saved PDF instead. Comet's abstract page lists no venue, so MLSys 2025 is not recorded.
