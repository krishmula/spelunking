# Sweep L: edge, on-device, offloading, non-NVIDIA hardware

Ledger: `frontier/L.tsv`, ids L1201 to L1227 (27 rows). All fetched 2026-12-02.

## Scale audit table

| id | paper | eval hardware (GPUs x nodes) | largest model | workload realism | limitation / future-work quote | scale-sensitive effect left untested |
|---|---|---|---|---|---|---|
| L1201 | PowerInfer (SOSP 2024) | 1 RTX 4090 or 1 2080Ti + Intel CPU, 1 node | OPT-175B INT4 | real prompt sets (Chatbot Arena, Alpaca), batch 1 | "The effectiveness of PowerInfer is directly correlated with the model's activation sparsity." | Union of active neurons grows with batch size; hot/cold split should erode past small batches. Only tested to batch 32. |
| L1202 | PowerInfer-2 | 1 phone (Snapdragon 8 Gen 3 / 8+ Gen 1) | TurboSparse-Mixtral-47B | real task prompts, batch 1-4 | "primarily due to the additional I/O overhead from flash storage access" | Flash I/O per token at batch >4; contention with other apps. |
| L1203 | LLM in a flash | 1 M1 Max, 1 M2 Ultra, 1 RTX 4090 | Persimmon 8B | single sequence | "Currently, our study is limited to single-batch inference." | Multi-batch flash loading (stated future work); memory budget fixed at half the model. |
| L1204 | Fiddler | 1 Quadro RTX 6000 or 1 RTX 6000 Ada + Xeon | Mixtral-8x7B fp16 | ShareGPT, single request (beam 4-16) | "we assume they fit in the GPU memory in this paper." | CPU expert compute under batched decode; multi-GPU. |
| L1205 | llm.npu (ASPLOS '25) | 2 Qualcomm phones | Mistral-7B | mobile-size prompts, batch unstated | "does not consider resource detection and contention in the current implementation." | NPU contention; GPU-NPU coordination (future work). |
| L1206 | MoE-Lightning | 1-4 T4/L4, 1 node | DBRX 132B | MTBench replicated, HELM; offline batch | "HRM presented in this work is limited to hardware within a single node" | Multi-node, disk tier, TPUs (future work). |
| L1207 | KTransformers (SOSP '25) | 1 A100-40GB or 1 RTX 4080 + 2x Xeon 8452Y, PCIe 4.0, 1 node | DeepSeek-V3 671B | Wikitext prompts, batch 1 only | "All experiments use a batch size of 1, representing the most typical local deployment scenario." | Expert Deferral gain and accuracy cost under concurrency; coherent CPU-GPU hosts. |
| L1208 | AMD MI325X benchmark | 8 MI325X x 1 node | Kimi-K2 class (~1T) | fixed deterministic prompt, synthetic load | "All experiments were conducted on a single 8-GPU MI325X node." | Multi-node, EP/PP, disaggregation; prompt may hit prefix cache. |
| L1209 | Apple runtimes comparison | 1 M2 Ultra 192GB | Qwen-2.5 family | prompts to 100k tokens | "Experiments were conducted on a Mac Studio equipped with an M2 Ultra processor and 192 GB of unified memory." | Other chips, concurrency. |
| L1210 | Apple quantization profiling | M2 Ultra, M2 Max, M4 Pro vs RTX A6000 | Llama 405B | single request | "We focus exclusively on commodity GPUs serving personal use workstations" | Batched decode on unified memory. |
| L1211 | MLX-native serving | 1 M4 Max 128GB | 30B-A3B MoE | unstated provenance, up to 16 concurrent | "Our framework currently supports only Apple Silicon" | Multi-Mac (future work); where step time goes as concurrency rises. |
| L1212 | Optimizations on Apple silicon | 4 Macs + matched RTX 4090 | not in abstract | single-request decode | "all evaluated speculative decoding methods reduce throughput on Apple" | Whether verdicts flip at batch >1. |
| L1213 | NEO | 1 A10G / 1 T4, 2xH100 (8xH100 box available) | Llama-3.1-70B | real + synthetic traces | "We leave as future work integrating Neo into vLLM to measure our 4-GPU and 8-GPU performance gains." | CPU bandwidth per GPU at TP 4/8 (HGX has 4 NUMA nodes); coherent Grace hosts. |
| L1214 | NeuronMM (Trainium) | 1 NeuronCore of trn1.2xlarge | Qwen3-4B | batch 1, 1024/1024 | NKI parallelism "is not fully supported in NKI yet" | Batch >1, multi-core and multi-chip. |
| L1215 | Gemma 4 31B on TPU | TPU v6e-8 vs 2xH100 | Gemma 4 31B | QPS 1-64, 30 prompts per run | "the GPU baseline configurations were selected based on cost equivalence" | Statistical power; larger slices, multi-host. |
| L1216 | HeteroInfer (SOSP '25) | Snapdragon 8 Gen 3 and 8 Elite phones | Llama-8B | batch 1 | "We use batch size of 1 across all experiments, as concurrent requests are not yet common" | Concurrency; unified GPU-NPU scheduling (future work). |
| L1217 | NPUs not always faster | 1 Snapdragon 8 Gen 3 phone, llama.cpp | Qwen3-8B / Llama-3.1-8B Q4_0 | benchmark prompts | "CPUs outperform NPUs in the compute-intensive Prefill stage (up to 1.6x)" | Generality beyond one backend. |
| L1218 | FlexGen | 1 T4 + 208GB DRAM + NVMe | OPT-175B | synthetic padded prompts | "Some architecture (e.g. unified memory) could be more friendly to our method." | Unified or coherent memory platforms. |
| L1219 | ActiveFlow | 3 phones, CPU only | 56B (Mixtral) Q4_0 | batch unstated | "on Device 1, when using 60% of the memory cost, our performance dropped by 54%" | Batching not discussed. |
| L1220 | SSD offload energy (modeled) | modeled DGX H100 | DeepSeek-R1 | uniform synthetic routing | "the amplified energy for accessing weights on the SSD remains the dominant factor at large batch sizes (1024)." | Real routing skew; measured edge regime. |
| L1221 | DirectKV (OSDI '26) | 1 GH200 vs 1 H100 PCIe | OPT-30B | ShareGPT/Alpaca, Poisson arrivals | "Its main limitations are contextparallel scale-out and host-memory pressure" | GB200, TP across GPUs sharing one Grace. |

Follow-up sources (no scale audit row; used in seeds): L1222 SGLang+KTransformers blog, L1223 Adaptive Expert Assignment, L1224 Cloud-grade SLOs for local MoE, L1225 vLLM RFC #33869, L1226 vllm-metal blog, L1227 speculative decoding on consumer hardware.

Pattern across the area: 16 of 21 primary papers evaluate one device at a time, and almost every edge and offload paper runs at batch 1. Most mechanisms exploit sparsity at batch 1 (active neurons, active experts, small working set), and that sparsity shrinks as batch size grows. So batch size, not GPU count, is the untested axis in this area.

## Seeds

### L1. Hybrid CPU-GPU MoE decode under concurrency (small-scale eval)

- **Source:** KTransformers [L1207] and Fiddler [L1204] evaluate at batch 1 on one GPU over PCIe.
- **Question:** As batch size rises from 1 to 8-64, the union of activated experts grows. When does Expert Deferral's CPU-GPU overlap stop paying? Does its accuracy cost (under 0.5% at batch 1) stay the same when deferred experts are shared across requests? Does the crossover shift on Grace hosts (GH200/GB200), where CPU memory is reachable over NVLink-C2C instead of PCIe?
- **Why scale-sensitive:** KTransformers itself says MoE fits "Local deployments with low concurrency". CPU AMX compute becomes the limit as tokens per expert grow. Coherent hosts change both the transfer cost and the CPU's role.
- **Follow-up searches:** "KTransformers SOSP 2025 paper CPU GPU hybrid MoE inference arxiv"; "vLLM CPU MoE expert offload hybrid inference RFC github issue 2025".
- **Later work found:** SGLang integration shows the multi-GPU gain appears only at 8-way concurrency and credits placing more experts on GPU [L1222]. One paper adds concurrency with PD disaggregation on 2x RTX 5090 [L1224]. One reports gains "across the evaluated batch sizes" [L1223]. The vLLM RFC for CPU expert compute was closed as not planned [L1225].
- **Status:** Partly answered for consumer GPUs. Still open: Expert Deferral under batched decode, and any Grace-hosted measurement.
- **Smallest hardware:** one GPU plus a dual-socket AMX Xeon (as in the paper). The coherent variant needs one GH200.

### L2. CPU attention offload vs zero-copy KV on coherent hosts, at TP 4-8 (future work)

- **Source:** NEO future work [L1213]: "integrating Neo into vLLM to measure our 4-GPU and 8-GPU performance gains". DirectKV limitations [L1221]: context-parallel scale-out. FlexGen [L1218] says unified memory "could be more friendly".
- **Question:** On GH200/GB200, which is better: computing decode attention on the CPU (NEO), or having the GPU read KV from Grace memory (DirectKV)? How does the answer change when 2 to 4 GPUs share one CPU's memory bandwidth (GB200 is 2 GPUs per Grace; an HGX box has 4 NUMA nodes for 8 GPUs)?
- **Why scale-sensitive:** Both gains depend on CPU memory bandwidth per GPU, and that bandwidth splits as GPUs per host rises. NEO notes cloud CPU bandwidth "is still expensive". DirectKV measured one GH200 only.
- **Follow-up searches:** "Grace Hopper GH200 NVLink-C2C CPU attention KV cache offload LLM inference paper"; the GPU-side and CPU-side attention comparison found no paper.
- **Later work found:** DirectKV [L1221] answers the single-GH200, GPU-side half. Search results also listed SuperInfer (arXiv 2601.20309) and DAK (arXiv 2604.26074); not opened, so not in the ledger.
- **Status:** Open for the comparison and for multi-GPU per host.
- **Smallest hardware:** one GH200 for the mechanism. The bandwidth-sharing effect needs a GB200 tray or a 4-8 GPU HGX.

### L3. Do server-GPU decode techniques regain their benefit on unified memory once batch size exceeds 1? (limitation and small-scale eval)

- **Source:** On Apple silicon, the optimization-portability study [L1212] finds that all speculative decoding methods lose throughput at batch 1. The other Apple and mobile papers [L1209, L1210, L1216] are also batch 1. Speculative decoding wins only when verification is truly batch-parallel [L1227].
- **Question:** On one Mac running a continuous-batching server (vllm-metal [L1226], or the MLX server in [L1211]), how does the step budget (weights matmul, attention, small kernels, idle) shift from batch 1 to batch 16? At which batch size do speculative decoding or MTP, chunked prefill, and KV pruning switch from losing to winning, or the reverse?
- **Why open:** The negative verdicts come from batch 1, where weights matmul dominates and Metal runs verification serially. vllm-metal's batched MTP already behaves differently by concurrency: +20% tok/s at concurrency 1, but only +9% at 16 with TTFT up 20%. No source gives a step budget across batch sizes on unified memory.
- **Follow-up searches:** "vllm-metal Apple silicon plugin continuous batching paged attention MLX"; "speculative decoding Apple silicon MLX unified memory slowdown batch size study arxiv 2026".
- **Later work found:** [L1226] (concurrency numbers, no breakdown), [L1211] (scaling only), [L1227] (batch is the K drafts only).
- **Status:** Not answered.
- **Smallest hardware:** one M-series Mac. This preserves the phenomenon fully and matches the existing Qwen3-4B setup.

### L4. Activation-sparsity flash offload at batch >1 (limitation)

- **Source:** LLM in a flash [L1203]: "limited to single-batch inference", with multi-batch as future work. ActiveFlow [L1219] and PowerInfer-2 [L1202] are batch 1-4.
- **Question:** On real flash (Mac SSD, phone UFS), at what batch size does the union of active neurons make flash offload slower than a smaller dense model held in DRAM?
- **Why scale-sensitive:** The modeled MoE analogue saturates at batch 16-64 [L1220], but routing there was uniform and synthetic, and nothing was measured.
- **Follow-up searches:** "flash SSD weight offloading LLM inference batched multi-request activation sparsity union arxiv 2025" (one search). Not a top-3 seed.
- **Status:** Open as far as searched.
- **Smallest hardware:** one Mac.

### L5. ROCm MLA serving path (small-scale eval, weak)

- **Source:** The MI325X study [L1208] reports that MLA needs block size 1 and cannot use KV offload on ROCm. Evaluation is one node, TP only, with a fixed prompt.
- **Status:** No follow-up searches run. Likely an engineering gap rather than a research question. Needs MI300-class hardware.

## Coverage

- **Searched:** KTransformers; Apple silicon MLX inference; AMD MI300X serving; TPU serving; Trainium inference; mobile NPU heterogeneous inference; vLLM CPU MoE offload RFCs; GH200 KV offload; vllm-metal; speculative decoding on Apple silicon; batched flash offload.
- **Opened as PDFs via local text extraction:** KTransformers SOSP PDF and DirectKV OSDI PDF. WebFetch could not parse either, so I ran pdftotext on the saved bytes.
- **Could not open:** arxiv.org/html/2610.31479 returned 404, so L1212 is from the abs page only. L1209, L1223 and L1224 are from abstracts only.
- **Gaps:**
  - CPU-only serving (Intel/ARM server CPUs) has no row.
  - TPU and Trainium evidence is thin (L1214, L1215). No vendor-independent MI300/MI355 vs H100/B200 paper turned up; the hits were vendor blogs and SemiAnalysis, not opened.
  - SuperInfer, DAK and "VLM in a flash" appeared in search results only and are not in the ledger.
- **Quote caveat:** Quotes come through WebFetch's extraction, which was asked to give exact text. For PowerInfer the page had no limitations section, so its quote comes from the discussion text.
