### Tools available

- `read_file` (read-only local inspection)
- `search_web` (web search)
- `run_command` (read-only HTTP fetch via Python `urllib` / `curl` to verify live pages; no files written, no experiments run)
- Other declared tools (`write_file`, `edit_file`, subagent/workflow/T3 tools) unused per read-only and no-subagent rules.

Fetch note: fetching `https://nsg.ee.ethz.ch/assets/pub/abm.pdf` returned HTML instead of a PDF, so ABM is not cited as a verified source.

---

### C1: Do larger safe chunks exist beyond a slower one?

**Shortest rejection:**
Any chunk size `c1 < c2` with `T(c1) >= T(c2)` is strictly dominated, so taking the suffix-minimum Pareto frontier reduces any disconnected safe set to a strictly monotone table in three lines without changing binary search. Moreover, non-monotone GEMM cliffs are a kernel-dispatch bug already eliminated by work-centric decompositions like Stream-K, leaving no publishable systems contribution beyond a narrow measurement note.

**Attacks:**
1. **Novelty: Narrows.** [L6] (SLOWeave) and [L7] (VelServe) already do online deadline-aware chunking; the only delta is replacing SLOWeave's prefix-max monotonicity projection with suffix-min dominance pruning.
2. **Adjacent work: Kills.** Stream-K (new source 1) eliminates GEMM wave-quantization cliffs at the kernel layer across 32,824 geometries, and bucket tuning [L58] already handles discrete graph shapes; fixing a scheduler around a broken dispatch rule is a workaround, not research.
3. **Combination: Kills.** Disconnected safe sets arise only from pairing a buggy non-monotone kernel heuristic [L50] with a prefix-max table [L6]; no new systems constraint emerges because dominance filtering collapses the set back to a monotone list.
4. **Simplicity: Kills.** Sorting aligned chunk sizes by measured tail step time and keeping only non-dominated points (as Pass 1 noted) achieves exact lookup for a fixed state with the same profiling budget and zero new mechanism.
5. **Scale: Open.** Multi-request batching and long-context attention amortize or shift GEMM tile cliffs; needs multi-batch GPU traces to test whether any non-monotonicity survives realistic batch sizes.
6. **Oracle: Open.** No upper-bound replay exists showing how often a real serving trace lands inside a non-monotone trough and recovers >=5% goodput; must run exact-lookup replay on [L6] before building anything.
7. **Correctness: Open.** [L55] shows padded/batched Metal attention diverges numerically from single-sequence execution on M5; chunk-size jumps require sequence-level equivalence checks.
8. **Feasibility: Open.** Local M5 screening is feasible, but fused mixed prefill-decode on CUDA requires unconfirmed GPU access.
9. **Relevance: Open.** The motivating reversal [L50] is a single historical MLX split-K threshold bug now superseded by a new split path [L52]; no production CUDA serving trace demonstrates persistent full-step reversals.
10. **Scoop risk: Open.** Active kernel work in MLX [L51][L52][L57] and CUDA libraries can erase any measured reversal before publication.

**What would reverse the decision:**
A reproducible CUDA serving trace (vLLM or SGLang with current cuBLAS/CUTLASS and tuned CUDA graph buckets) showing a persistent full-step tail-latency reversal that survives kernel/bucket tuning AND yields >=5% goodput over suffix-min Pareto lookup on a fixed profiling budget, plus a general analytical model predicting when reversals occur across hardware.

**Compute:**
- **Resource readiness:** Local screening runnable now; decisive CUDA validation blocked on compute.
- **Blocker:** Local Apple M5 (16 GiB unified memory) cannot validate fused CUDA prefill-decode kernels or cuBLAS/CUTLASS dispatch behavior.
- **Local screening:** Exhaustive chunk-size tail profiling on MLX (`mlx-lm`) to test whether full-step reversals still exist after [L52].
- **Ideal compute configuration:** 1x NVIDIA H100 80 GB SXM or B200 node (single GPU sufficient for single-instance chunked prefill; 1x host with >=128 GB RAM).
- **Lower-resource configuration:** 1x consumer or cloud NVIDIA GPU (e.g., A10G 24 GB or L40S 48 GB) running a 7B-8B model; preserves CUDA kernel dispatch and graph bucketing, but cannot establish Hopper/Blackwell Tensor Core wave behavior.
- **Estimated resources:** ~5-15 GPU-hours for exhaustive shape profiling and replay sweeps (rough estimate, assumes 1-2 models and 3 workload traces; uncertain until state-space dimensionality is bounded).
- **Access path:** Uncertain; requires obtaining single-GPU cloud or lab CUDA access without incurring unauthorized spend.

**Queries:**
- `"non-monotonic" OR "non-monotone" "chunked prefill" OR "chunk size" latency LLM serving`
- `"wave quantization" OR "tile quantization" "chunked prefill" OR "batch size" LLM inference latency cliff`
- `"Stream-K" "wave quantization" GPU GEMM paper arxiv OR ASPLOS`
- `"Pareto" OR "non-monotonic" "batch size" OR "chunk size" GPU autotuning OR kernel selection latency arxiv`
- `site:github.com/vllm-project/vllm OR site:github.com/sgl-project/sglang "chunked prefill" "chunk size" latency spike OR cliff OR padding`

---

### C2: Can a healthy receiver hold back other receivers?

**Shortest rejection:**
Production disaggregated systems already avoid source-HBM pinning via cluster-wide CPU/DRAM KV pools with prediction-based early rejection (Mooncake) or router-level permits and deferred allocation ([L47], SGLang), while per-destination shared-buffer isolation is classic networking buffer management (Dynamic Thresholds / credit flow control). Without healthy-traffic evidence that source HBM pinning (rather than wedged-connection bugs like [L41]) causes >=5% goodput loss after per-peer byte caps, this is an unmotivated mechanism.

**Attacks:**
1. **Novelty: Narrows.** Mooncake (new source 2) decouples KV residency into a cluster-wide DRAM/SSD pool and uses prediction-based early rejection under overload, and [L47] already bounds prefill permits; C2 narrows strictly to direct HBM-to-HBM pull leases [L37][L46] without an intermediate host-DRAM pool.
2. **Adjacent work: Narrows.** Shared-memory switch buffer hogging by a slow receiver is solved by Dynamic Thresholds and credit-based flow control [L602][L614]; porting per-destination byte quotas to prefill KV blocks is engineering unless variable KV lifetimes create a new control failure. (Fetch of ABM PDF failed, leaving SIGCOMM-era active buffer management comparisons Open.)
3. **Combination: Open.** Combining variable prompt sizes with NIXL leases [L37] only creates a new constraint if router-side permit counts [L47] and decode load metrics fail to bound pinned source bytes; unproven.
4. **Simplicity: Open.** Static per-peer byte watermarks, per-peer permit caps [L47], push-based transfer, or spilling leased blocks to host DRAM (as in Mooncake) are simpler baselines that may capture almost all of the gain.
5. **Scale: Open.** With multiple prefill/decode replicas, network-aware routing [L804], and elastic phase pools [L806][L811], transient skew on one decode peer can be routed around, potentially shrinking the effect below 5%.
6. **Oracle: Open.** No replay exists measuring how often exclusive pins for a healthy slow receiver actually block eligible work for a free receiver; must measure capacity-relaxed oracle first.
7. **Correctness: Survives.** Admission control over leased source bytes does not alter block reuse safety or lease expiry semantics [L37][L39].
8. **Feasibility: Open.** Local Apple M5 cannot run multi-node RDMA/NIXL transfers; requires multi-GPU or multi-node testbed plus event traces.
9. **Relevance: Open.** [L41] is a wedged-connection failure, not healthy queue skew; no production trace shows healthy-receiver lease pinning exhausting prefill HBM in a properly configured disaggregated cluster.
10. **Scoop risk: Open.** Active upstream work in vLLM NIXL (`NixlPushConnector`, lease renewal [L46]), `vllm-project/router` [L47][L48], and SGLang PD disaggregation [L247] is actively adding transfer-path backpressure and host staging.

**What would reverse the decision:**
A production or realistic multi-turn trace replay on a live NIXL disaggregated cluster showing that under healthy decode skew (zero wedged connections), source-HBM lease pinning blocks free-receiver prefills enough for a byte-pinning estimator to beat tuned per-peer byte caps, host-DRAM spill, and [L806]-style adaptive routing by >=5% goodput.

**Compute:**
- **Resource readiness:** Blocked on compute and traces (log-based replay runnable locally only after obtaining event logs from a real disaggregated cluster).
- **Blocker:** Local Apple M5 (16 GiB unified memory) lacks multi-GPU HBM and RDMA/NVLink hardware required for NIXL transfers and real P/D queue coupling.
- **Local screening:** Event-log replay of pin-overlap and capacity-relaxed oracle once traces are collected; cannot validate transfer timing or real NIXL lease dynamics.
- **Ideal compute configuration:** >=2 nodes (e.g., 1-2 P nodes + 2-4 D nodes, 4-8x H100/H200 80-141 GB GPUs per node) connected via InfiniBand/RoCE RDMA (>=200-400 Gbps) so two decode destinations progress independently over real fabrics.
- **Lower-resource configuration:** Single multi-GPU node (4x A100/H100 80 GB over NVLink/PCIe) running 1 P instance and 2 D instances with NIXL; preserves HBM lease pinning and multi-receiver skew, but cannot establish RDMA/ToR network congestion interaction.
- **Estimated resources:** ~20-60 GPU-hours for baseline sweeps (permits, byte watermarks, host spill) and skew traces on a 4-GPU node; 2-4x higher for multi-node RDMA validation (rough estimate, high uncertainty on trace-collection effort).
- **Access path:** Uncertain; needs access to a multi-GPU CUDA node (minimum) or RDMA cluster (ideal) without incurring unauthorized spend.

**Queries:**
- `"head-of-line blocking" disaggregated prefill decode "KV cache" transfer slow receiver OR pinning`
- `"vllm" NIXL prefill "KV cache" backpressure OR "slow decode" OR "per-peer" OR "quota" issue OR PR`
- `"SGLang" "PD disaggregation" OR "disaggregated" prefill buffer full OR backpressure OR slow decode issue OR RFC`
- `"Dynamic Thresholds" "shared memory" switch buffer "Choudhury" OR "Active Buffer Management" SIGCOMM slow receiver blocking`
- `"ABM: Active Buffer Management in Datacenters" SIGCOMM 2022 pdf OR arxiv OR acm`
- `site:github.com/vllm-project/vllm "nixl" "backpressure" OR "quota" OR "slow" OR "lease" OR "NixlPushConnector"`
- `site:github.com/sgl-project/sglang "disaggregation" "backpressure" OR "prefill" "buffer" OR "decode_allocation_policy"`
- `"Mooncake" "Kimi" "disaggregated" "KV cache" FAST 2025 arxiv backpressure OR overload`
- `"disaggregated" LLM serving "KV cache" transfer "backpressure" OR "credit" OR "quota" workload trace 2025 OR 2026 arxiv`

---

### C3: Can faster experts make another rank wait longer?

**Shortest rejection:**
Alcor [L31] already uses a shared-memory asynchronous handoff that preserves a single replayable GPU execution graph, and production EP MoE engines (DeepEP, new source 3) capture dispatch and combine in CUDA Graphs, removing per-layer host kernel launch from the decode critical path. Even if residual host contention existed, pinning the single GPU-submission thread to a dedicated physical core or higher OS priority (standard `taskset`/NUMA binding, [L603][L606]) is a trivial system configuration, not a research problem.

**Attacks:**
1. **Novelty: Narrows.** [L31] (Alcor) already preserves a single replayable GPU graph via shared-memory async handoff, and [L32] (Apto) adapts to competing CPU load; C3 only applies if launch stalls persist despite graph replay and adaptive CPU offloading.
2. **Adjacent work: Kills.** DeepEP (new source 3) eliminates per-layer host launch overhead via GPU-driven EP kernels and CUDA Graph capture, while OS core isolation and priority scheduling ([L603][L604][L606], vLLM NUMA/CPU pinning) already isolate latency-critical submission threads from batch CPU workers.
3. **Combination: Open.** Combining CPU expert offload [L31] with distributed EP barriers could shift the straggler rank only if CPU execution starves GPU launch despite core pinning and graph replay; unproven.
4. **Simplicity: Kills.** Pinning the single GPU launch/collective control thread to 1 dedicated physical core (with `SCHED_FIFO` or isolated cpuset) out of a 64-128 core GPU server costs <2% CPU capacity and removes launch-thread starvation directly.
5. **Scale: Open.** Multi-node 32-GPU EP barriers amplify any single-rank straggler, whereas 2-rank local tests understate barrier sensitivity; conversely, dedicated inference hosts with abundant cores reduce CPU contention.
6. **Oracle: Open.** No measurement shows how much decode step time is lost specifically to CPU-expert-induced launch delay (rather than CPU expert execution time itself) once physical cores are pinned.
7. **Correctness: Open.** Dynamically toggling CPU assistance per rank mid-step must preserve exactly-once expert routing and deterministic reduction across ranks [L407].
8. **Feasibility: Open.** Local Apple M5 cannot run multi-rank distributed EP or reproduce discrete host-to-GPU CUDA launch contention; also lacks an auditable public implementation of Alcor [L31].
9. **Relevance: Narrows.** [L30] measures unpinned CPU starvation in general serving, not graphed EP MoE decode; with CUDA Graph replay in [L31] and DeepEP (new source 3), host launch is one call per decode step, making launch-slack prediction irrelevant on modern stacks.
10. **Scoop risk: Open.** Rapid convergence of GPU-resident MoE megakernels [L110][L112], DeepEP v2.6 (new source 3), and CPU-free serving [L24] further shrinks host launch participation.

**What would reverse the decision:**
An end-to-end measurement on a multi-GPU EP MoE server with CUDA Graphs enabled AND physical-core/NUMA isolation for the GPU launch thread, demonstrating that CPU-assisted hot-expert execution still induces >=5% compliant-completion loss via cross-rank launch stalls (e.g., via LLC/memory-bus/PCIe contention that core pinning cannot isolate) and that launch-slack gating beats static isolation and [L407] EPLB.

**Compute:**
- **Resource readiness:** Blocked on compute and missing codebase (no public auditable Alcor [L31] artifact confirmed).
- **Blocker:** Local Apple M5 (16 GiB unified memory) is single-device unified memory and cannot run distributed multi-GPU EP collectives or discrete PCIe/NVLink host-launch queues.
- **Local screening:** None meaningful; cannot reproduce multi-rank collective barriers or CUDA graph launch queues on M5.
- **Ideal compute configuration:** 2-4 nodes x 8 NVIDIA H100/H200 GPUs (16-32 GPUs total) with NVLink + InfiniBand/RoCE and dual-socket high-core-count CPUs (>=64-128 cores/node) running a real MoE model (e.g., DeepSeek-V3/Mixtral-scale) under EP + DeepEP.
- **Lower-resource configuration:** 1 node with 4-8x A100/H100 80 GB GPUs and a smaller MoE (e.g., Mixtral-8x7B or Qwen-MoE) using intra-node EP with CPU core budgets artificially capped via `cgroups`; preserves host-CPU vs. GPU-launch contention and multi-rank barriers, but cannot establish cross-node RDMA barrier amplification.
- **Estimated resources:** ~40-120 GPU-hours on a 4-8 GPU node for implementing/reproducing CPU-assisted EP, pinning baselines, and skew sweeps (rough estimate; high uncertainty because Alcor [L31] code availability is unconfirmed).
- **Access path:** Uncertain; requires multi-GPU CUDA node access plus either Alcor's code release or building a clean-room prototype on vLLM/SGLang.

**Queries:**
- `"CPU-assisted" OR "CPU-GPU" MoE inference "kernel launch" OR "straggler" OR "collective" OR "all-to-all" barrier`
- `"DeepEP" OR "expert parallelism" "CUDA graph" OR "CPU contention" vLLM OR SGLang launch overhead`
- `site:github.com/vllm-project/vllm OR site:github.com/sgl-project/sglang "CPU" "pinning" OR "affinity" OR "launch" "expert parallel" OR "DeepEP"`
- `"KTransformers" OR "Fiddler" OR "MoE-Lightning" CPU GPU MoE serving "CUDA graph" OR "CPU contention" 2025 OR 2026`

---

### Most decisive new sources (3 total)

1. **Stream-K: Work-centric Parallel Decomposition for Dense Matrix-Matrix Multiplication on the GPU** | 2023 (Submitted 9 Jan 2023) | arXiv | https://arxiv.org/abs/2301.03598
   - **Quote:** `"This provides a near-perfect utilization of computing resources, regardless of how efficiently the output tiling for any given problem quantizes across the underlying processing elements."`
   - **Proves:** GEMM wave-quantization cliffs are eliminated at the kernel decomposition layer across 32,824 geometries without scheduler-side non-monotone chunk tables.
   - **Boundary:** Does not prove that every quantized or Metal/MLX split-K kernel implements Stream-K or removes all dispatch discontinuities.

2. **Mooncake: A KVCache-centric Disaggregated Architecture for LLM Serving** | 2024/2026 (Submitted 24 Jun 2024; last revised 8 Oct 2026) | arXiv | https://arxiv.org/abs/2407.00079
   - **Quote:** `"Unlike traditional studies that assume all requests will be processed, Mooncake faces challenges due to highly overloaded scenarios. To mitigate these, we developed a prediction-based early rejection policy."`
   - **Proves:** Production disaggregated serving already decouples KV cache storage into a cluster-wide CPU/DRAM/SSD pool and applies prediction-based early rejection under overload rather than pinning prefill HBM indefinitely.
   - **Boundary:** Does not prove that direct HBM-to-HBM NIXL pull leases without a host-DRAM KV tier are immune to transient per-peer pinning.

3. **DeepEP (README, V2.6 release)** | undated (V2.6) | GitHub (`deepseek-ai/DeepEP`) | https://raw.githubusercontent.com/deepseek-ai/DeepEP/main/README.md
   - **Quote:** `"It provides high-throughput and low-latency expert-parallel (EP) all-to-all GPU kernels for MoE dispatch and combine"` and `"CUDA Graph capture for copy-engine collectives"`
   - **Proves:** Production EP MoE serving uses GPU-driven low-latency dispatch/combine kernels and CUDA Graph capture, removing per-layer host kernel launch from the decode critical path.
   - **Boundary:** Does not prove that eager-mode or non-graphed CPU-assisted MoE systems cannot suffer host launch stalls when CPU cores are unpinned.
