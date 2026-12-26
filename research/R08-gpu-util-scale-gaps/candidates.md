# R08 candidates

Seeds come from the six frontier sweeps (`frontier/A.md` to `frontier/F.md`). Each card names the seed and its kind: **FW** (future work the authors named), **LIM** (a limitation they stated), **SCALE** (evaluated at a scale too small for a scale-sensitive claim). Seeds dropped before carding are listed at the end with the reason.

Compute vocabulary: **Colab** = one CUDA GPU (type not guaranteed). **Node** = one 8-GPU NVLink server. Access beyond Colab is unconfirmed for every card.

---

## C1. Interference prediction error past two LLM tenants on one GPU

Seed A1 (SCALE + LIM). Lenses L-11, L-04.

- **Existing mechanism.** Spatial-sharing systems split one GPU's SMs between LLM tenants with MPS or green contexts and admit work using a predictor of each tenant's slowdown. Predictors are pairwise: Mosaic takes "two GPU kernels" [L17], PairSight predicts high/low-priority pairs [L16], Harli models one co-runner [L13]. SM partitioning does not partition memory bandwidth [L25], and decode is bandwidth-bound.
- **Problem.** No public number for how predictor error grows at 3 to 8 LLM tenants. Aegaeon packs up to 7 models per GPU in production [L6].
- **Why now.** Green contexts made SM splits cheap; 2026 papers (Mosaic, PairSight, Parallax) still stop at pairs or non-LLM models.
- **Existing work.** Parallax gives an error curve to 6 tasks for CNN/BERT/GPT-2 (7.46% to 14.46%) [L18]. JigSLO reports 11-15% MAPE for heterogeneous LLMs but tenant count per GPU is unclear [L19].
- **Exact gap.** Error growth vs tenant count for LLM decode/prefill tenants with KV cache under SM partitioning, and whether a pairwise-composed predictor misses SLO violations.
- **Research question.** Can a predictor that models summed memory-bandwidth demand keep TPOT prediction error under 10% at 4 to 8 co-located LLM tenants on one GPU, compared with pairwise-composed predictors (Mosaic/PairSight style), while admitting at least as many tenants at the same SLO? "No" if pairwise error stays under 10% at 8 tenants, or the bandwidth term does not reduce it.
- **Hypothesis.** Pairwise error grows superlinearly once summed decode bandwidth demand nears peak.
- **Cheapest decisive test.** One GPU, 1B to 8B models, green contexts or MPS, sweep 1 to 8 tenants, measure step time vs pairwise prediction.
- **Novelty threat.** JigSLO [L19], Parallax [L18].
- **Scale risk.** Low; the phenomenon lives on one GPU.
- **Compute.** Readiness: runnable on Colab if MPS works in the container (unverified); green contexts need CUDA 12.4+ and a supported driver. Blocker: none for screening. Local: none (Apple has no MPS/green contexts). Ideal: 1 H100 80 GB. Lower: 1 A100 40 GB or L4 with 0.5B-3B models (bandwidth sum still saturates). Estimate: about 20 GPU-hours (heuristic). Access: Colab confirmed; GPU type uncertain.

## C2. Cross-rank straggling when best-effort work shares a tensor-parallel instance

Seed A2 (LIM + SCALE). Lenses L-11, L-16.

- **Existing mechanism.** Harvesting systems co-locate best-effort work on GPUs serving an online LLM. Orion runs one scheduler per GPU [L1]; AdMix applies one decision uniformly across ranks, tested at TP=2 [L21]. A TP decode step ends at the all-reduce, so it waits for the slowest rank.
- **Problem.** Per-rank interference is not identical; Valve sees "32% of instances show only partial overlap" of busy periods in production [L20].
- **Why now.** Online/offline co-location is shipping (Valve [L20], ConServe [L14]); TP is the default for 30B+ models.
- **Existing work.** Single-GPU harvesting is crowded [L7] [L13] [L14] [L17]. MOLT covers memory under TP, not compute skew [L24].
- **Exact gap.** Does step time under co-location grow with TP degree like the expected maximum of per-rank slowdowns, and does coordinated cross-rank admission recover it?
- **Research question.** Can cross-rank coordinated admission of best-effort kernels keep online TPOT within 5% of solo at TP=4 and TP=8, compared with per-rank independent admission and uniform admission, while harvesting at least as much best-effort throughput? "No" if per-rank admission already stays within 5% at TP=8 or the penalty does not grow with TP degree.
- **Hypothesis.** Independent admission inflates p99 step time with TP degree; coordination removes most of it.
- **Cheapest decisive test.** 2 then 4 GPUs, inject controlled per-rank best-effort load, measure step-time distribution vs max-of-k model.
- **Novelty threat.** AdMix [L21]; straggler work in training [L323].
- **Scale risk.** The effect needs TP>=4 to show a trend.
- **Compute.** Readiness: blocked on compute. Blocker: Colab is one GPU. Local: none. Ideal: 1 node of 8 H100 with NVLink. Lower: 4 A100 or 4 L4 on PCIe (changes all-reduce cost; trend still visible). Estimate: 30-60 GPU-hours (heuristic). Access: unconfirmed; needs a rented 4-8 GPU node.

## C3. KV transfer contention when disaggregated pools cross an oversubscribed fabric

Seed B2 (SCALE + LIM). Lenses L-06, L-16.

- **Existing mechanism.** Prefill/decode disaggregation sends each request's KV from a prefill GPU to a decode GPU [L102] [L103]. Real-hardware evaluations place pools under one switch or on NVLink and find the network rarely matters [L102] [L119]; TetriInfer emulates the network [L106].
- **Problem.** A production trace puts median KV transfer time at about 1.10x prefill time [L121]. NetKV studies network-aware decode choice in simulation only and names real-cluster validation as next [L120].
- **Why now.** Multi-turn agent sessions move whole contexts; PD disaggregation ships in Dynamo [L124] and llm-d.
- **Existing work.** NetKV [L120] and the optical KV network paper [L121] model contention; no real-hardware measurement found.
- **Exact gap.** Measured TTFT inflation from concurrent KV transfers on oversubscribed RDMA uplinks, and whether network-aware decode selection recovers it on real hardware.
- **Research question.** Can network-aware decode-instance selection reduce p99 TTFT by at least 20% at 2:1 or worse uplink oversubscription, compared with load-only selection (Dynamo/llm-d default), on real RDMA hardware? "No" if measured transfer contention adds under 5% to p99 TTFT at realistic oversubscription.
- **Cheapest decisive test.** 2 RDMA nodes, NIC rate limiting to emulate oversubscription, multi-turn trace.
- **Novelty threat.** NetKV [L120].
- **Scale risk.** Rate limiting may not reproduce multi-tier incast.
- **Compute.** Readiness: blocked on compute. Blocker: needs RDMA NICs across nodes. Local: simulator replay only. Ideal: 4+ nodes, 2-tier fabric. Lower: 2 nodes x 2-4 GPUs with RDMA and rate limiting (loses true incast). Estimate: 50-100 GPU-hours (heuristic). Access: unconfirmed; RDMA multi-node rental is the hard part.

## C4. Intra-GPU prefill/decode splitting vs a ratio-tuned disaggregated pool behind a router

Seed B3 (SCALE). Lenses L-06, L-10.

- **Existing mechanism.** semi-PD, Bullet, Nexus, DuetServe and SGLang PD-Multiplexing split one GPU's SMs between prefill and decode [L108] [L109] [L110] [L111] [L123]. They compare against 1P+1D disaggregation where the ratio cannot be tuned [L111], on one node with Poisson arrivals.
- **Problem.** At pool scale the disaggregated baseline can pick finer ratios and adapt them [L115] [L116] [L124]; the single-node comparison may overstate intra-GPU splitting.
- **Exact gap.** The advantage of intra-GPU splitting over a ratio-tuned, adaptive disaggregated pool of equal GPU count, behind a router, under real arrivals.
- **Research question.** Does intra-GPU prefill/decode splitting still beat an adaptively ratio-tuned disaggregated pool of 8 GPUs on SLO goodput by at least 10% under BurstGPT or ServeGen arrivals? "No" if the tuned pool matches it within 10%.
- **Cheapest decisive test.** One 8-GPU node: 8 SM-split instances vs best static and adaptive xP+yD, same router, replayed trace.
- **Novelty threat.** semi-PD's Dynamo routing run [L108]; FluidPD [L118].
- **Scale risk.** 8 GPUs may still be too small to show ratio granularity.
- **Compute.** Readiness: blocked on compute. Blocker: needs 8 GPUs. Local: none. Ideal: 1-2 nodes H100. Lower: 4 GPUs (coarser ratio choices). Estimate: 40-80 GPU-hours (heuristic). Access: unconfirmed.

## C5. RL post-training speedups measured as wall-clock time to target reward

Seed D2 (LIM + FW). Lenses L-04, L-10.

- **Existing mechanism.** Async and partial-rollout RL systems cut long-tail rollout idling [L310] [L312] [L316] and report throughput plus reward per step. Laminar states partial rollout "can converge at a slower speed" [L312]; StaleFlow plots reward against steps [L319]; APRIL calls off-policy reliance "an open question" [L316]. Pollux's goodput (throughput x statistical efficiency) is the template [L302].
- **Exact gap.** Wall-clock time to a fixed reward as a function of staleness, itself a function of rollout replica count.
- **Research question.** Does partial or async rollout reduce wall-clock time to a fixed validation reward by at least 20% over synchronous rollout, at 1, 2 and 4 rollout replicas, with the gain holding as staleness grows? "No" if the per-step convergence loss cancels the throughput gain at 4 replicas.
- **Cheapest decisive test.** 1 node, 1.5B-4B model, math RL task, verl/AReaL modes, measure time-to-reward.
- **Novelty threat.** Algorithm papers on staleness correction; RL frameworks' own ablations.
- **Scale risk.** High: small models converge differently.
- **Compute.** Readiness: blocked on compute. Ideal: 2 nodes. Lower: 1 node with 1.5B model (staleness range limited). Estimate: 200+ GPU-hours with seeds (heuristic). Access: unconfirmed.

## C6. Pipeline bubble filling on modern hardware and schedules

Seed D3 (SCALE). Lenses L-04, L-11.

- **Existing mechanism.** PipeFill fills pipeline bubbles with other jobs; its 8K-GPU claim is simulated from V100 calibration, and "1F1B additionally has some non-contiguous bubbles (which PipeFill does not fill)" [L304]. FreeRide evaluates on 4 GPUs and assumes stable bubble patterns [L321].
- **Exact gap.** Real H100-class bubble-filling gain under interleaved or zero-bubble schedules with straggler-induced irregular bubbles [L323].
- **Research question.** Can bubble filling recover at least 10% of GPU time on a PP=8 H100 job with an interleaved schedule, without slowing the main job by more than 2%, compared with no filling? "No" if remaining bubbles are too short or too fragmented.
- **Cheapest decisive test.** Profile bubble length distribution under modern schedules on one node; compute oracle fill gain before building.
- **Novelty threat.** FreeRide [L321]; zero-bubble scheduling itself removes the bubbles.
- **Scale risk.** Straggler bubbles need many nodes.
- **Compute.** Readiness: blocked on compute. Ideal: 2+ nodes. Lower: 1 node PP=8 (no straggler bubbles). Estimate: 30 GPU-hours for the oracle profile (heuristic). Access: unconfirmed.

## C7. What GPU utilization counters say under tensor-parallel decode

Seed E1 (SCALE + LIM). Lenses L-10, L-16.

- **Existing mechanism.** Autoscalers and dashboards read DCGM `GPU_UTIL` or `SM_ACTIVE`. Acme shows GPU_UTIL near 97-99% while SM activity is about 40% in training [L402]. The Hopper dissection paper measures one GPU at TP=1 and says TP changes GEMM shape and adds all-reduce [L412]. Communication is over 60% of TP4 decode time by Nsight [L417].
- **Exact gap.** How far each counter drifts from useful work at TP=2/4 under real arrivals, and whether a counter-driven autoscaler then makes wrong decisions.
- **Research question.** Does a scaling policy driven by DCGM GPU_UTIL or SM_ACTIVE at TP=2/4 decode misallocate replicas (scale out while TPOT is comm-bound) compared with a policy driven by tensor-pipe activity or step time, under replayed BurstGPT arrivals? "No" if all counters rank load identically to step time.
- **Cheapest decisive test.** TP=2 and 4, log DCGM fields at 100 ms with step times; offline replay of scaling decisions.
- **Novelty threat.** LLM-PowerTrace already logs these counters [L413]; vendor guidance names the gap [L419].
- **Scale risk.** Low once TP>=2.
- **Compute.** Readiness: blocked on compute (TP needs 2+ GPUs; Colab containers often block DCGM profiling). Local screening: none. Lower: TP=1 on Colab for the counter-vs-batch curve only. Estimate: 10-20 GPU-hours. Access: unconfirmed. **Could screen offline on the LLM-PowerTrace dataset if it has the needed fields.**

## C8. Power capping when chunked prefill mixes every step

Seed E2 (FW + LIM). Lenses L-17.

- **Existing mechanism.** Splitwise found decode nearly insensitive to a 50% power cap on pure-decode batches [L403]; POLCA names phase-aware knobs as future work [L407]; headroom of about 21% is reported [L408]. VoltanaLLM controls frequency only for disaggregated serving and says mixed batches make energy "difficult to control" [L415]. Chunked prefill now puts prefill tokens in most steps [L104].
- **Exact gap.** Decode TPOT sensitivity to power caps when steps mix prefill chunks, and whether a cap keyed to each step's prefill token budget recovers the headroom.
- **Research question.** Can a per-step power or clock setting keyed to the step's prefill token count cut energy per token by at least 10% versus the uncapped default, with p99 TPOT within 5%, compared with a static cap (POLCA style) and AGFT-style frequency tuning [L420], under chunked prefill and replayed arrivals? "No" if a static cap already gets within 3% of the per-step energy saving.
- **Cheapest decisive test.** One datacenter GPU, sweep static caps vs chunk budget, measure TPOT and J/token; compute an oracle per-step schedule.
- **Novelty threat.** AGFT [L420], VoltanaLLM [L415], GreenLLM (not opened).
- **Scale risk.** Single-GPU energy saving may not translate to cluster headroom (E3 seed).
- **Compute.** Readiness: blocked on a GPU where `nvidia-smi -pl` / clock locking is allowed (Colab normally forbids it). Local: none (Apple has no power cap API). Ideal: 1 H100. Lower: 1 A100 or L40S with root. Estimate: 15-30 GPU-hours. Access: unconfirmed; any rented root GPU works.

## C9. Concurrent cold starts of many models on a shared load path

Seed F1 (LIM + SCALE). Lenses L-10, L-06.

- **Existing mechanism.** Serverless LLM systems speed one model's scale-up: local checkpoint loading [L501], network multicast with O(1) host caching [L503], execute-while-load [L504]. BlitzScale says "we don't model the spine network" and measures one model at a time [L503].
- **Problem.** Active-set churn is 54-766 changes per hour [L512]; up to 17.7% of GPUs see sporadic cold invocations [L511]. Many models scale up together and share DRAM, PCIe, NICs.
- **Exact gap.** How per-model scale-up speedups degrade when K distinct models load concurrently, and whether load-path-aware ordering helps.
- **Research question.** Can load-path-aware admission of concurrent scale-ups keep p99 time-to-first-token for cold models within 1.5x of the single-load time at K=8 concurrent loads on one node, compared with FIFO concurrent loading in ServerlessLLM/BlitzScale style? "No" if FIFO already stays within 1.5x, or contention is under 20%.
- **Cheapest decisive test.** One node, 8 small models in host DRAM, launch K=1..8 loads together, measure load time per GPU vs PCIe/DRAM bandwidth.
- **Novelty threat.** WarmServe [L517] prewarming; λScale [L504].
- **Scale risk.** Network multicast part needs 2+ nodes.
- **Compute.** Readiness: blocked on compute for the decisive test (needs 4-8 GPUs on shared PCIe switches). Local: none. Lower: 2-4 GPUs on one host. Estimate: 10-20 GPU-hours. Access: unconfirmed.

## C10. Multi-LoRA at thousands of adapters across replicas

Seed F3 (SCALE + LIM). Lenses L-10, L-04.

- **Existing mechanism.** S-LoRA, Punica, dLoRA serve many adapters per base model with per-replica caches [L507] [L508] [L509]. LoRAServe places adapters across 4-12 servers with 5 real adapters expanded to 200 [L514]. vLLM RFC #12174 names per-replica cache thrashing at large adapter counts [L525].
- **Exact gap.** Affinity routing vs per-replica LRU at 10^3-10^4 adapters with drifting popularity.
- **Research question.** Can adapter-affinity routing raise SLO goodput by at least 15% over load-only routing with per-replica LRU at 2,000+ adapters on 4 replicas? "No" if hit rates converge because the adapter working set fits the caches.
- **Cheapest decisive test.** Simulate cache hit rates from a popularity trace; then 2-4 small replicas.
- **Novelty threat.** LoRAServe [L514]; production gateways with LoRA-aware routing (not yet searched).
- **Scale risk.** Needs a real adapter-popularity trace; none public found.
- **Compute.** Readiness: screening runnable locally (cache simulation). Decisive: 2-4 GPUs. Estimate: 10 GPU-hours. Access: unconfirmed.

---

## Seeds not carded

| Seed | Reason |
|---|---|
| A3 multi-LLM bandwidth contention under bursty traces | Folded into C1 as its arrival-pattern extension; JigSLO [L19] covers placement. |
| A4 partition configuration overhead | Minor engineering cost; no research question beyond measurement. |
| B1 PD ratio at cluster scale | Answered by Arrow, TokenScale, HeteroScale, FluidPD, Dynamo planner [L115] [L116] [L117] [L118] [L124]. |
| B4 attention-FFN disaggregation on a congested network | Needs 32+ GPUs to show [L114]; infeasible in the thesis timeline. |
| C-seed megakernel under served batch mix | Regime-aware switching exists [L218]; megakernel gain converges to baseline at high batch [L215]; engineering-heavy. |
| C-seed launch overhead characterization | Characterization only; weak mechanism. |
| C-seed cross-node TP overlap | MoE answered [L219]; dense TP partly answered by faster all-reduce [L221]; needs InfiniBand nodes. |
| C-seed green contexts vs TP comm kernels | Overlaps C1 and C2; kept as a variant of C1 if C1 survives. |
| D1 rollout/training split over time | BiDiRL answers it at 32 GPUs [L317]; remainder needs 128+ GPUs. |
| D4 RL cluster scheduling | RollMux on 656 real GPUs [L320]. |
| E3 correlated power swings across replicas | Needs 4-8 replicas with fast power telemetry; deferred behind C8, which tests the single-GPU core first. |
| E4 parked-model energy | Model Parking Tax [L416] already measures idle power by configuration. |
| F2 pooling density on real traces | Prism evaluates on real traces for memory ballooning [L512]; overlaps C1/A3. |
| F4 engine swap primitives vs research systems | Engineering benchmark, not a research question. |

---

# Pass 1

Full attack lines (all 10 attacks per card, with queries) are in `pass1/p1a.md`, `pass1/p1b.md` and `pass1/p1c.md`, copied below this section. Lead judgment:

| Card | Outcome | Deciding evidence |
|---|---|---|
| C1 | Narrows (Novelty, Relevance) | JigSLO v3 already predicts with each co-located instance as an independent bandwidth consumer, up to 4 instances per GPU, MAPE pooled across tenant counts [L19]. Alibaba's 155k-GPU trace says GPU sharing is rarely used and GenAI memory makes it infeasible [L607]. |
| C2 | Open (Simplicity, Oracle) | Two simple baselines: shard co-located work across the TP group like the model [L608], or gate best-effort work node-wide, which keeps TPOT within 2% in production [L20]. Novelty survives: no source measures per-rank skew. |
| C3 | Narrows (Novelty, Scoop) | llm-d measured topology-aware decode pairing on real RDMA (16 H200, mean TTFT 1.157 s to 0.33 s) and names live uplink load and RoCE congestion as open [L617]. Hybrid-attention KV fits cross-DC Ethernet at ~13% link use [L616]. |
| C4 | Survives; Simplicity, Scale, Oracle Open | Intra-GPU papers still compare against 1:1 splits [L651] [L652]. Moreh's 5-node run shows ratio choice moves throughput by single-digit percent [L653]. SGLang added live role switching [L654]. |
| C5 | **Kills** (Novelty) | Wall-clock time to fixed reward vs staleness already measured [L655] [L656]. |
| C6 | **Kills** (Oracle) | Interleaved PP=8 bubbles are 3.2-10.6% [L661]; filling past 68% of a bubble slows the main job over 2% and interleaving recovers 10-30% less [L660]. Ceiling about 7%, below the 10% target. |
| C7 | Kills the autoscaler question, Narrows | DCGM GPU_UTIL saturation and not autoscaling on it are documented [L665] [L666] [L667]. LLM-PowerTrace logs SM, tensor, DRAM and NVLink activity at TP 1/2/4 [L668]. |
| C8 | Narrows (Novelty, Simplicity) | Per-iteration DVFS in vLLM keyed to each iteration's load exists [L703]. Power caps barely engage in decode while a static clock lock recovers up to 32% of decode energy [L705]. |
| C9 | **Kills** (Simplicity, Relevance) | Concurrent cold-start slowdown on one 8-GPU node sits in CPU-side setup, not weight transfer [L706] [L710]; HydraServe handles network contention among concurrent cold starts [L513]. A load-path ordering mechanism targets the wrong bottleneck. |
| C10 | **Kills** (Adjacent work) | Adapter-affinity routing ships as the default in llm-d [L714] and the Gateway API Inference Extension [L712]. Residual blocked on a public adapter-popularity trace [L718]. |

## Reformulated cards for pass 2

### C1'. Correlated decode phases in multi-LLM bandwidth prediction

- **Question.** At 4 to 8 small-LLM decode tenants on one GPU under MPS or green contexts, does an independent-bandwidth-consumer predictor (JigSLO style [L19]) lose accuracy because co-located decode steps run in phase, and does a phase-correlation term restore TPOT prediction error below 10%? "No" if JigSLO-style error stays under 10% at 8 tenants.
- **Relevance risk.** Production rarely shares GPUs for GenAI [L607]; Aegaeon time-shares rather than co-runs [L6].
- **Compute.** Runnable on one GPU (Colab A100 or L4 with 0.5B-3B models); MPS in Colab unverified. About 20 GPU-hours (heuristic).

### C2'. Spatial harvesting on tensor-parallel ranks

- **Question.** With independent single-GPU best-effort jobs harvested per rank of a TP=4/8 online instance, does online step time track the max of per-rank slowdowns, and does cross-rank coordinated admission harvest at least 20% more best-effort throughput than Valve-style node-wide gating [L20] and TP-sharded co-runners [L608] at equal p99 TPOT? "No" if node-wide gating harvests within 20% of coordinated admission.
- **Compute.** Blocked: needs 4-8 GPUs on one node. 30-60 GPU-hours (heuristic).

### C3'. Live congestion signals for disaggregated decode selection

- **Question.** On real RDMA at 2:1 or worse uplink oversubscription, does adding live congestion signals (uplink load, congestion notifications) to decode selection cut p99 TTFT by at least 20% over llm-d's static topology scorer [L617]? "No" if the static scorer is within 20%, or if transfer adds under 5% to p99 TTFT.
- **Compute.** Blocked: 2+ RDMA nodes. High scoop risk: llm-d names it [L617].

### C4. (unchanged; see card above)

First test: best static xP+yD at TP=1 on 8 GPUs against PD multiplexing under BurstGPT replay.

### C7'. Does communication inflate fleet GPU activity numbers under TP?

- **Question.** Production studies report SM activity as fleet utilization [L402] [L607]. At TP=2/4 decode, how much of DCGM SM_ACTIVE, PIPE_TENSOR_ACTIVE and DRAM_ACTIVE is NCCL communication time rather than model work, and does correcting for it change a fleet-level utilization conclusion by more than 10 points? "No" if the counters track model work within 10 points at TP=4.
- **Compute.** Zero-compute screen on LLM-PowerTrace if its TP sweep has per-GPU counters and NVLink activity [L668]; decisive test 2-4 GPUs with Nsight alongside DCGM.

### C8'. Per-step clock vs the best static clock lock under chunked prefill

- **Question.** Under chunked prefill on a datacenter GPU, does a per-step SM clock keyed to the step's prefill token count cut energy per token by at least 3 points more than the best static SM clock lock [L705], with p99 TPOT within 5%, at matched offered load? "No" if the static-lock sweep gets within 3 points. QUICKTOPIA [L703] is the per-step baseline to compare, not the gap.
- **Compute.** Blocked on a GPU with clock-lock permission (Colab forbids it). One rented H100 or A100 with root, 15-30 GPU-hours (heuristic).


---

# Pass 2

Panel: Claude Fable 5.1, GPT-6.1 Sol (Codex), Claude Opus 5.5 at medium effort, all confirmed by the host. Grok 4.7 failed on a usage limit and ran without a fallback, so no xAI-family reviewer took part. Each reviewer ran its own searches. I opened every source used below myself (ledger L801-L825). Two reviewer claims did not survive my check: GPT's quote from the Exclusive Batching paper was not on the page, and DPSM (Fable) returned HTTP 403, so neither is cited.

## Merged rejections

| Card | Strongest rejection | Raised by | Answer | Outcome |
|---|---|---|---|---|
| C8' | Iteration-level clock control under P, D and mixed chunked-prefill iterations already beats a swept fixed clock lock by 1.11-2.40x in energy savings [L801]; a static-lock A/B also exists on B200 [L823]. | Opus, Fable (independent) | None. Residual "per-workload best static lock" is a footnote to [L801]. | **KILL** (Novelty) |
| C7' | Fleets that care already measure tensor-pipe activity (OFU), which excludes communication [L818]; NCCL polling blocks are known to stay SM-resident [L819] [L811]; at small messages NCCL occupies a few of 132 SMs [L802], bounding inflation to a few points. | Opus (Oracle), Fable (Relevance) | Fable's own bound (about 15 points) disagrees with Opus's (about 4); both bound a number nobody acts on. | **KILL** (Relevance; Oracle uncertain) |
| C3' | In the only quantitative study, static topology dominates and dynamic congestion adds a small residual; the best simulated gap is 15.9% mean TTFT at 8:1 with 40% background, against a baseline without topology [L804]. The 20% p99 target over a static scorer is below the bound. llm-d tracks the direction [L817]. | Opus, Fable (independent); GPT narrows to validation | Only p99 under real ECMP collisions is unbounded, and that sits below the router. The remainder is a reproduction of [L804] on RDMA hardware we lack. | **KILL** (Oracle, simulated bound; Scoop) |
| C1' | JigSLO's independent predictor reaches 100% SLO attainment at every model count it tested [L807]; MIG isolates up to 7 tenants in hardware [L822]; kernel-alignment interference is already modeled [L824]; GPU sharing for GenAI is rare in production [L607]. | Opus (Simplicity/Oracle), Fable (Simplicity via MIG); GPT leaves Open | No measured error beyond four tenants exists to answer with; the oracle inside the shipped operating range is zero. | **KILL** (Simplicity, Oracle in the operating range). Reopen only if a measured curve shows JigSLO-style error above 15% at 5-8 tenants and MIG loses more than that in throughput. |
| C2' | Per-GPU admission under lockstep collectives exists for MoE EP bubbles [L803]; interference propagation from single-GPU jobs into multi-GPU jobs is modeled for training [L820]; node-wide gating keeps TPOT within 2% [L20]. | All three narrow; none rejects on novelty | Dense TP decode with independent per-rank jobs is untouched by [L803] [L820]. Skew is real: overlap alone widens cross-rank gaps up to 5.38x [L819]; in-engine BE co-location at TP=4 costs 1.47x per-token latency [L821]. Partial per-rank preemption risks deadlock [L825]. | **MEASURE-FIRST** (Simplicity, Oracle Open; compute-blocked) |
| C4 | A benchmark, not a mechanism; adaptive pools are strong (2x over best static [L815]); the tuned ratio has a closed form [L816]; plain replication may beat both [L814]; SGLang now switches roles at runtime [L812]; llm-d plans mixed layouts [L817]. | All three: "no rejection" on novelty | Every SM-split evaluation found compares against a fixed 1:1 pool [L805] [L813]; FluidPD tunes the pool but never runs an SM-split arm [L806]. | **MEASURE-FIRST**, reformulated as C4' below |

## C4'. Does intra-GPU splitting still win once the disaggregated pool is tuned?

- **Question.** At TP=1 with an 8B model, does an intra-GPU prefill/decode split (SGLang PD-Multiplexing or MuxWise style) deliver at least 10% more SLO goodput per GPU than (a) the best static xP:yD disaggregated pool chosen per trace, (b) an adaptive pool (Dynamo Planner or FluidPD style), and (c) plain replicas with chunked prefill, under BurstGPT and ServeGen arrivals? "No" if any of the three comes within 10% on both traces.
- **Why the narrowing.** MuxWise attributes its win over fixed 1:1 to two sources, a larger KV pool and removed static idleness [L805]. Ratio tuning attacks only the second. The study separates them, which turns a benchmark into an explanation.
- **Key observation for cost.** At TP=1, an SM-split pool of 8 GPUs is 8 independent instances behind a router, so its per-GPU goodput can be measured on one GPU. The disaggregated side can be bounded from single-GPU prefill-only and decode-only profiles with the closed-form ratio [L816]. That gives a one-GPU oracle screen before any 8-GPU run.
- **Compute.** Screening: one H100 or A100 80 GB with a driver and CUDA version that support green contexts (Colab availability unverified). Decisive: one 8-GPU node. Estimates below are heuristics.

---

# Pass 1 attack records (verbatim from sweeps)

## Pass 1 kill-search: p1a (C1, C2, C3)

All sources fetched 2026-12-02. New rows are L601-L618 in `p1a.tsv`. Existing ledger rows are cited by their ids.

### C1. Interference prediction error past two LLM tenants on one GPU

JigSLO, re-read (L19, now arXiv v3, 17 Nov 2026, Samsung SDS). The ledger row is out of date on the main point:

- The predictor is not pairwise. "The predictor takes a co-location, a set of instances sharing a GPU, and returns each instance's per-step latency under it." It treats each interferer as an independent on-off bandwidth consumer and averages over every subset S of active interferers. When the bandwidth shares of the target and the active interferers sum to more than 1, it splits bandwidth in proportion to SM allocation. This is the "summed memory-bandwidth demand" predictor that C1 proposes.
- Tenants per GPU: placement enumerates "SM allocation (20–100%) over up to four instances per candidate". End-to-end runs put 2-3 models (Llama-3.1-8B, Qwen3-32B, Llama-3.1-70B; prefill and decode as separate instances) on 4 GPUs under MPS, on 2 nodes x 8 H100. The paper reports no per-GPU tenant count and no error broken down by tenant count. "Each contended entry aggregates errors across the evaluated co-location configurations involving the target." Contended MAPE is 11.04-14.79%.
- Its ablation gives the contention-aware predictor 1.13x SLO attainment over the contention-oblivious variant (L19).

1. Novelty: **Kills** for the proposed mechanism, which JigSLO v3 already ships as a set-based summed-bandwidth model under MPS [L19]. **Narrows** to the open part: the error curve at 4-8 tenants, which neither JigSLO nor Roomie reports. Roomie composes pairwise terms for N DNN models [L601].
2. Adjacent work: **Open.** The GPU neighbors stop at 4 non-LLM co-runners [L602] or 2 workloads [L603]. GPCPlace adds a crossbar-port contention term that a bandwidth-only model misses [L603]. Multi-core CPU co-runner contention models were not searched. Next action: search shared-bandwidth contention models from the CPU and HPC literature.
3. Combination: **Narrows.** The only new constraint is that decode tenants run synchronized step loops, which may break JigSLO's independence assumption ("Treating interferers as independent") [L19]. Smaller question: does correlated duty cycle make the independent on-off model underpredict at N≥4?
4. Simplicity: **Open.** The simple baseline is JigSLO's analytic predictor itself (standalone profiles only) [L19], and its error at N>4 is unmeasured. Dynamo ships 2-per-GPU MPS fractions with no predictor [L604].
5. Scale: **Open.** No public number for 4-8 LLM tenants. JigSLO caps candidates at 4 instances [L19]. Parallax reaches 6 tasks but not with LLMs [L18].
6. Oracle: **Open.** The only bound is JigSLO's 1.13x SLO attainment from adding contention awareness at ≤4 instances [L19]. A better predictor gets some fraction of that, so the margin may be small.
7. Correctness: **Survives.** This is a prediction problem, not data movement.
8. Feasibility: **Open** (resource). One GPU with MPS. Colab MPS support is unverified.
9. Relevance: **Narrows.** In Alibaba's 155k-GPU fleet, GPU sharing is rarely used and GenAI memory makes single-GPU sharing infeasible. Fractional GPUs are almost all CV/rec [L607]. Shipping stacks stop at 2 LLMs per GPU [L604] [L605] [L606]. Aegaeon's 7-per-GPU packing is time-sharing, not spatial [L6]. The 4-8-tenant regime is real only for small models (≤3B).
10. Scoop: **High.** JigSLO v3 is 2 weeks old and the natural next step is a per-N error breakdown. Upstream risk is low: the SGLang same-GPU-replica RFC targets 2 replicas and closed as inactive [L606].

Queries run:
- `LLM interference prediction multiple tenants per GPU MPS green contexts 2026 arXiv more than two co-located models`
- `memory bandwidth contention model co-located LLM instances N-way interference prediction error versus number of co-runners GPU`
- `MIG vs MPS multi-LLM serving 4 7 models one GPU latency slowdown characterization 2025`
- `"multi-LLM" spatial sharing GPU 2026 bandwidth contention co-location predictor "three or more" OR "more than two" models per GPU`
- `dense packing many small LLMs single GPU MPS interference decode TPOT degradation number of colocated models measurement`
- `vLLM OR SGLang green context multi-model co-location RFC issue 2026 MPS multiple models same GPU` (github.com)
- Full text of JigSLO v3 PDF, grepped for colocation count, predictor form and MAPE

**Verdict: NARROW** to: "At 4-8 small-LLM decode tenants under MPS or green contexts, does JigSLO's independent on-off bandwidth predictor lose accuracy because synchronized decode steps correlate memory phases, and does a correlation term fix it?" This is weak. It is a characterization plus a correction term on a 2-week-old system, and the regime is rare in production [L607].

### C2. Cross-rank straggling when best-effort work shares a tensor-parallel instance

1. Novelty: **Survives.** No source measures online TP step-time inflation from independent per-rank best-effort interference, or proposes cross-rank coordinated admission. AdMix assumes symmetry [L21]. ConServe co-serves offline requests inside the same TP model and syncs ranks with `ncclBroadcast` at layer safepoints, so its co-located work is symmetric [L14]. Nitsum [L609] and CoLLM [L610] co-locate on multi-GPU replicas with no skew analysis.
2. Adjacent work: **Narrows.** The coordination primitive exists. Valve gates offline kernels node-wide ("issues channel-disable commands for all offline workloads on the node") and admits multi-GPU offline jobs only on cross-card alignment ≥0.95 [L20]. Training straggler work covers lockstep slowdown [L323].
3. Combination: **Survives.** The new coupling is single-GPU best-effort jobs that are independent per rank, sitting under a lockstep online all-reduce.
4. Simplicity: **Narrows.** Two simple baselines remove most of the problem. (a) Shard the co-runner with the TP group, which makes it symmetric by construction (LLM-Station [L608], ConServe [L14]). (b) Gate best-effort work whenever online work is live: Valve keeps TPOT within 2% and TTFT within 5% in production [L20]. What remains is spatial (concurrent) harvesting of independent per-GPU jobs that harvests more than gating does.
5. Scale: **Open.** No data at TP 4-8. Needs measurement.
6. Oracle: **Open.** The max-of-k inflation is unmeasured. Valve's "32% of instances show only partial overlap" suggests skew is real [L20].
7. Correctness: **Survives.** Coordination has a deadlock hazard: "Arbitrary preemption of a subset of workers can cause communication deadlocks" (ConServe [L14]).
8. Feasibility: **Open** (resource). Needs a 4-8 GPU node.
9. Relevance: **Narrows.** Valve shows production co-location on 8k GPUs [L20]. Alibaba ASI harvests idle capacity at job granularity instead, and rarely shares GPUs [L607].
10. Scoop: **Low.** No vLLM, SGLang or Dynamo issue on per-rank co-location skew was found.

Queries run:
- `tensor parallel LLM serving co-location best-effort harvesting straggler across ranks all-reduce interference coordinated`
- `gang-aware GPU sharing multi-GPU inference interference skew collective communication slowest rank MPS co-location 2026`
- `co-location interference multi-GPU LLM inference tensor parallel "per-GPU" skew slowest GPU decode step noisy neighbor measurement`
- `Valve online offline colocation production 8054 GPUs multi-GPU offline jobs stragglers misalignment arXiv 2604.07874`
- `2026 arXiv harvesting idle GPU cycles from tensor-parallel LLM inference instances fine-tuning co-location across multiple GPUs synchronized`
- `github issue vllm OR sglang tensor parallel straggler one rank slower co-located process MPS decode latency spikes` (github.com)
- Full text of ConServe ICML'26 PDF (TP safepoint) and LLM-Station ATC'25 PDF (TP co-execution)

**Verdict: OPEN, MEASURE-FIRST** on the narrowed question: "With spatial harvesting of independent single-GPU best-effort jobs per rank, does online TP step time track max-of-k per-rank slowdown at TP 4-8, and does cross-rank coordinated admission beat both Valve-style node-wide gating and TP-sharded co-runners in harvested throughput at equal TPOT?" Novelty survives. Simplicity and Scale are open, and compute is blocked.

### C3. KV transfer contention when disaggregated pools cross an oversubscribed fabric

1. Novelty: **Narrows.** llm-d measured network-aware decode selection on real RDMA. On 2 GKE A3 Ultra nodes (16 H200), topology-scored pairing cut mean TTFT from 1.157 s to 0.33 s ("a further 3.5× reduction") with a prototype scorer [L617]. Dynamo has an open PR for static KV-transfer-domain constraints [L618]. NetKV is still v1 and simulation-only [L120]. ARK is simulation-only [L612]. What remains is dynamic, congestion-aware selection, which llm-d names as open: "how to account for live uplink load and RoCE congestion that static labels do not capture" [L617].
2. Adjacent work: **Narrows.** Congestion awareness exists below the router. Mooncake TENT does telemetry-driven NIC-pair selection with EWMA latency prediction [L611]. ARK avoids ECMP spine collisions (up to 12.9% mean TTFT in simulation) [L612].
3. Combination: **Survives.** It couples the decode choice (KV memory, load, prefix) with live fabric state, which neither the router layer nor the transport layer does alone.
4. Simplicity: **Narrows.** Static topology scoring already captures a large measured gain [L617]. NVIDIA's study finds provisioned bandwidth sufficient [L119]. The open question is how much dynamic signals add over static topology at ≥2:1 oversubscription. That gain is unmeasured.
5. Scale: **Narrows.** Contention is severe on thin links. On cross-DC Ethernet, KV transfer P50 is 248 ms and P99 is 18,883 ms [L614]. But Moonshot's next-generation hybrid model uses only ~13 Gbps of ~100 Gbps cross-DC [L616], and intra-DC RDMA is rarely the limit [L119]. The effect may shrink as KV size shrinks.
6. Oracle: **Open.** The closest bound is ARK's simulated ≤12.9% mean TTFT from fixing routing collisions [L612], which is below C3's 20% p99 target. That bound is from simulation and for path choice, not decode choice.
7. Correctness: **Narrows.** The hard part is scheduling under stale signals, not moving bytes. Transports already handle multi-NIC pooling [L611].
8. Feasibility: **Open** (resource). llm-d's 2-node A3 Ultra setup shows the lower configuration is rentable [L617]. True multi-tier incast still needs 4+ nodes.
9. Relevance: **Survives.** Queueing plus KV transfer make up 77-98% of P95 TTFT on a 2P2D A100 cluster [L615]. Production systems name the problem [L617] [L612].
10. Scoop: **High.** The Google llm-d team names the dynamic version as the next question [L617]. Dynamo is converging on static domains [L618]. NetKV names real-cluster validation as its next step [L120].

Queries run:
- `KV cache transfer prefill decode disaggregation network congestion measured real cluster RDMA oversubscription TTFT 2026`
- `Mooncake transfer engine KVCache transfer bandwidth contention network congestion production Kimi measurement`
- `llm-d prefill decode disaggregation NIXL network benchmark KV transfer latency RoCE InfiniBand results`
- `production prefill-decode disaggregation KV transfer tail latency cross-rack network congestion incident measured 2025 2026 engineering blog`
- `llm-d OR dynamo topology-aware network-aware prefill decode pairing scheduler KV transfer cost scorer issue proposal` (github.com, llm-d.ai, docs.nvidia.com)
- Mooncake IETF 126 slides (full text), PrfaaS v2 HTML, NetKV abstract version history

**Verdict: NARROW** to: "On real RDMA at ≥2:1 uplink oversubscription, does adding live congestion signals (uplink load, CNPs) to decode selection cut p99 TTFT by ≥20% over llm-d's static topology scorer?" Scoop risk is high, and the effect may shrink with smaller-KV models [L616].

## Pass 1 kill-search: p1b (C4, C5, C6, C7)

Sources: new rows L651-L668 in `p1b.tsv`; existing ledger rows cited by id.

### C4. Intra-GPU prefill/decode splitting vs a ratio-tuned disaggregated pool behind a router

1. Novelty: Survives. Every intra-GPU split paper I opened compares against a fixed-ratio pool on one node: MuxWise (ASPLOS '26) uses fixed 1:1 SGLang-PD at TP4 per instance [L651]; ConfluxServe sweeps P/D splits but on 4-8 H100s only 1:1 is feasible, and it runs one instance with no router [L652]; Nexus reports one vLLM-P/D comparison [L110]. None uses an adaptive xP+yD pool behind a router. [L651] [L652] [L110]
2. Adjacent work: Survives. Ratio adaptation exists for disaggregated pools (Dynamo Planner [L124], SGLang live role switching [L654]), and Moreh measures ratio sensitivity across 5 nodes [L653]. None puts an intra-GPU split on the other side of the comparison. [L124] [L654] [L653]
3. Combination: Survives. A new coupling appears only at pool scale: a router chooses between instances that have elastic internal SM splits and a pool whose ratio adapts between instances. The two control loops can work against each other. Argument only, no source.
4. Simplicity: Open. The simple baseline is a static xP+yD tuned offline per workload. Moreh shows the ratio choice changes throughput by only about 3% between 2P3D and 1P4D on 1K/8K [L653], so a tuned static pool may already close most of the gap. No published number pits it against SM splitting. Next action is the cheapest decisive test.
5. Scale: Open. At 8 GPUs a TP-matched pool has few feasible ratios; ConfluxServe ends at 1:1 [L652]. The card's own scale risk stands. The test needs 16+ GPUs, or TP=1 instances of a small model, so that 8 GPUs allow 1:7 through 7:1.
6. Oracle: Open. Published gaps against fixed 1:1 are large (1.3-1.6x goodput [L651]), but against a tuned pool the margin is unknown. Moreh's ratio sensitivity is single-digit percent [L653], close to the 10% threshold.
7. Correctness: Survives. The hard part is joint control and KV placement, not only data movement. Weak; argument only.
8. Feasibility: Open (resource blocker). It needs 8-16 H100 or A100. A lower-resource option is 8 GPUs with TP=1 instances of an 8B model, giving fine ratio granularity.
9. Relevance: Survives. Production gateways tune xP+yD ratios (llm-d guide, Dynamo Planner [L124]), and SGLang adds live role switching because operators rebalance ratios [L654].
10. Scoop: Narrows. SGLang now has live P/D role switching (#28403, June 2026) [L654], and the LMSYS PD-mux post names integration with PD-disaggregation as future work [L123]. Someone running SGLang may soon compare the two. Contribution: the comparison methodology and the crossover regime, not a system.

Queries: "intra-GPU prefill decode SM partitioning compared against disaggregated serving with tuned prefill/decode ratio, multi-node cluster, router"; "MuxWise ... baselines ... prefill decode ratio"; "when does prefill-decode disaggregation beat colocation ... cluster scale with trace replay"; "SGLang PD multiplexing green context with router multiple instances github issue roadmap 2026". Opened: MuxWise html, ConfluxServe abs+html, Moreh report, SGLang #21703. MLSys 2026 "Pragmatic exploration of PD disaggregation" PDF fetch timed out (arXiv version is L119).

Verdict: SURVIVES, MEASURE-FIRST. Simplicity, Scale and Oracle are Open. First, measure the best static xP+yD at TP=1 on 8 GPUs against PD-mux under BurstGPT replay.

### C5. RL post-training speedups measured as wall-clock time to target reward

1. Novelty: Kills. Several sources already measure wall-clock or GPU-hours to a fixed reward for sync vs async across staleness bounds. A Berkeley CS262a report sweeps max staleness 1-8 on 8 H100 with Qwen3-1.7B/4B and reports time to reward (up to 2.59x) [L655]. PACE matches sync accuracy with 47.1% less GPU time [L656]. VCPO reports GPU-hours to matched accuracy [L657]. Async RLHF reports about 70% faster at matched accuracy [L658]. [L655] [L656] [L657] [L658]
2. Adjacent work: Kills. Pollux's goodput is this template [L302], and the RL papers above already apply it.
3. Combination: Narrows. Staleness × replica count is the only axis not covered. L655 fixes 4 train/4 gen GPUs and varies concurrency instead. The remaining question is whether the time-to-reward advantage changes with rollout replica count at fixed staleness.
4. Simplicity: Narrows. VCPO finds async "already achieves its full speedups at <10-steps off-policy" [L657]. A simple bounded-staleness setting (k≈2-8) gets most of the benefit.
5. Scale: Open. All sources use 1 node, 1.5B-8B. Multi-node results are not in what I opened.
6. Oracle: Survives. Reported gains of 1.4-2.6x exceed the 20% threshold [L655] [L657].
7. Correctness: Survives (not the crux). This is a measurement question.
8. Feasibility: Open (resource blocker, 200+ GPU-hours with seeds).
9. Relevance: Survives. Async RL is in active use [L310] [L312].
10. Scoop: Kills under Novelty already; more 2026 staleness-control papers (PACE, D-ARL [L659]) keep appearing.

Queries: "asynchronous RL for LLM reasoning wall-clock time to reach target accuracy versus synchronous training, staleness ablation, number of rollout GPUs". Opened: Berkeley report PDF (pages 1-6), PACE abs, VCPO README, D-ARL PMLR page, Async RLHF html.

Verdict: KILL. Published work already fills the metric gap. The only remaining piece (replica-count scaling of time-to-reward) is thin, and two attacks Narrow. Do not rewrite unless a multi-node angle appears.

### C6. Pipeline bubble filling on modern hardware and schedules

1. Novelty: Survives (narrowly). PipeFill is V100 with a simulated interleaved schedule [L660]. FreeRide uses 4 GPUs [L321], and Thunder uses 4 A100 [L664]. No real-Hopper filling under interleaved or ZB schedules appears in my search. BubbleTea fills EP bubbles in serving, which is a different problem [L322].
2. Adjacent work: Narrows. Thunder fills PP bubbles with inference and finds the PP case "relatively marginal" [L664]. Generic opportunistic colocation already exists.
3. Combination: Survives. Interleaved and ZB schedules fragment bubbles into short non-contiguous gaps, a constraint PipeFill does not fill [L304] [L660]. Real, but it points toward smaller gains.
4. Simplicity: Narrows. The simple baseline is to switch the schedule (ZB-V or ZB-2p), which removes most bubbles: ZB-2p reaches 0.1-4.3% at PP=8 [L661]. torchtitan ships interleaved ZB [L663].
5. Scale: Narrows. Large bubbles appear only at low microbatch count (strong scaling across thousands of GPUs) [L660], or with heterogeneous hybrid models (53.8% max bubble on 4 H800 under 1F1B [L662]). Neither is reachable on one node with a dense model.
6. Oracle: Kills (for the stated RQ). At PP=8 with interleaved 1F1B the bubble is 3.2-10.6% of time (m=24-64, profiled A100) [L661]. PipeFill fills only about 68% of a bubble before main-job overhead exceeds 2%, and interleaving recovers 10-30% less [L660]. The ceiling is about 0.68 × 10.6% ≈ 7% at best, below the 10% threshold.
7. Correctness: Survives. Memory and timing isolation are hard, but PipeFill solves them.
8. Feasibility: Open (resource blocker); the meaningful regime needs many nodes.
9. Relevance: Narrows. Production uses interleaved or ZB schedules [L663], which shrink the target.
10. Scoop: Survives. Megatron and torchtitan issues show schedule work, not bubble filling [L663].

Queries: "filling pipeline parallel bubbles with other work on H100 GPUs, interleaved 1F1B or zero bubble schedule, measured bubble durations"; "measured pipeline bubble ratio on H100 cluster with interleaved 1F1B and zero bubble ZB-V schedule"; "co-locating inference or fine-tuning jobs in training pipeline bubbles 2025 2026 ... H100 or H800"; "pipeline bubble filling torchtitan Megatron-LM github issue". Opened: PipeFill MLSys PDF (text extracted), ZB html and abs, OctoPipe html, torchtitan #773, Thunder html.

Verdict: KILL for PP=8 dense training under modern schedules (Oracle). A possible NARROW to "bubble filling for heterogeneous or hybrid models where OctoPipe-style scheduling leaves large bubbles" would be a new card. It is weak because OctoPipe already attacks those bubbles directly.

### C7. What GPU utilization counters say under tensor-parallel decode

1. Novelty: Narrows. Mannepalli already answers the GPU_UTIL half. Mannepalli measures GPU_UTIL saturating (88.6% to 99.2%) while the queue grows from 0 to 86, and argues for queue and KV signals, but only at TP=1 on 2 A100. It explicitly did not evaluate SM_ACTIVE or DRAM_ACTIVE [L665]. The Hopper dissection is TP=1 [L412]. Remaining: profiling counters (SM_ACTIVE, PIPE_TENSOR_ACTIVE, DRAM_ACTIVE) vs step time at TP=2/4.
2. Adjacent work: Narrows. DCGM docs already say SM activity "does not necessarily mean a warp is actively computing" and advise correlating with throughput [L419]. NVIDIA documents the counter semantics.
3. Combination: Survives. TP adds all-reduce time that counts as SM-active (NCCL kernels) but not tensor-active. That coupling is specific to TP and not measured in what I opened. [L417]
4. Simplicity: Kills (autoscaler framing). AWS EKS, llm-d and Mannepalli all say to autoscale on queue depth, KV occupancy or TTFT, not GPU counters [L666] [L667] [L665]. The simple baseline is the documented default, so "counter-driven autoscaler misallocates" fights a configuration that guidance already rejects.
5. Scale: Survives. The effect should grow with TP degree [L417].
6. Oracle: Open. Unknown whether profiling counters misrank load at TP≥2. An offline screen on LLM-PowerTrace H100/H200 TP2/4 runs could bound it at no compute cost [L668].
7. Correctness: Survives (measurement).
8. Feasibility: Survives for the offline screen. LLM-PowerTrace records SM, tensor-core and DRAM activity plus NVLink at 100 ms on H100/H200 at TP 1/2/4, with BurstGPT replay on H200 and request timelines [L668]. Caveats: no counters in the concurrency sweep, and per-step times are not confirmed (per-request only).
9. Relevance: Kills (autoscaler framing). Production stacks (llm-d, EKS) do not scale on GPU counters [L666] [L667]. Counters remain relevant for fleet-efficiency dashboards and chargeback, which is a weaker motive.
10. Scoop: Survives. I found no vLLM, Dynamo or llm-d work on profiling counters under TP.

Queries: "autoscaling LLM inference on GPU utilization metric DCGM_FI_DEV_GPU_UTIL is misleading, KEDA HPA ..."; "DCGM SM_ACTIVE tensor pipe activity versus throughput under tensor parallelism LLM inference ...". Opened: Mannepalli JAIGS, AWS EKS docs, llm-d autoscaling docs, LLM-PowerTrace html (first 100K chars, plus targeted questions). GKE best-practices page redirected and was not read.

Verdict: KILL the autoscaler question. NARROW to "Do DCGM profiling counters (SM_ACTIVE, PIPE_TENSOR_ACTIVE, DRAM_ACTIVE) track decode step time at TP=2/4, or does NCCL time inflate them?" This is a characterization question with weak relevance. The next action is a zero-compute check: download the LLM-PowerTrace H100/H200 TP sweep and test whether the counter fields and per-request timings exist.

## Pass 1, p1c: C8, C9, C10

### C8. Power capping when chunked prefill mixes every step

1. Novelty: Narrows. QUICKTOPIA (CCGrid 2026) already sets the GPU clock every iteration in vLLM continuous batching, keyed to that iteration's compute load across mixed prefill and decode requests, with a TBT-SLO variant [L703]. VoltanaLLM's EcoFreq is also per iteration (v3 page: "performs iteration-level GPU frequency adjustment for both prefill and decode instances"), but for disaggregated serving [L415]. GreenLLM separates phase controllers [L701]; throttLL'eM is admission-triggered and skips prefill [L702]. What is left: chunked prefill made explicit, a datacenter GPU, p99 TPOT, and the best static setting as the baseline.
2. Adjacent work: Narrows. The primitive is already in LLM serving: NVML locked clocks switch in under 3 ms per VoltanaLLM [L415]. A per-step controller is engineering on top of an existing primitive.
3. Combination: Narrows. Chunked prefill breaks phase-separated controllers [L701] [L704], but QUICKTOPIA handles mixed iterations directly [L703]. The only new constraint is the chunk budget as a known per-step input, which a scheduler-side controller already sees.
4. Simplicity: Open. Power caps are the wrong knob: they barely engage in decode, and a static SM clock lock recovers up to 32% of decode energy at minimal throughput loss [L705]. No source compares per-step control with the best static clock lock under chunked prefill. QUICKTOPIA compares only with default vLLM and throttLL'eM [L703]. Next action: run the static-lock sweep first.
5. Scale: Open. Chunked prefill flattens the power ramp but barely changes energy per token [L414]. Translation to cluster headroom stays untested (E3 seed).
6. Oracle: Open. In a mixed step, the whole step runs at one clock. Prefill loses throughput almost linearly with frequency, while decode holds to about 0.57x nominal [L704]. So per-step gain is bounded by how many steps are prefill-light. Next action: compute the oracle per-step schedule from a sweep.
7. Correctness: Survives. This is a control problem, not a data-movement problem.
8. Feasibility: Open. It needs a root GPU with clock locking. Colab and Apple cannot do it. The lower-resource option is any rented A100 or L40S with root.
9. Relevance: Survives. Production demand-response power caps are a live problem, as shown by PowerSlider from Microsoft Azure Research [L704]. Chunked prefill is the default [L104].
10. Scoop risk: High. Three 2025-2026 papers (QUICKTOPIA, VoltanaLLM v3, PowerSlider) converge on per-iteration or per-stage frequency control [L703] [L415] [L704].

Queries run: GreenLLM arXiv 2508.16449 (opened); "throttLL'eM GPU frequency LLM inference iteration-level power"; "per-iteration GPU frequency scaling chunked prefill mixed batch energy LLM serving 2025 arXiv" (extended); "vLLM OR SGLang GitHub issue GPU frequency DVFS power cap energy per token RFC"; "static GPU power cap vs dynamic frequency LLM inference energy per token chunked prefill sweep 2026". I opened throttLL'eM v2, the QUICKTOPIA PDF, the PowerSlider PDF, Illusion of Power Capping v2 and VoltanaLLM v3. No vLLM or SGLang issue on DVFS turned up.

Verdict: NARROW. Under chunked prefill on a datacenter GPU, does a per-step SM clock keyed to the step's prefill token count beat the best static SM clock lock by at least 3 points of energy per token, with p99 TPOT within 5%? This is MEASURE-FIRST. Kill it if the static-lock sweep gets within 3 points [L705].

### C9. Concurrent cold starts of many models on a shared load path

1. Novelty: Narrows. HydraServe models network-bandwidth interference among concurrent cold-start workers on one server, sharing bandwidth B/(N+1). It admits a new worker only if the SLO check passes for every existing worker. It explicitly does "not take PCIe contention into account" [L513] (Section 4.2 read this pass). C2CServe schedules shared-link contention for cold starts on MIG [L518]. ModelExpress coalesces identical concurrent downloads [L707]. What is left: distinct models on one node, with PCIe and host-DRAM paths.
2. Adjacent work: Open. Bulk-transfer admission and SRPT-style ordering are standard in storage QoS and HPC I/O scheduling. I opened no fetched source for that this pass. Next action: search HPC burst-buffer and I/O admission scheduling.
3. Combination: Narrows. The only new coupling is execute-while-load [L504]. Partial loads change which ordering minimizes TTFT. Without it, the work is SRPT applied to loads.
4. Simplicity: Open. The simple baselines are:
   - Read the model into host memory once and copy it to each GPU [L706].
   - Coalesce downloads [L707].
   - Fix the network path [L708].

   Each GPU's host copy is confined to its own PCIe path [L711]. So distinct loads to distinct GPUs share only host DRAM and switches, and FIFO may already be near optimal.
5. Scale: Narrows, leaning Kills. With 1 to 8 concurrent cold starts on one 8xH20 node, latency grows mainly in process setup (imports, CUDA context), not weight transfer [L706]. vLLM startup is predominantly CPU-bound [L710]. The card's own kill condition (contention under 20% on the load path) looks likely but is unmeasured.
6. Oracle: Open. The bound is total bytes over aggregate host-to-GPU bandwidth. With independent per-GPU PCIe [L711], FIFO may equal the oracle. Next action: run K=1..8 distinct-model loads with PCIe and DRAM counters.
7. Correctness: Narrows. Only byte movement and its ordering remain. The transports (Run:ai streamer, NIXL, GDS) already exist [L707]. Ordering is the only research content.
8. Feasibility: Open. It needs a 4 to 8 GPU node on shared PCIe switches. Lower-resource option: 2 to 4 GPUs on one host.
9. Relevance: Narrows. Concurrent-load contention shows up in production at the network-egress level [L708], and with 8 TiB of identical pulls [L707]. Both cases are same-model and are solved by coalescing or path configuration, not by load scheduling.
10. Scoop risk: Medium. Active 2026 cold-start work targets setup sharing and prewarming (Cairn [L709], InstantInfer [L706], WarmServe [L517]) and contention-aware placement (C2CServe [L518], HydraServe [L513]).

Queries run: "concurrent model loading contention PCIe host memory bandwidth multiple LLMs cold start simultaneous scale-up measurement" (extended); "NVIDIA Dynamo ModelExpress model weight streaming GPU-to-GPU NIXL concurrent loads"; "Run:ai Model Streamer benchmark concurrency multiple models loading storage throughput" (single-model results only, none opened as rows); "serverless LLM scheduling concurrent cold starts multiple models bandwidth contention placement cold start 2026 arXiv loading interference" (extended); "llm-d OR KServe LocalModelCache concurrent model download node bandwidth scale-up many models GitHub issue". I found no llm-d issue. KServe's throttling note is in a Google Doc I did not open.

Verdict: NARROW, leaning KILL. On one 8-GPU node, do K=8 concurrent cold starts of distinct models lose more than 20% versus solo loads in the weight-transfer phase specifically, as opposed to CPU-bound engine setup? This is MEASURE-FIRST. Prior evidence [L706] [L710] says the loss is in setup, which would make load-path-aware ordering the wrong mechanism.

### C10. Multi-LoRA at thousands of adapters across replicas

1. Novelty: Kills for the stated question. Adapter-affinity routing is shipped production practice, so "affinity vs load-only" compares against a strawman:
   - llm-d `lora-affinity-scorer`: 1.0 if active, 0.8 if a free slot, else 0, combined with queue, KV and prefix scorers [L714] [L715].
   - The GAIE endpoint picker [L712] [L713].
   - Dynamo adapter-aware KV routing [L716].
   - Serverless locality-plus-contention routing [L721].
   - Distributed placement at up to 1280 adapters [L719] and LoRAServe placement and routing on production traces [L514].
2. Adjacent work: Open. Bounded-load consistent hashing and CDN cache-affinity load balancing are the likely ports. I opened no source this pass. Next action: fetch a bounded-load consistent hashing source.
3. Combination: Narrows. One coupling is new. The production signal covers only GPU-resident adapters (`max_lora` slots, running and waiting) [L713] [L714], so the router cannot see host-memory adapter caches. At 2,000+ adapters that blind spot is the open part.
4. Simplicity: Open. The strong simple baseline is the shipped llm-d scorer, or bounded-load hashing of adapters to replicas. Neither has been measured at 10^3+ adapters.
5. Scale: Open. Among 47 systems that state their scale, the median main experiment uses 20 adapters, and ten report a run with 1,000 or more [L718]. L719 reaches 1280 adapters, but with uniform popularity.
6. Oracle: Open. Cache-hit simulation on a Zipf trace with drift can run locally.
7. Correctness: Survives. This is caching and routing, not a consistency problem.
8. Feasibility: Open. No public LLM trace carries adapter IDs [L718]. A real popularity trace, the card's scale risk, is unavailable, so the decisive test rests on synthetic skew.
9. Relevance: Survives. Production gateways ship the scorer and GAIE runs nightly multi-LoRA benchmarks (issue #2552, read only for context), so the problem is real [L714] [L712].
10. Scoop risk: High. The llm-d scorer was last changed 2026-10-30 [L714]. LoRAServe [L514], InfiniLoRA [L516] and the 2026 placement work [L719] are active.

Queries run: "Gateway API Inference Extension LoRA affinity scorer endpoint picker adapter routing"; "AIBrix LoRA dynamic loading routing adapter-aware high density LoRA" (the AIBrix paper gives no LoRA routing numbers [L717]); "multi-LoRA serving cluster adapter placement routing thousands of adapters production trace popularity skew 2026 arXiv" (extended); "llm-d LoRA adapter affinity scheduler cache thrashing many adapters issue". I ran `gh search issues` on kubernetes-sigs/gateway-api-inference-extension for "lora" and found no thrashing or scale issue. The llm-d-inference-scheduler repository was not searchable. `gh api search/code` for LoRA affinity found the llm-d-router scorer.

Verdict: KILL the stated question, since affinity routing is the production default [L714]. A weak residual remains: at 2,000+ adapters with Zipf drift, does a scorer that sees host-memory adapter caches beat the shipped GPU-slot-only scorer by at least 15% goodput? It is OPEN, blocked on a real popularity trace [L718]. Screen it by local simulation before any GPU run.

