# Frontier sweep A: spatial and temporal GPU sharing and multi-tenancy

Ledger rows: `frontier/A.tsv`, L1 to L26. All pages were opened on 2026-12-02. PDFs were read as extracted text.

## Scale audit table

| id | paper | eval hardware (GPUs x nodes) | largest model | workload realism | limitation / future-work quote (short) | scale-sensitive effect left untested |
|---|---|---|---|---|---|---|
| L1 | Orion (EuroSys '24) | 1 V100-16GB; 1 A100-40GB for the 5-client run | BERT / Transformer (no LLM) | Apollo trace + Poisson | "Orion operates on the level of a single GPU device." LLMs are named future work. | More than 5 tenants; LLM decode as the high-priority job; multi-GPU jobs where each GPU runs its own scheduler with no shared view. |
| L2 | REEF (OSDI '22) | 1 AMD MI50 (+1 V100 restricted) x 1 | DNN (11 models, no LLM) | Synthetic DISB (uniform / Poisson) | "An obvious limitation is the constraint that the execution time of best-effort kernels must be shorter than that of the padded real-time kernel" | Long LLM kernels; any multi-GPU setting. |
| L3 | Paella (SOSP '23) | 1 T4 x 1 | ONNX zoo models | Lognormal synthetic | "the interaction between GPU scheduling and dynamic repartitioning is a potentially fruitful direction for future work." | Software scheduler overhead as SM count and tenant count grow is argued, not measured. |
| L4 | TGS (NSDI '23) | 2 A100-40GB PCIe x 1 | GPT trained on 2 GPUs | Microsoft job trace (training) | "It is most suitable for sharing GPUs between single-GPU jobs" | Inference tenants with bursty arrivals (LithOS shows its rate control fails there). |
| L5 | MuxServe (ICML 2024) | 8 A100-80GB x 4 | LLaMA up to 65B class | Power-law + Poisson; rescaled ChatLMSYS for 16 LLMs on 32 GPUs | "the interference of colocation also brings some overhead, leading to a slightly lower SLO attainment" | More than 2 models per GPU (Aegaeon reports it never places more); interference is not modeled. |
| L6 | Aegaeon (SOSP '25) | 8 H800 x 2; prod 213 H20 | 72B (prod, TP=4) | Poisson in testbed; real traffic only in deployment | MuxServe "refuses to place more than two models on the same GPU" | Time sharing only, so two models never run on one GPU at the same moment. Advantage vanishes at 2s TTFT / 20ms TBT. |
| L7 | LithOS (SOSP '25) | 1 A100-40GB x 1 | Llama 3 8B | Poisson + Azure trace | "Experiments were conducted on a 1x A100 (SXM4)" | More than 3 tenants; multi-GPU / TP tenants; prediction accuracy under many co-runners. |
| L8 | Prism (OSDI '26) | 8 H100 x 4; prod 10K+ GPUs (kvcached) | 70B | Production traces (Hyperbolic, Novita, Arena), 58 models | "compute sharing is already well studied" | Compute and bandwidth contention among co-resident active models is scoped out, yet 23-50% of models are active at once. |
| L9 | Bullet (preprint 2025) | not extracted | not extracted | not extracted | GreenContext+MPS "memory overhead exceeds 700MB for only 4 static policies" | Partition-config overhead as tenants grow. |
| L10 | Nexus (preprint 2025) | 2 L20-48GB x 1 | Qwen2.5-14B | Datasets + Poisson | Same decode batch slows 36% as prefill KV length grows at a fixed SM split | Two co-runners only; bandwidth contention with more tenants. |
| L11 | MuxWise (preprint 2025/26) | 8 A100 / 8 H100 / 8 H200 x 1 | Llama-70B | Datasets | CUDA Graph + GreenContext "incurs a 6.2% overhead" (six configs) | Memory overhead as the number of partition configs grows with tenants. |
| L12 | DuetServe (PMLR v306) | 2 H100; one 8xH100 run | Qwen3-32B | Azure Code/Conv, Mooncake traces | "this experiment is confined to a single 8-GPU node" | Multi-node; communication modeling; PD ratio at cluster scale. |
| L13 | Harli (preprint 2025) | 1 Ada6000 or 1 A100 (+1 prefill GPU) | 8B | 1-hour real trace (19k requests) | linear regression on SM ratio "could be accurately predicted" | More than one co-runner; TP decode instances. |
| L14 | ConServe (preprint 2025) | 8 H100 x 1 | Llama-3.1 / Qwen-2.5 | Gamma synthetic + real workloads | DGX "eight NVIDIA H100 GPUs" | Cross-model co-location; multi-node. |
| L15 | BOER (SC, ACM) | 4 A100-80GB x 2 + simulator | CNNs only | Trace-driven simulator | interference models "become increasingly inaccurate as the number of colocated jobs grows" | Same claim for LLM prefill/decode tenants. |
| L16 | PairSight (preprint 2026) | 1 A100-40GB (8-GPU server) | Llama-3.2 | No arrivals (operator pairs) | 4.3% mean error vs 19.0% for an intensity rule | Composition beyond pairs. |
| L17 | Mosaic (preprint 2026) | 1 GPU each: H100, RTX, A100, V100 | Llama-3-8B, fixed batch | Fixed batch sizes | "takes as input two GPU kernels" | Three or more concurrent kernels; variable batch decode. |
| L18 | Parallax (TACO 2026) | 2 RTX A6000; A100; T4 | GPT-2 Large | Device service time only | 2T4I error "14.46%" vs max 7.46% elsewhere | Same curve for LLM decode with KV cache; more than 6 tasks. |
| L19 | JigSLO (preprint 2025/26) | 8 GPUs x 2 (H100 SXM profiling) | Llama-3.1-70B | Azure-Code lengths, Poisson arrivals | "Request arrivals follow a Poisson process with configurable rate." | Bandwidth-aware placement under bursty-group production arrivals. |
| L20 | Valve (preprint 2026) | prod 8,054 GPUs | LLM (prod) | Production | "32% of instances show only partial overlap" | Effect of per-rank skew on the online TP instance (it only gates offline jobs). |
| L21 | AdMix (ICPP-W '26) | 2 A100-80GB x 1 | Qwen-14B (TP=2) | Azure + BurstGPT | applies "the same scheduling decision uniformly across all GPUs" | Rank asymmetry at TP greater than 2. |
| L22 | DeltaServe (preprint 2026) | 1 RTX 5090; 4 A100-40GB x 1 | not extracted | Bursty traces | 4xA100 "datacenter setup" | Multi-node; many tenants. |
| L23 | LayerLoom (preprint 2026) | 1 RTX 4090 | Llama-3.1-8B | BurstGPT segments | "multi-GPU serving ... is also future work" | TP serving with co-located training. |
| L24 | MOLT (preprint 2026) | up to 4 H100 / 1 B200 | 70B | BurstGPT | memory reclamation safe "under ... tensor parallelism" | Compute/bandwidth skew across TP ranks (memory only). |
| L25 | SGLang PD-Multiplexing blog (2025) | 1 H200; 8 A100 | Llama3.1-70B | Real datasets | GreenContext "does not partition memory bandwidth" | Upstream integration; multi-tenant use. |
| L26 | GPU multitasking position (preprint 2025) | none | none | none | "memory bandwidth are difficult to isolate" | Position paper; no measurements. |

Pattern: every spatial-sharing paper that runs kernels from different tenants at the same time is evaluated on one GPU with 2 to 5 tenants (Orion, LithOS, Harli, PairSight, Mosaic, Nexus). Every pool-scale paper (MuxServe, Aegaeon, Prism) either keeps at most 2 models per GPU, time-shares, or leaves compute and bandwidth contention out of scope. JigSLO is the one pool-scale system that models bandwidth contention, and it uses Poisson arrivals.

## Seeds

### A1. Interference prediction error as the number of co-located LLM tenants grows

- **Source kind:** small-scale eval, plus a cited limitation (BOER L15).
- **Question:** Under SM partitioning (green contexts or MPS), how does the error of a step-time predictor for a decode or prefill tenant grow when 3, 4, 6 or 8 LLM tenants share one GPU, and does that error turn into SLO violations that a pairwise model would not foresee?
- **Why open and scale-sensitive:** The predictors are pairwise by construction. Mosaic "takes as input two GPU kernels" (L17). PairSight is HP/LP pairs (L16). Harli's predictor is a linear model with one co-runner (L13). Partitioning SMs does not partition bandwidth (L25, L10, L16), and decode is bandwidth-bound, so contention should grow with each added tenant. The only multi-tenant error curve I found is Parallax (L18): error stays at or below 7.46% up to 5 tasks and reaches 14.46% at 2T4I. It uses CNNs, BERT and GPT-2, with no KV cache. BOER (L15) states the trend for CNNs and avoids predictors altogether. Aegaeon shows that serving 7 models per GPU is commercially relevant (L6), so 4 to 8 tenants is a realistic target.
- **Follow-up searches run:**
  1. "interference prediction for more than two co-located LLM inference workloads on one GPU, prediction error vs number of tenants" (Exa)
  2. "multi-tenant GPU spatial sharing tensor parallel LLM interference straggler across ranks coordinated SM partitioning" (Exa, also returned Mosaic and BOER)
  3. "multi-LLM serving many models concurrently executing on one GPU spatial sharing compute interference production trace 2026" (Exa, returned JigSLO)
- **Later work found:** Parallax (L18) partly answers it for non-LLM models with MPS. JigSLO (L19) reports contended-latency MAPE of 11-15% for heterogeneous LLMs, but I could not confirm from its text how many interferers share one GPU. Mosaic (L17) and PairSight (L16) are 2026 and still pairwise. Not answered for LLM decode at 4 or more tenants.
- **Smallest hardware that keeps the effect:** one GPU with green contexts or MPS. An A100 or H100 runs 4 to 8 small models (1B to 8B). An L4 or RTX 4090 with 1B to 3B models likely shows the same bandwidth-sum effect. Exact numbers will differ.

### A2. Uncoordinated per-GPU sharing on tensor-parallel LLM instances

- **Source kind:** limitation plus untested assumption.
- **Question:** When best-effort work shares every rank of a TP=k LLM instance, each decode step waits for the slowest rank at the all-reduce. Does uncoordinated per-rank admission (Orion style) or a uniform decision (AdMix style) inflate step time by roughly the expected maximum of k per-rank slowdowns? Does the penalty grow from TP=2 to TP=8, and does coordinated cross-rank admission recover it?
- **Why open and scale-sensitive:** Orion runs "a separate instance of Orion ... per GPU device" (L1). TGS scopes out distributed jobs (L4). AdMix assumes symmetry and applies "the same scheduling decision uniformly across all GPUs", tested only at TP=2 (L21). LithOS, Harli, PairSight and Mosaic are single-GPU. LayerLoom names multi-GPU serving as future work (L23). DuetServe runs TP only within one 8-GPU node (L12). Valve shows cross-card misalignment is real in production ("32% of instances show only partial overlap") but uses it only to gate lockstep offline jobs, not to protect the online TP instance (L20). A max over k noisy slowdowns grows with k, so the penalty should grow with TP degree.
- **Follow-up searches run:**
  1. "multi-tenant GPU spatial sharing tensor parallel LLM interference straggler across ranks coordinated SM partitioning" (Exa)
  2. "harvesting idle GPU cycles from tensor-parallel LLM serving instance with best-effort co-located jobs across multiple GPUs, per-rank interference synchronization" (Exa)
- **Later work found:** AdMix (L21) assumes the problem away. Valve (L20) handles the offline side by admission. MOLT (L24) makes memory reclamation safe under TP but does not address compute or bandwidth skew. The IISWC 2026 compute-communication overlap paper (search hit, not opened, so not in the ledger) reports that overlap amplifies stragglers within one job. That is related but not multi-tenant. Not answered.
- **Smallest hardware that keeps the effect:** 2 GPUs with NVLink or PCIe at TP=2 shows whether the effect exists. 4 GPUs (TP=4) are needed to see the trend with k.

### A3. Compute and bandwidth contention in multi-LLM pools under real bursty-group arrivals

- **Source kind:** stated scope-out (Prism) plus synthetic-arrival eval (JigSLO).
- **Question:** Under production multi-model traces, where 23-50% of models are active at once and the active set changes 54-766 times per hour (L8), how much TPOT inflation comes from bandwidth contention among models that share a GPU? Does bandwidth-aware placement (JigSLO) still pay off when the active set churns faster than placement can react?
- **Why open and scale-sensitive:** Prism says "compute sharing is already well studied" and models memory capacity only (L8). JigSLO shows contention is large (median slowdown 1.57x, tail near 6x) but drives it with Poisson arrivals (L19). Aegaeon avoids running models at the same time by time-sharing (L6). MuxServe caps at about 2 models per GPU (L5, via L6). The effect depends on how many models are active together, which grows with pool size and model count. Synthetic Poisson arrivals cannot reproduce correlated bursts.
- **Follow-up searches run:**
  1. "multi-LLM serving many models concurrently executing on one GPU spatial sharing compute interference production trace 2026" (Exa)
  2. "interference prediction for more than two co-located LLM inference workloads on one GPU ..." (Exa; overlaps with A1)
- **Later work found:** JigSLO (L19) answers the bandwidth-aware placement part but not under bursty-group traces. Prism's trace analysis (L8) supplies the arrival pattern. Not answered jointly.
- **Smallest hardware that keeps the effect:** 1 to 2 GPUs running 4 to 8 small models, replaying a public multi-model trace. Prism lists Chatbot Arena traces. I did not verify that they are publicly downloadable.

### A4. Partition-configuration overhead as tenant count grows

- **Source kind:** limitation (small-scale eval).
- **Question:** Green-context and MPS systems pre-create partition layouts and capture CUDA graphs for each one. How do memory and switch overhead grow with the number of tenants and SM-split choices, and where does dynamic partitioning stop being worth it?
- **Evidence:** MuxWise reports a 6.2% memory overhead for six configurations (L11). Bullet cites more than 700MB for 4 policies (L9). Nexus pre-instantiates all layouts (L10). The SGLang integration is still a proof of concept (L25). Paella names dynamic repartitioning as future work (L3).
- **Follow-up:** not checked in depth. The brief asks for follow-up on the top three seeds only.
- **Smallest hardware:** one GPU.

## Coverage

- **Searched:** Exa searches for MuxServe, Prism, LithOS, Aegaeon, Orion, SM partitioning / green contexts 2025, LLM + training co-location, MIG/MPS characterization, plus the three follow-up searches per seed listed above. WebSearch for Paella and for SGLang/vLLM green-context issues.
- **Opened:** all 26 ledger sources. PDFs were downloaded and converted with pdftotext. Aegaeon, BOER, Parallax and AdMix were read through Exa fetch because ACM blocks direct fetch.
- **Could not open or not used:**
  - The direct ACM fetch for BOER returned 403. It was read through Exa fetch instead. Its year is not shown on that page, so the year cell is empty.
  - The Springer MPS/MIG evaluation (doi 10.1007/s11227-026-08312-z) redirected to a login, so it is not in the ledger.
  - The IISWC 2026 compute-communication overlap paper, MIGPerf, MIGER, KACE, CoLLM, LeMix, MACE, ElastiCo, Roomie and "ML Inference Scheduling with Predictable Latency" were seen only as search results, so they are not in the ledger.
  - The vLLM and SGLang GitHub issues and RFCs on green contexts were not found. One search returned only papers and the LMSYS blog (L25).
- **Gaps in my reads:**
  - Bullet's evaluation hardware was not extracted.
  - DeltaServe's limitations section was not found.
  - JigSLO's per-GPU interferer count was not confirmed.
  - MuxServe's venue cell relies on the PMLR v235 page. Its fetch was truncated before the proceedings line, which I saw in the search highlight for the same URL.
