## Tools Available

- `read_file` (local workspace files)
- `search_web` (web search across arXiv, GitHub, blogs, docs)
- `run_command` (read-only `curl` / `python3` HTTP fetches to open pages and query the arXiv API, plus searching [ledger.tsv](file:///Users/krishna/dev/spelunking/research/R17-distributed-parallelism/ledger.tsv))

**Outcome summary:** Kill 3 (**C04'**, **C06'**, **C03'**), narrow 2 (**C01'**, **C09'**), keep 2 as measure-first (**C11'**, **C02'**). Fund **C11'** first, gated on a local retrospective regret screen.

---

## C01'. How much of tensor parallelism's lead is KV room stranded in separate replicas?

### 1. Shortest rejection
Matching logical KV room across DP4 and TP4 tests a synthetic regime that does not exist in practice: when weights fill most of HBM, TP's weight-memory release (for example, +150% KV room for a 32B BF16 model on 96 GB GPUs) dwarfs stranding, and when weights are small, each replica fits many requests so statistical stranding shrinks as $O(1/\sqrt{N})$. Even in the narrow long-context regime where stranding exceeds 5%, live KV migration ([L7] Llumnix) or NVLink KV pooling (UnifiedSparse, `arXiv:2612.15197`) removes stranding without paying TP collectives, and choosing among three layouts on 4 GPUs does not need a new selector.

### 2. Attacks
1. **Novelty:** Survives (narrowly). No opened source isolates equal-KV-room replica stranding on real GPUs, though [L88], [L87], [L231], and UnifiedSparse (`arXiv:2612.15197`) cover adjacent pieces.
2. **Adjacent work:** Narrows. Classical statistical multiplexing across $R$ bins gives the exact excess-capacity bound $\Delta_{\text{strand}} \approx \frac{z c_v}{\sqrt{N} + 2 z c_v}$ under random routing, and Fluid-Guided Online Scheduling (`arXiv:2504.11320`) already models endogenous KV growth and overflow safety buffers.
3. **Combination:** Narrows. Adding a stranding term to [L231]'s selector is incremental unless stranding changes the winning layout among the three 4-GPU options under realistic uncapped memory.
4. **Simplicity:** Kills (for the selector framing) / Narrows (to diagnostic measurement). On 4 GPUs there are only 3 layouts (DP4, 2xTP2, TP4); fresh KV-aware routing ([L617]) cuts arrival skew in half, and intra-node live KV migration ([L7] Llumnix, < 1 ms per 100 MB over GH200's 6-NVLink mesh) eliminates stranding without TP all-reduce.
5. **Scale:** Narrows. With $N$ total active requests across $R=4$ replicas ($c_v \approx 1$, $z = 1.65$ for 5% overflow), oblivious-routing stranding is ~22.6% at $N=16$ (4/replica), ~14.6% at $N=64$ (16/replica), and ~8.5% at $N=256$ (64/replica); fresh least-loaded routing cuts arrival variance further, so the effect fades rapidly at normal batch sizes.
6. **Oracle:** Open. Uncapped weight release on 96 GB GPUs for a 32B BF16 model (64 GB weights) gives DP4 $4 \times 32 = 128$ GB KV vs. TP4 $4 \times 80 = 320$ GB KV (+150%), dwarfing stranding; the actual post-routing stranding share on real heavy-tailed reasoning traces is unmeasured.
7. **Correctness:** Survives. Controlling KV block caps and routing order cleanly is straightforward.
8. **Feasibility:** Survives. 10 to 20 GPU-hours on one 4-GPU DeltaAI node (fits the unconfirmed 36 GPU-hour balance).
9. **Relevance:** Narrows. Equalized KV room only approximates reality when weights are tiny (FP4/INT4 small models) and contexts are very long; in that regime, prefill TTFT and decode attention bandwidth already dominate layout choice.
10. **Scoop risk:** Open. Active KV-pooling systems (UnifiedSparse `arXiv:2612.15197`, StarInfer [L431]) are directly attacking replica KV silos.

### 3. New sources
- **UnifiedSparse: Cross-Phase KV Pooling for Disaggregated Sparse LLM Serving** (2026, arXiv preprint, https://arxiv.org/abs/2612.15197).
  - *Quote:* "Based on this observation, we present UnifiedSparse, a cross-phase KV management system that decouples KV storage from decode parallelism. By co-locating paired prefill and decode GPUs within the same NVLink domain, UnifiedKV retains hot sparse KV pages on decode GPUs and pools cold pages in prefill HBM while keeping phase computation disaggregated."
  - *Proves:* Intra-node NVLink KV pooling already decouples KV capacity from parallelism layout, improving SLO-constrained goodput by 1.49x to 1.77x over pure-HBM vLLM.
  - *Does not prove:* Does not measure dense-model replica stranding with matched logical KV slots against TP2/TP4.
- **Optimizing LLM Inference: Fluid-Guided Online Scheduling with Memory Constraints** (2025, arXiv preprint, https://arxiv.org/abs/2504.11320).
  - *Quote:* "The difficulty is endogenous memory growth: generated tokens expand the Key-Value (KV) cache, and overflow can evict in-progress requests and waste prior computation. We formulate inference as a multi-stage online scheduling problem with endogenous memory growth, linear iteration times, and GPU-resident KV-cache constraints."
  - *Proves:* Fluid-model admission buffers (WAIT / Nested WAIT) analytically bound KV-overflow evictions under unknown output lengths on a single replica.
  - *Does not prove:* Does not quantify multi-replica stranding vs. TP pooling on real multi-GPU hardware.

### 4. Queries
- `"tensor parallelism" "data parallelism" "KV cache" fragmentation OR stranding OR pooling LLM inference`
- `LLM inference "live migration" OR "KV-aware routing" vs "tensor parallelism" replica pooling memory`
- `vLLM OR SGLang "tensor parallel" vs "data parallel" KV cache utilization routing benchmark 2025 2026`
- `site:arxiv.org "KV cache" "live migration" OR "Llumnix" OR "stranding" OR "pooling" replicas LLM serving 2024 2025 2026`
- `site:arxiv.org "Fluid" OR "AlpaServe" OR "Llumnix" OR "Splitwise" OR "DistServe" "stranding" OR "multiplexing" GPU memory LLM serving`
- arXiv API: `all:"KV cache" AND all:"tensor parallelism" AND all:"data parallelism"`

### 5. What would change my mind
A real-GPU measurement on heavy-tailed reasoning traces showing that, even with fresh least-loaded routing and *uncapped* KV room (e.g., an FP8/INT4 model where weight release is modest), stranding across 4 replicas still causes >= 10% goodput loss that neither admission control nor simple intra-node KV migration recovers.

### 6. Compute
- **Ideal:** One 8-GPU H200/B200 NVSwitch node (tests DP8, 4xTP2, 2xTP4, TP8 under realistic long-context reasoning), 30 to 50 GPU-hours.
- **Smaller setup:** One 4-GPU GH200 node on DeltaAI (DP4, 2xTP2, TP4), 10 to 20 GPU-hours. Uncertainty: 4 GPUs miss TP8 collective costs, and DeltaAI balance is unconfirmed.

### 7. Verdict
**Narrow.** Drop the artificial "matched logical KV room" selector claim; narrow to a diagnostic measurement: *On uncapped 4-GPU dense serving with fresh KV-aware routing and long-context/reasoning traces, what fraction of TP's goodput lead comes from weight-memory release, replica stranding, and step time, and how much of the stranding term is recovered by intra-node KV migration?* "No" result: stranding accounts for under 5% of TP's uncapped goodput lead once routing is fresh, or intra-node migration recovers >= 80% of it.

---

## C02'. Is online layout switching worth its pauses on hours of public traffic?

### 1. Shortest rejection
Sub-second switchers already exist (Moebius [L3] switches in 0.215 to 0.434 s, PipeLive [L103] in under 10 ms), so charging pauses over minute-scale traffic phases adds under 1% overhead and leaves no realistic headroom to beat [L3]'s calibrated policy by 10 percentage points of SLO attainment. On any multi-replica fleet, a static mixed split (one low-latency TP pool plus high-throughput replicas) captures both regimes with zero pauses, making online switching a small-fleet niche.

### 2. Attacks
1. **Novelty:** Narrows. [L625] already computes costed hindsight placement bounds on BurstGPT and ServeGen, and [L3], [L1], [L379], [L381], [L103] build online switchers; only the request-level SLO hindsight bound for single-model layout switching across multi-hour traces is missing.
2. **Adjacent work:** Narrows. Switching with transition costs and dwell times is classical Metrical Task Systems / Smoothed Online Convex Optimization / ski-rental from cloud autoscaling.
3. **Combination:** Survives. Jointly modeling request-level TTFT/TPOT SLOs, in-flight KV state, and switch pause costs creates a real coupling not captured by aggregate-demand models like [L625].
4. **Simplicity:** Open (major threat). A static mixed split (e.g., 1xTP4 + 4xDP1 on 8 GPUs) plus a load-aware router has zero pauses; the card does not bound how much online switching beats the best static mixed split.
5. **Scale:** Narrows. Fleet multiplexing across many replicas smooths arrival variance, shrinking the switching gain to small deployments (4 to 8 GPUs).
6. **Oracle:** Open (major threat to the 10%-over-[L3] bar). With [L3]'s 0.215 to 0.434 s pause, a 60 s phase loses only $0.434 / 60 = 0.72\%$ of time; beating [L3]'s calibrated policy by >= 10 percentage points of SLO attainment requires [L3]'s policy to be badly miscalibrated. Conversely, for multi-second switchers like FastEEP ([L1], 4.2 to 13.4 s) or vLLM Elastic EP (36.4 to 92.0 s), a 1.5x speed ratio requires phase lengths of 13 to 276 s just to break even.
7. **Correctness:** Survives. Trace replay with exact pause accounting is clean if KV-state draining/preservation is modeled faithfully.
8. **Feasibility:** Survives. The hindsight upper bound runs locally on the Apple M5 laptop in days; step-time calibration takes ~10 GPU-hours on DeltaAI.
9. **Relevance:** Survives. Live reconfiguration systems ([L1], [L3], [L379], [L381], [L103]) are a major 2026 systems thread, and teams lack an honest break-even curve against public traces.
10. **Scoop risk:** Open. Dynamo's Autoscaling Gym ([L620]) and [L625] (Dec 2026) are converging directly on multi-hour trace evaluation of online reconfiguration.

### 3. New sources
- No new sources beyond the ledger were needed to challenge C02' (PipeLive `L103`, FlexPipe `L394`, xInfer `L181`, Flying Serving `L381`, Shift Parallelism `L379`, and `L625` are already in [ledger.tsv](file:///Users/krishna/dev/spelunking/research/R17-distributed-parallelism/ledger.tsv); my `Vertumnus` arXiv API query returned 0 matches).

### 4. Queries
- `online parallelism switching LLM inference trace dwell time OR hindsight OR "switch cost" OR "reconfiguration" 2025 2026`
- `site:arxiv.org "PipeLive" OR "dwell time" OR "hindsight" parallelism switching LLM serving 2025 2026`
- arXiv API: `all:"parallelism" AND all:"switching" AND all:"LLM"`
- arXiv API: `all:"ski rental" AND all:"LLM" AND all:"inference"`
- arXiv API: `ti:Vertumnus`

### 5. What would change my mind
A laptop hindsight replay on BurstGPT, Azure, and ServeGen showing that (a) perfect hindsight beats the best *static mixed split* (not just best uniform layout) by >= 10% SLO attainment at realistic sub-second switch costs, and (b) [L3]'s threshold policy leaves a >= 5 to 10% gap to hindsight due to burst/dwell-time misprediction.

### 6. Compute
- **Ideal:** Laptop replay across 3+ multi-hour public traces + one 8-GPU node to measure real step-time curves and switch pauses across TP/DP/EP layouts (~20 to 30 GPU-hours).
- **Smaller setup:** Laptop replay using published step-time curves first (0 GPU-hours), then ~10 GPU-hours on one 4-GPU DeltaAI node for TP1/TP2/TP4 validation. Uncertainty: 4 GPUs cannot test 8-GPU static mixed splits like 1xTP4 + 4xDP1.

### 7. Verdict
**Keep as measure-first (narrowed baseline).** Run the laptop hindsight bound immediately, adding **best static mixed split** alongside best fixed layout and sweeping switch cost from 0.1 s to 60 s. Drop the unrealistic "beat [L3] by 10%" bar unless the replay actually shows [L3] losing >= 10% to hindsight. If hindsight beats the best static mixed split by under 5% even at 0.3 s switch cost, kill the card after the 2-day screen.

---

## C03'. Predict the best scaling fix at a GPU count you have not measured

### 1. Shortest rejection
There are only three or four TP widths inside a node (TP1, TP2, TP4, TP8), so direct measurement at the target width with [L588]'s simple bound takes seconds and dominates extrapolation. Worse, the method is caught in a vice: where scaling is smooth, [L588] already ranks fixes accurately, and where TP8 surprises occur (kernel dispatch cliffs, NVSwitch barriers [L56], cross-socket host jitter), traces fitted on TP1 and TP2 contain no signal to predict the unseen discontinuity.

### 2. Attacks
1. **Novelty:** Narrows. Cross-rank dependency what-if replay is well established in training (Daydream [L633], dPRO [L635], MGraph [L632]); Herschel [L593] does production inference critical-path graphs, and PIE-P (`arXiv:2512.12801`) models multi-GPU TP/PP/DP synchronization isolation.
2. **Adjacent work:** Kills (combined with Attack 3). Coz ([L634]), Daydream ([L633]), dPRO ([L635]), and MGraph ([L632]) already provide dependency-graph critical-path replay; porting to inference decode steps is engineering unless a new extrapolation constraint appears.
3. **Combination:** Kills. Joining dependency-graph replay (Daydream/Herschel) with per-kernel/collective scaling models (AIConfigurator [L291] / xInfer [L181]) is A applied to B, and fails precisely where the two cannot extrapolate unseen kernel-library dispatch changes at held-out TP8.
4. **Simplicity:** Kills. Only 3 to 4 TP widths exist; anyone deploying a fix at TP4 or TP8 has the target node and can run [L588]'s roofline/collective check plus a repeat run directly in seconds.
5. **Scale:** Narrows. The card admits the real surprises happen at TP8, not TP4; fitting on TP1 and TP2 to predict a single point (TP4) on a switchless 4-GPU node is too thin to test scaling extrapolation.
6. **Oracle:** Open. Even with a perfect dependency graph at TP1/TP2, predicting unseen TP8 kernel selection (cuBLAS/CUTLASS/Triton tile changes) or NVSwitch contention is bounded by kernel-database accuracy, not graph replay.
7. **Correctness:** Survives. Checking predictions against applied fixes on identical outputs is a sound validation design.
8. **Feasibility:** Open (resource blocker). The decisive test requires an 8-GPU switched node, which is unconfirmed; DeltaAI only tests one held-out width (TP4) without an NVSwitch.
9. **Relevance:** Narrows. Engineers debug scaling on the target hardware they own; predicting which optimization to engineer for an unowned GPU count is a narrow niche.
10. **Scoop risk:** Open. Herschel ([L593]), MGraph ([L632]), and [L588] are all late-2026 systems in this exact space.

### 3. New sources
- **Fine-Grained Energy Prediction For Parallellized LLM Inference With PIE-P** (2025, arXiv preprint, https://arxiv.org/abs/2512.12801).
  - *Quote:* "Predicting the energy under parallelized inference is complicated by the non-determinism in inter-GPU communication, additional communication overheads, and difficulties in isolating energy during the communication/synchronization phase. We develop a scalable prediction framework that addresses these issues via precise sampling, fine-grained modeling of inter-GPU communication, and careful accounting of parallelization overhead."
  - *Proves:* Fine-grained multi-GPU TP/PP/DP communication and synchronization-phase modeling already exists for LLM inference.
  - *Does not prove:* Does not rank optimization fixes at a held-out TP width.
  - *(Note: a fetch of `https://llm-d.ai/blog/blis-v0-1-release` returned HTTP 404, so BLIS is not cited here.)*

### 4. Queries
- `LLM inference what-if profiling OR critical path prediction "held-out" OR "unmeasured" tensor parallelism 2025 2026`
- `site:arxiv.org "xInfer" OR "BLIS" OR "PIE-P" LLM inference performance prediction tensor parallelism 2025 2026`
- arXiv API: `all:"what-if" AND all:"LLM" AND all:"inference"`
- arXiv API: `id:2512.12801`

### 5. What would change my mind
Showing on a real 8-GPU switched node that [L588]'s method picks the wrong top fix on >= 3 distinct models/batch sizes at TP8 *even when profiling TP8 directly* (removing the dubious "held-out width" requirement), and that cross-rank critical-path replay fixes those misrankings by >= 10 percentage points.

### 6. Compute
- **Ideal:** One 8-GPU H200/B200 NVSwitch node, 30 to 50 GPU-hours.
- **Smaller setup:** One 4-GPU DeltaAI node (TP1, TP2 -> TP4), 15 to 30 GPU-hours. Does not keep the TP8/NVSwitch phenomenon.

### 7. Verdict
**Kill.** Killed by Simplicity (only 3 to 4 TP widths exist; measure the target width directly), Combination/Adjacent work (Daydream/dPRO/Herschel + analytical scaling), and the extrapolation vice (TP1/TP2 cannot predict unseen TP8 kernel-dispatch or NVSwitch discontinuities).

---

## C04'. A slightly slow GPU in a wide expert-parallel group: shift load, eject, or ignore?

### 1. Shortest rejection
Simple arithmetic kills the 5% goodput claim: at EP32, the 1-line rule `eject if slowdown > 1/(W-1), else ignore` already retains at least $31/32 = 96.88\%$ goodput, leaving an absolute physical oracle ceiling of at most 3.07% for *any* load-shifting scheme. Even at EP16's single knife-edge crossover ($s = 6.7\%$), once unshiftable attention (~40% of decode step time) is counted, the maximum possible gain over `{Ignore, Eject}` drops to ~3.9%, and speed-aware expert placement already exists in GEM ([L351]), ViBE ([L227]), and Relief (`arXiv:2611.11402`).

### 2. Attacks
1. **Novelty:** Kills (narrowly) / Narrows. GEM ([L351]) and ViBE ([L227]) already map experts by measured GPU speed; StreamEP ([L646], SOSP 2026) removes EP barriers; Relief (`arXiv:2611.11402`, Nov 2026) rebalances replicated experts per step; MCCL (`arXiv:2610.17091`, Oct 2026) detects persistent gray failures and hot-swaps collective schedules in ~12 ms.
2. **Adjacent work:** Narrows. Tiered straggler policies (Guard [L656]: defer ~10%, eject >= 20%) and speculative/weighted load shedding are standard in HPC and distributed training.
3. **Combination:** Narrows. Combining periodic speed-aware expert placement ([L351]/[L227]) with a watchdog-plus-eject threshold ([L22]/[L656]) introduces no new systems constraint.
4. **Simplicity:** Kills. The 1-line rule `eject if s > 1/(W-1), else ignore` (with Elastic EP [L22] taking 6 to 11 s, or 0.28% of a 1-hour gray failure) is within 3.1% of the theoretical cluster capacity at EP32 and within ~3.9% at EP16 with unshiftable attention.
5. **Scale:** Kills. Wider EP groups make ejection *cheaper* ($1/W$ loss: 6.25% at EP16, 3.13% at EP32, 1.56% at EP64), so the phenomenon shrinks monotonically as EP width grows.
6. **Oracle:** Kills. Exact arithmetic for one rank slowed by $s \in [0.05, 0.15]$:
   - Ideal cluster capacity of $W-1$ healthy ranks + 1 rank at speed $\frac{1}{1+s}$ is $\frac{W - 1 + 1/(1+s)}{W}$.
   - **EP32:** Eject keeps $31/32 = 96.875\%$. At $s = 5\%$, ideal capacity is $(31 + 0.9524)/32 = 99.85\%$, max relative gain $= 99.85/96.875 - 1 = \mathbf{3.07\%}$ (< 5%). At $s = 15\%$, ideal capacity is $99.59\%$, max relative gain $= \mathbf{2.80\%}$ (< 5%).
   - **EP16:** At $s = 5\%$, Ignore keeps $1/1.05 = 95.24\%$, ideal capacity is $99.70\%$, max relative gain $= \mathbf{4.68\%}$ (< 5%). At the knife-edge $s = 6.7\%$ (where Ignore = Eject = $15/16 = 93.75\%$), ideal capacity is $99.61\%$, max relative gain is $6.25\%$ *only* if 100% of attention and experts shift with zero overhead. With unshiftable attention at $\alpha = 40\%$ of step time, step time still slows by $0.4 \times 6.7\% = 2.68\%$, capping goodput at $97.39\%$ and max gain over `{Ignore, Eject}` at $97.39/93.75 - 1 = \mathbf{3.88\%}$ (< 5%).
7. **Correctness:** Survives. Detecting a 5 to 15% slowdown reliably without false-positive ejections is a real engineering problem, already targeted by FaultSense ([L652]) and Guard ([L656]).
8. **Feasibility:** Open (severe blocker). Decisive evaluation requires 16 to 32 GPUs with clock/power throttling privileges; no access path exists.
9. **Relevance:** Narrows. Real gray failures in production are either transient jitter (ignore) or severe (> 20% degradation, where eject immediately wins).
10. **Scoop risk:** Open. Active 2026 work on MoE gray failures and per-step balancing (FaultSense [L652], StreamEP [L646], Relief `arXiv:2611.11402`, MCCL `arXiv:2610.17091`).

### 3. New sources
- **A Per-Step Load-Balancing Engine for Expert-Parallel MoE Serving** (2026, arXiv preprint / submitted to HPCA 2027, https://arxiv.org/abs/2611.11402).
  - *Quote:* "We introduce Relief, a bidirectional pairwise relaxation that makes the linear program unnecessary, coming within a fraction of a point of the per-step optimum in a few passes of integer halving over the token counts... recovering up to 37.3 percentage points over the deployed static placement, while adding 0.02% of a current accelerator's transistors."
  - *Proves:* Per-step token-to-replica load balancing in EP decode is already solved down to 100-microsecond layers via CUDA kernels and hardware engines.
  - *Does not prove:* Does not specifically test a 5 to 15% clock-slowed GPU against ejection.
- **MCCL: Measurement-based Collective Communication Library** (2026, arXiv preprint, https://arxiv.org/abs/2610.17091).
  - *Quote:* "MCCL passively measures GPU-to-GPU throughput, detects persistent degradation, re-synthesizes the affected communication-intensive schedules with warm-started synthesizers, and hot-swaps them without interrupting training... low schedule hot-swap time (about 12 ms)."
  - *Proves:* Runtime passive detection and millisecond-scale adaptation to persistent gray failures in collective communication is already demonstrated.
  - *Does not prove:* Targets training collectives rather than MoE EP decode expert shifting vs. ejection.

### 4. Queries
- `MoE "expert parallel" straggler OR "slow GPU" OR "gray failure" load shedding OR eject OR rebalance inference 2025 2026`
- `"straggler" MoE "expert parallel" slow GPU inference arxiv 2025 2026`
- arXiv API: `ti:"A Per-Step Load-Balancing Engine"`, `all:"gray failure" AND all:"LLM"`, `all:"straggler" AND all:"MoE" AND all:"inference"`

### 5. What would change my mind
Nothing for the single-slow-GPU EP16/EP32 question as stated; the oracle arithmetic is a hard ceiling. Only a *multi-straggler* regime (e.g., 3 to 4 simultaneously degraded GPUs in EP16 where ejection loses 19 to 25% of capacity) could open > 5% headroom, and even then GEM/ViBE + weighted DP routing is the obvious baseline.

### 6. Compute
- **Ideal:** 16 to 32 GPUs (2 to 4 nodes of 8x H200/B200) with root/clock-cap access, 40+ GPU-hours.
- **Smaller setup:** Analytical model on laptop (already kills it); 4-GPU DeltaAI cannot reproduce the EP16/EP32 ejection crossover (at $W=4$, ejecting costs 25%).

### 7. Verdict
**Kill.** Hard mathematical kill on Oracle and Scale (< 3.1% ceiling at EP32, < 3.9% at EP16 with unshiftable attention), plus Simplicity, Novelty (GEM/ViBE/Relief/StreamEP), and blocked 16 to 32 GPU compute.

---

## C06'. When does a simple bandwidth model pick too many GPUs for quantized weights?

### 1. Shortest rejection
There are only three or four TP widths per node (TP1, TP2, TP4, TP8), so measuring decode step time at every width takes under five minutes once per model and completely dominates building a shard-specific kernel timing model. Moreover, a weight-read floor plus measured collectives is a physical lower bound on step time, so actual slower kernels cannot beat it to halve the chosen GPU count without missing the step-time target (except against a strawman pessimistically-derated bandwidth model).

### 2. Attacks
1. **Novelty:** Kills. AIConfigurator ([L291]) and `nvidia/aisimulate-fpm-dataset` ([L621]) already replace raw bandwidth models with pre-profiled per-shape kernel timing databases specifically to capture quantized kernel inefficiencies; [L588], [L341], and [L622] already document small-shard quantized regressions.
2. **Adjacent work:** Narrows. Operator-level lookup tables and microbenchmark-calibrated cost models (Vidur [L365], AIConfigurator [L291], TVM/Ansor cost models) are standard practice.
3. **Combination:** Kills. Timing a shard-sized kernel and plugging it into a selector has no new systems constraint.
4. **Simplicity:** Kills. The card admits the simple rival is "just measure every width. There are only three or four." If you have the GPU to time shard-specific kernels at TP1/TP2/TP4/TP8, you already have the GPU to time a 10-second decode step at each of those 3 to 4 widths.
5. **Scale:** Narrows. On 4-GPU GH200 (TP1/TP2/TP4), shards stay large enough that kernel-tiling cliffs are far milder than at TP8 on Blackwell FP4.
6. **Oracle:** Kills (as posed). Let $T_{\text{bw}}(W)$ be the weight-read floor plus measured collectives at width $W$. Because real kernels satisfy $T_{\text{actual}}(W) \ge T_{\text{bw}}(W)$ (weights do not fit in L2 cache), if the bandwidth floor rejects $W/2$ ($T_{\text{bw}}(W/2) > T^*$) and picks $W$, then $T_{\text{actual}}(W/2) \ge T_{\text{bw}}(W/2) > T^*$ also misses $T^*$. Shard timing can only halve the GPU count against a *pessimistically derated* bandwidth heuristic, or detect the inverted case where $W$ is slower than $W/2$ (which direct 5-minute measurement already catches).
7. **Correctness:** Survives. Kernel name logging and step-time measurement are straightforward.
8. **Feasibility:** Open (hardware mismatch). GH200 on DeltaAI lacks native FP4 Tensor Cores, so INT4 must stand in and TP8 cannot be tested.
9. **Relevance:** Narrows. Quantized small-shard kernel cliffs are real engineering bugs (e.g., [L622], SGLang FP8 small-batch issues), which teams fix in kernels rather than modeling around with a selector.
10. **Scoop risk:** Kills (via Novelty). `ai-dynamo/aiconfigurator` and `aisimulate` already ship per-shape kernel profiling databases.

### 3. New sources
- **aiconfigurator README** (`ai-dynamo/aiconfigurator`, 2025/2026, GitHub, https://raw.githubusercontent.com/ai-dynamo/aiconfigurator/main/README.md).
  - *Quote:* "AIConfigurator is in a maintenance-only transition to AISimulate. New features, model coverage, and other active development belong in the AISimulate repository."
  - *Proves:* Industry tooling has already standardized on pre-profiled operator-timing databases (now moving into AISimulate + [L621]) rather than raw bandwidth formulas.
  - *Does not prove:* Does not directly measure how often a raw bandwidth formula over-allocates GPUs on GH200 INT4.

### 4. Queries
- `quantized FP4 OR FP8 OR INT4 "tensor parallelism" optimal TP degree OR "TP8 slower than TP4" kernel tiling LLM decode 2025 2026`
- `site:github.com vllm OR sglang "TP=8" slower than "TP=4" OR "tp8" "tp4" FP8 OR FP4 OR INT4 decode`
- arXiv API: `all:"FP4" AND all:"tensor parallelism" AND all:"decode"`

### 5. What would change my mind
Nothing for a TP-width selector on 3 to 4 widths. Only a *kernel-design* contribution (fixing why FP4/INT4 small-shard matmuls fall off a cliff at TP8) would be publishable, and that is outside C06'.

### 6. Compute
- **Ideal:** One 8-GPU Blackwell (B200/GB200) node with native FP4 kernels, 10 to 20 GPU-hours.
- **Smaller setup:** One 4-GPU GH200 DeltaAI node with INT4/FP8/BF16, 8 to 15 GPU-hours (loses both native FP4 and TP8).

### 7. Verdict
**Kill.** Killed by Simplicity (measuring all 3 to 4 widths directly takes minutes), Novelty (AIConfigurator/[L621] already uses per-shape kernel databases), and Oracle physics (a true bandwidth floor cannot be beaten by real kernels to halve GPU count).

---

## C09'. What is left of link contention after small chunks and network priorities?

### 1. Shortest rejection
DualPath (`arXiv:2602.21548v2`, Feb 2026) already demonstrates on real InfiniBand clusters that mapping model-execution collectives to a high-priority Virtual Lane (~99% WRR) and KV transfers to a low-priority VL, paired with CNIC-assisted copy for PCIe arbitration, leaves model execution virtually unaffected. With packet-level hardware preemption on 200 to 400 Gbps NICs, wire-level head-of-line blocking is ~0.16 microseconds per 4 KB packet (< 0.05% of a decode layer), leaving only narrow RNIC/PCIe/RoCE-PFC edge cases when users also mix in live expert weight moves.

### 2. Attacks
1. **Novelty:** Narrows heavily. DualPath (`arXiv:2602.21548v2`, Feb 2026) solves InfiniBand VL + CNIC PCIe isolation for collectives + KV transfers on real hardware; ShadowServe (`arXiv:2509.16857`, Sep 2025) offloads KV fetch to SmartNICs; DIC ([L669]) solves RNIC WQE-submission overhead; [L665] simulates inference-aware CC. Only concurrent **3-way** traffic (EP all-to-all + KV transfer + live expert weight migration) on shared RoCE/Slingshot RNICs remains unmeasured on real hardware.
2. **Adjacent work:** Narrows. Strict-priority Virtual Lanes (InfiniBand), DSCP/TC queues + PFC (RoCE), and receiver-driven/deadline packet pacing (Homa, pFabric, Timely) are mature datacenter networking primitives.
3. **Combination:** Narrows. Adding live expert weight moves alongside KV transfer on the low-priority VL is just more low-priority bulk bytes unless it triggers a specific RNIC resource exhaustion (QP/WQE cache thrashing, PCIe credit starvation, or RoCE PFC pause-frame bleed).
4. **Simplicity:** Open (strong threat). Hardware VL/DSCP strict priority + <= 256 KB chunks + off-thread submission (or CNIC-assisted copy per DualPath) is already simple and deployed; dedicated NICs ([L129]) remain the production default on high-end clusters.
5. **Scale:** Open. At 2 nodes, switch-level incast is tiny compared to 32+ node wide-EP clusters; conversely, per-RNIC PCIe/WQE contention *does* appear at 2 nodes.
6. **Oracle:** Open (tight wire bound). At 200 Gbps (Slingshot 11), a 4 KB packet takes $4096 \times 8 / (200 \times 10^9) = \mathbf{0.16\,\mu\text{s}}$; even a non-preemptible 256 KB chunk takes **10.5 $\mu$s**, vs. a 20 to 50 ms decode step (0.02% to 0.05% per layer). Any > 5% p99 decode inflation *after* hardware priorities + small chunks + off-thread submission must come from non-wire bottlenecks (PCIe root complex, RNIC WQE/DMA queues, or shared PFC pause buffers), which are unmeasured for the 3-way mix.
7. **Correctness:** Survives. Isolating p99 decode step time with and without background transfers is clean if clock sync and traffic classes are verified.
8. **Feasibility:** Open (major blocker). Multi-node DeltaAI access is unconfirmed, and normal HPC users typically cannot configure Slingshot 11 traffic classes / QoS policies.
9. **Relevance:** Narrows. Rack-scale NVL72 and CloudMatrix384 ([L129]) separate scale-up EP fabrics from scale-out KV/storage fabrics; shared-RNIC contention matters mainly on Ethernet/RoCE or smaller multi-node clusters without separate rails.
10. **Scoop risk:** Open (high). DualPath (Feb 2026), DIC (Dec 2026), StarInfer (Dec 2026), and [L665] (Nov 2026) show intense 2026 activity on this exact boundary.

### 3. New sources
- **DualPath: Breaking the Storage Bandwidth Bottleneck in Agentic LLM Inference** (2026, arXiv preprint, https://arxiv.org/abs/2602.21548).
  - *Quote:* "All model inference communication traffic is assigned to a dedicated high-priority VL, while all other traffic, including KV-Cache transfer, is mapped to a separate low-priority VL. We configure the VL arbiters of all network switches and NICs with a weighted round-robin policy that reserves approximately 99% of total bandwidth to high-priority VL... This configuration ensures that model execution traffic is virtually unaffected by KV-cache transfers." (Section 5.1; Section 5.2 adds CNIC-assisted H2D/D2H copy so the CNIC's VL arbiter schedules GPU PCIe traffic too.)
  - *Proves:* Native InfiniBand VL QoS + CNIC-assisted PCIe arbitration already isolates model collectives from bulk KV transfers on real hardware, directly undercutting the need for software deadline pacing on InfiniBand.
  - *Does not prove:* Does not test concurrent expert weight migration or RoCE/Slingshot-11 RNICs without CNIC-assisted copy.
- **ShadowServe: Interference-Free KV Cache Fetching for Distributed Prefix Caching** (2025, arXiv preprint, https://arxiv.org/abs/2509.16857).
  - *Quote:* "ShadowServe separates a control plane on the host and a data plane fully offloaded to the SmartNIC, which eliminates interference to both host GPU and CPU... achieves up to 2.2x lower loaded time-per-output-token (TPOT)."
  - *Proves:* Offloading KV data-plane work off the host CPU and GPU removes TPOT interference from concurrent KV fetches.
  - *Does not prove:* Does not evaluate MoE EP all-to-all or live expert weight migration on shared RNICs.

### 4. Queries
- `RDMA OR InfiniBand "all-to-all" "KV cache" interference OR contention "priority" OR "QoS" OR "chunk" MoE inference 2025 2026`
- `site:arxiv.org "RDMA" OR "InfiniBand" "KV cache" "all-to-all" OR "collective" interference OR QoS OR priority LLM inference 2025 2026`
- arXiv API: `ti:DualPath`, `ti:ShadowServe`, `all:"Virtual Lane" AND all:"LLM"`, `all:"QoS" AND all:"RDMA" AND all:"LLM"`

### 5. What would change my mind
A real 2-node measurement on InfiniBand or RoCE showing that *even with* DualPath-style hardware VL/DSCP priorities (99%/1%), <= 256 KB chunks, and off-thread/CNIC submission, concurrent EP all-to-all + KV transfer + expert weight migration still inflates p99 decode step time by > 5%, and identifying the exact RNIC/PCIe/PFC mechanism causing it.

### 6. Compute
- **Ideal:** 2 to 4 nodes with 400G RoCEv2 or InfiniBand NICs and admin control over VL/DSCP/PFC queues, 20 to 40 GPU-hours.
- **Smaller setup:** 2 DeltaAI nodes (Slingshot 11), ~10 to 15 GPU-hours. High uncertainty: Slingshot traffic-class control is likely restricted for normal users, which would prevent running the strict-priority baseline faithfully.

### 7. Verdict
**Narrow (measure-first, gated on hardware QoS access).** Narrow to: *On real shared-RNIC multi-node hardware (RoCEv2 or InfiniBand with VL/DSCP priorities enabled), does 3-way concurrent EP all-to-all, KV transfer, and expert weight migration still inflate p99 decode step time by > 5% after DualPath-style hardware priorities, <= 256 KB chunks, and off-thread submission?* "No" result: hardware priorities + small chunks + off-thread submission already stay within 5% p99, killing software pacing.

---

## C11'. Does five minutes of measurement beat a layout planner across nodes?

### 1. Shortest rejection
A head-to-head ranking benchmark of 2026 layout planners risks being a perishable leaderboard (AIConfigurator [L291] is already maintenance-only in favor of AISimulate, and `llm-d` already ships calibration scripts), while lightweight calibration transfer ([L640], 1.34% to 6.36% MAPE) and Bayesian configuration tuning (BOute, `arXiv:2602.10729`, MLSys 2026) already exist. However, no opened source proves whether published planners actually stay within 5% top-pick regret across non-flat multi-node networks, so **no full rejection sticks** if the work diagnoses the structural modeling errors behind rank flips rather than just scoring tool versions.

### 2. Attacks
1. **Novelty:** Survives (narrowly). [L363] tests four planners on one flat node; [L640] tests 1P-1D -> 3P-1D calibration transfer on one engine; [L367] reports prediction accuracy on 16 GPUs without cross-planner regret; BOute (`arXiv:2602.10729`) optimizes heterogeneous model routing + GPU placement via MOBO rather than benchmarking analytical planners vs. 5-minute calibration across non-flat multi-node layouts.
2. **Adjacent work:** Narrows. Active microbenchmarking / BO beating static analytical models on non-flat clusters is well known in cloud/analytics tuning (Ernest, CherryPick, Morphling); the contribution must hinge on LLM-specific multi-node mechanisms (e.g., disaggregated KV transfer, EP/PP/TP cross-node cliffs, continuous batching under SLOs).
3. **Combination:** Survives. Comparing analytical/simulator planners against active 5-minute calibration on shared multi-node ground truth is a coherent evaluation and methodology question, not A+B.
4. **Simplicity:** Open. The candidate *is* the simple baseline (5-minute calibration vs. complex planners); its own rival is Bayesian search over real runs, which may take > 5 minutes because spinning up 50 multi-node vLLM/SGLang layouts costs minutes per cold start (whereas a 5-minute microbenchmark fit avoids restarting the engine 50 times).
5. **Scale:** Survives. Testing >= 8 GPUs across >= 2 nodes on non-flat networks directly targets the regime where single-node flat assumptions break.
6. **Oracle:** Open. If published planners (AISimulate, LLMServingSim 2.0 [L374], Frontier [L367], ROSS [L370]) already achieve <= 5% top-pick regret on multi-node sweeps, the gap disappears. A local retrospective screen on published sweeps settles this cheaply.
7. **Correctness:** Survives. Defining regret at matched TTFT and TPOT targets across identical engine versions and traces is rigorous, provided planner calibration inputs are fair.
8. **Feasibility:** Open (major compute blocker). Measuring >= 50 multi-node settings at ~5 min each on 8 GPUs is ~33 GPU-hours for a single model/workload/repeat, and 300 to 600 GPU-hours for a full multi-model paper (10x+ the unconfirmed 36 GPU-hour DeltaAI balance). Needs an allocation, though retrospective scoring runs locally today.
9. **Relevance:** Survives. Multi-node layout selection (TP/PP/DP/EP + P/D split) is a daily, high-cost production problem, and teams routinely distrust static planners off flat NVLink nodes.
10. **Scoop risk:** Open (high). `ai-dynamo/aiconfigurator` is transitioning to `aisimulate`, and `llm-d` is actively building BLIS + router calibration workflows. Framing around *structural failure modes* (not a point-in-time tool bakeoff) is mandatory to survive scoop risk.

### 3. New sources
- **BOute: Cost-Efficient LLM Serving with Heterogeneous LLMs and GPUs via Multi-Objective Bayesian Optimization** (2026, MLSys 2026, https://arxiv.org/abs/2602.10729).
  - *Quote:* "BOute employs a multi-objective Bayesian optimization (MOBO) framework to co-optimize the routing strategy and model deployment, thereby maximizing the cost-efficiency of the serving system while guaranteeing response quality... reducing serving costs by 15%-61% (38% on average) while maintaining the same performance targets."
  - *Proves:* Multi-objective Bayesian optimization is already a published MLSys 2026 baseline for LLM serving deployment and parallelism configuration.
  - *Does not prove:* Does not benchmark analytical layout planners against a 5-minute microbenchmark calibration on homogeneous non-flat multi-node clusters.
- **aiconfigurator README** (`ai-dynamo/aiconfigurator`, 2025/2026, GitHub, https://raw.githubusercontent.com/ai-dynamo/aiconfigurator/main/README.md).
  - *Quote:* "AIConfigurator is in a maintenance-only transition to AISimulate. New features, model coverage, and other active development belong in the AISimulate repository."
  - *Proves:* Confirms rapid planner churn, raising perishable-benchmark risk if C11' only scores specific 2026 tool versions.
  - *Does not prove:* Does not establish AISimulate's multi-node top-pick regret.

### 4. Queries
- `LLM inference parallelism planner benchmark OR "regret" OR "calibration" vs simulator multi-node 2025 2026`
- `"Aiconfigurator" OR "AIConfigurator" OR "Vidur" OR "LLMServingSim" accuracy multi-node layout planning 2025 2026`
- `site:arxiv.org "AIConfigurator" OR "LLMServingSim" OR "APEX" LLM inference configuration planner multi-node 2025 2026`
- `site:github.com ai-dynamo OR llm-d OR vllm "aiconfigurator" OR "planner" multi-node accuracy OR calibration`
- `"Bayesian optimization" LLM inference parallelism configuration tuning 2025 2026`
- arXiv API: `all:"Bayesian" AND all:"LLM serving" AND all:"parallelism"`, `all:"inference" AND all:"simulator" AND all:"regret"`

### 5. What would change my mind
Retrospective scoring on published multi-node sweeps (e.g., Frontier [L367], LLMServingSim 2.0 [L374], `nvidia/aisimulate-fpm-dataset` [L621]) showing that existing planners already achieve <= 5% top-pick regret across non-flat interconnects, or that a 5-minute calibration fails to beat 10% regret due to unmodeled dynamic batching / queuing effects.

### 6. Compute
- **Ideal:** 2 to 4 nodes (16 to 32 GPUs) across two distinct interconnects (e.g., Slingshot 11 + InfiniBand/RoCE), 300 to 600 GPU-hours for full >= 50-setting ground-truth sweeps.
- **Smaller setup:** Step 1: 0 GPU-hours on laptop for retrospective regret scoring of published multi-node sweeps. Step 2: 2 DeltaAI nodes (8x GH200 over Slingshot 11), ~40 to 80 GPU-hours for one model across 50 settings (requires renewing/expanding the DeltaAI allocation).

### 7. Verdict
**Keep as measure-first.** Gate all GPU spending on a local retrospective regret study of published multi-node sweeps. If planners show > 10% top-pick regret on non-flat networks, elevate to a thesis/paper focused on *why* planners misrank and a principled 5-minute active-calibration transfer method (compared against BOute-style BO as well as analytical planners).

---

## Ranking of the Seven

1. **C11' (Keep as measure-first)** — Strongest real-world relevance, cleanest falsifiable regret metric, zero-cost local screening step via retrospective sweeps, and a clear path to a top systems venue if framed around structural misranking causes rather than a perishable tool leaderboard.
2. **C02' (Keep as measure-first)** — Very cheap local falsification (2-day laptop hindsight bound on public traces), directly tests a core unverified premise of five 2026 switching papers; must add static mixed split as a baseline and drop the unrealistic "beat Moebius by 10%" bar.
3. **C09' (Narrow, measure-first)** — DualPath (`arXiv:2602.21548v2`) largely solves InfiniBand VL + PCIe isolation for collectives + KV, and wire HoL blocking is ~0.16 $\mu$s; only a narrow 3-way RoCE/Slingshot RNIC residual test remains, blocked on multi-node QoS privileges.
4. **C01' (Narrow)** — Runnable on DeltaAI, but the matched-KV-room selector framing is synthetic (weight release dominates uncapped serving; stranding shrinks as $O(1/\sqrt{N})$ and is removable via intra-node KV migration). Useful only as a short diagnostic measurement.
5. **C03' (Kill)** — Killed by Simplicity (only 3 to 4 TP widths exist), Combination/Adjacent work (Daydream/dPRO/Herschel + analytical scaling), and the TP1/TP2-to-TP8 extrapolation vice.
6. **C06' (Kill)** — Killed by Simplicity (measure all 3 to 4 widths in 5 minutes), Novelty (AIConfigurator / [L621]), and Oracle physics (real kernels cannot beat a weight-read floor to halve GPU count).
7. **C04' (Kill)** — Hard mathematical kill on Oracle and Scale (< 3.1% ceiling at EP32, < 3.9% at EP16 with unshiftable attention), plus Novelty (GEM/ViBE/Relief/StreamEP) and blocked 16 to 32 GPU compute.

## The One I Would Fund

**Fund C11'**, with a strict two-stage gate: spend the first two weeks running a **zero-GPU-hour retrospective regret audit** on published multi-node sweeps (and run **C02'**'s 2-day laptop hindsight bound in parallel as a cheap backup). Only apply for a multi-node DeltaAI allocation for **C11'** once the retrospective audit confirms that current planners exceed 10% top-pick regret on non-flat networks and pinpoints the structural modeling failures causing rank flips.