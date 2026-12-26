# R09 candidates

Generated 2026-12-02 from the fourteen frontier sweeps (`frontier/A.md` to `frontier/N.md`). Each card names the seeds it came from. Lenses are from constraints.md. Pass 1 and pass 2 outcomes are appended under each card.

Common compute context: local is a 16 GB MacBook Air M5 and one Colab CUDA GPU. Multi-GPU access is unconfirmed. "Runnable now" below means runnable on that hardware.

## Seeds not carried into cards

| Seed | Why not carried |
|---|---|
| A1 fairness with shared prefixes | Partial threat PrefixShield [L124]; narrow scheduling-credit question, low thesis fit. Kept as a fallback. |
| A2 adaptive chunk budget | Core future work done [L108] [L120] [L121]. |
| A4, A5 preemption cost, queueing-theory schedulers | Not followed up by the sweep; A4 overlaps R03/E02. |
| B3 coordination-plane overhead | One workshop paper; needs 4+ RDMA nodes. |
| B4, B5 dynamic P/D ratio, network break-even | Sweep found them largely answered [L219] [L220] [L221] [L231] [L232]. |
| Quant C1 format crossover by batch | A benchmark sweep with vendor PRs moving fast [L319]; no mechanism. |
| Quant C3 quantized-KV drift across turns | Accuracy question, not systems; kept as a lab measurement. |
| Quant C4 low-bit KV under P/D | No follow-up search; weakest quant seed. |
| D3 POD-Attention on Hopper/Blackwell | Engineering port of named future work. |
| D4 low-bit GEMM crossover | Not followed up; benchmark. |
| E1, E3, E4, E5 MoE AFD balance, offload cost model, grouping, AFD vs EP | Need 16+ GPUs (E1, E5) or are narrow ports (E3, E4). |
| F1 to F4 parallelism and comms | Need 2+ IB nodes or NVL72 for the decisive claim. |
| G2 to G5 heterogeneous routing, autoscaling, multi-LoRA, spot | G3 mostly answered by TokenScale [L727]; G2 partly by NexusSched [L721]; G4 and G5 not followed up. |
| H3, H4, H5 agent scheduling realism, metastable traps, pinning | H3 needs an unreleased trace [L814]; H4 and H5 folded into C2. |
| I2, I4, I5 rollout staleness, rollout spec decode, parallel sampling | I2 and I4 largely answered [L920] [L919] [L923] [L924]; I5 not followed up. |
| J2, J3, J4 power oversubscription, fleet energy per token, agent-state energy | J2 needs rack power data; J3 is mostly simulation; J4 folded into C2. |
| K2, K4, K5 dLLM at TP, DiT across nodes, omni scheduling | K4 needs 2 nodes; K2 and K5 lower priority. K3 kept as C13. |
| L1, L2, L4, L5 hybrid CPU MoE, Grace attention, flash offload, ROCm | Need GH200/AMX or are engineering gaps. |
| L3 Apple step budget past batch 1 | Our own E00 and E07 already measure this on vllm-metal; a lab follow-up, not a public gap. |
| M2, M4, M5 cross-hardware drift, inference SDC, RL mismatch | M4 duplicates R06 C3''; M5 folds into C7; M2 had one search. |
| N2 to N5 sparse attention under TP, KV compression with longer output, offload contention, DSA indexer | N3 folds into C3; N2 and N4 kept as fallbacks; N5 weak. |

---

## C1. Keeping in-flight KV through a prefill or decode instance failure in disaggregated serving

- **Seeds:** B1, M3. Two sweeps reached it independently.
- **Lens:** L-14 fault tolerance, L-03 preemption and recovery, L-06 resource disaggregation.
- **Existing mechanism:** In P/D disaggregation, a request's KV is built on a prefill instance and moved to a decode instance [L201]. On failure, production stacks abort and restart [L228], or migrate keeping only tokens so KV is recomputed [L1324]. Wide-EP elastic recovery fails in-flight requests and asks clients to retry [L1322]. Huawei's production MaaS accepts KV loss [L1323]. Open bugs show leaks and crashes on P failure [L229] [L230].
- **Problem:** A decode instance at batch 128+ with long contexts loses all in-flight KV on one fault, and recovery re-prefills it on prefill instances that are already the bottleneck.
- **Why now:** P/D and wide EP are now default production layouts; failure blast radius grows with decode batch and EP width.
- **Existing work:** FailSafe restores lost KV shards for TP on one 8xH100 node [L1318]. GhostServe checkpoints KV to host with erasure coding on one 8xH200 node and calls P/D fault tolerance "an open question" [L1320] [L225]. LUMEN does load-aware KV checkpointing, abstract only [L1321].
- **Exact gap:** For P/D, when is retaining KV somewhere (prefill HBM after transfer, host staging, a shared KV store) cheaper end to end than re-prefill on recovery, given failure rate, context length and decode batch?
- **Research question:** Can retaining transferred KV on the prefill side or a shared store for a bounded window reduce goodput loss and p99 TTFT/TPOT after a decode-instance failure in 1P1D to 2P2D serving, compared with token-preserving migration plus re-prefill (Dynamo) and with GhostServe-style host checkpointing, while keeping steady-state throughput within 3% (heuristic)?
- **Hypothesis:** Re-prefill of a full decode batch creates a prefill backlog that dominates recovery time; a retained copy cuts it by most of that time at a small steady-state memory cost.
- **Cheapest decisive test:** Oracle first: on one 2-4 GPU node, kill a decode process mid-run and measure goodput lost with re-prefill versus an oracle that reloads KV instantly from host. If the oracle saves under 10% of a minute's goodput at realistic failure rates, kill.
- **Biggest novelty threat:** LUMEN [L1321], GhostServe [L1320], KevlarFlow and RaidServe (not opened).
- **Scale risk:** At realistic per-GPU failure rates, recovery may be too rare for any steady-state cost to pay off.
- **Compute:** Blocked on compute. Local screening: none meaningful (no P/D on Mac). Ideal: 2 nodes x 8 H100 with RDMA, P/D with Mooncake or NIXL. Lower-resource: one 4-GPU node, 1P1D or 2P2D over NVLink or PCIe; loses the cross-node bandwidth term that decides replicate versus recompute. Estimate: 20-40 GPU-hours for oracle runs (assumption: 8B model, 10 kill runs per config). Access: needs a 4-GPU node; unconfirmed.

## C2. Retaining a parent agent's KV while its subagents run

- **Seeds:** H2, H5, J4.
- **Lens:** L-05 caching and memory hierarchy, L-04 scheduling, L-06 disaggregation.
- **Existing mechanism:** Continuum pins KV for a predicted tool-call duration (TTL) [L805]. Basin admits per session to avoid metastable traps [L815]. Dynamo exposes priority hints and a global KV index but no TTL pinning [L827]. Production agent traces show inference is 5.6% of retention time and cross-deployment placement raises recompute [L1030].
- **Problem:** When a parent agent fans out to subagents, the parent's KV sits idle for the children's whole run, the children share the parent's prefix, and the parent's reuse depends on the children finishing. Per-request TTL treats these as independent.
- **Why now:** Coding and research agents with subagents are a large and growing share of traffic [L827].
- **Existing work:** Continuum names non-linear flows as future work [L805]. Basin evaluates independent sessions only [L815]. ForkKV shares KV copy-on-write [L826].
- **Exact gap:** A retention and ordering policy that uses the parent-child dependency.
- **Research question:** Can a dependency-aware retention policy (keep parent KV while children make progress; order children to release the parent sooner) raise completed agent tasks per GPU-hour on a fan-out agent trace at a fixed KV budget, compared with Continuum's TTL and with LRU prefix caching, without raising p99 task completion time?
- **Hypothesis:** Under KV pressure, TTL either evicts the parent before children return or pins it too long; dependency-aware retention removes most parent re-prefills.
- **Cheapest decisive test:** Trace-driven oracle on a recorded fan-out trace: count parent re-prefill tokens under LRU, TTL and an oracle that knows child completion times. Kill if the oracle saves under 5% of prefill tokens (heuristic).
- **Biggest novelty threat:** Continuum [L805], Basin [L815], fast-moving 2026 agent-serving papers.
- **Scale risk:** If KV memory is ample (large HBM, host tier), retention is nearly free and the policy does not matter.
- **Compute:** Runnable now for the trace oracle (CPU). Ideal: 4-8 H100 with a real fan-out trace. Lower-resource: 1 GPU with a capped KV pool and an 8B model. Estimate: under 10 GPU-hours for live validation. Access: Colab GPU for screening; a real fan-out trace is the missing dependency.

## C3. Does cutting reasoning tokens buy more throughput than tokens saved?

- **Seeds:** I1, quant C2, N3. Three sweeps point at the same mechanism: a change in output length interacts with KV admission at batch.
- **Lens:** L-04 scheduling and admission control, L-05 caching.
- **Existing mechanism:** vLLM ships a per-request thinking_token_budget [L921] with no performance evaluation. Early-exit papers report token savings and single-request latency [L925]; Dynasor reports request rate on 1-2 A100 with Poisson [L901]. Quantization and KV compression lengthen outputs [L307] [L315] [L1408].
- **Problem:** Per-token metrics miss that a request holding KV for fewer steps lets more requests fit. Output reduction should help more than proportionally at batch when KV binds, and probe prefills could cut that.
- **Why now:** Reasoning models make outputs of 10k+ tokens common, so KV residency per request is long.
- **Existing work:** No source found measures throughput or goodput at batch as a function of a thinking budget under KV-bound load.
- **Exact gap:** The throughput elasticity of output length under continuous batching when KV binds.
- **Research question:** Under continuous batching with KV-bound load on one GPU, does a thinking budget that cuts reasoning tokens by X% raise correct answers per GPU-second by more than X%, compared with the same budget measured at batch 1 and with an unbudgeted baseline, while accuracy drop stays below a preset tolerance?
- **Hypothesis:** When KV binds, throughput rises superlinearly in token savings because freed KV admits more requests; when KV does not bind, it rises sublinearly because step time barely changes with batch.
- **Cheapest decisive test:** One GPU, vLLM, a 4-8B reasoning model, budgets of 25/50/75% of the median length, swept across KV pool sizes. Kill if the elasticity is within 10% of 1 in every KV-bound setting (heuristic).
- **Biggest novelty threat:** Dynasor [L901]; any 2026 paper on budget-aware admission.
- **Scale risk:** On large-HBM GPUs with modest concurrency, KV may not bind, and the effect collapses to the step-time curve.
- **Compute:** Runnable now in a limited form on Colab (one GPU). Mac screening possible with vllm-metal at small batch. Ideal: one H100 80GB. Lower-resource: one L4/A100 with a 4B model and a capped KV pool; keeps the phenomenon. Estimate: 10-20 GPU-hours. Access: Colab now.

## C4. CPU grammar-mask work as decode steps get shorter

- **Seeds:** H1, D2.
- **Lens:** L-16 hardware-aware placement, L-04 scheduling.
- **Existing mechanism:** Structured output computes a token bitmask per request per step on the CPU; vLLM parallelizes filling only above 128 structured requests with at most 8 threads [L824]. Measurements use one CPU thread or an assumed 10 ms forward pass: at batch 128 the mask is 37% (LLGuidance) or 7.8% (XGrammar) of that step [L820]. A cold schema slows co-batched TPOT about 34% at batch 32 on one H100 [L822]. Gram2Token moves transitions to GPU tables [L823]. Host contention in multi-GPU serving is measured [L416].
- **Problem:** Mask cost grows with batch and schema count on the CPU while step time shrinks with faster GPUs, FP4, TP and small-active MoE.
- **Why now:** Tool calling makes most agent traffic structured; B200 and FP4 shorten steps.
- **Existing work:** Grammar engines are fast per mask; overlap with the forward pass is standard.
- **Exact gap:** The measured share of step time lost to masks at batch 256+ with many distinct schemas, and whether overlap still hides it.
- **Research question:** At batch 128-512 with mixed tool schemas and step times under 15 ms, does CPU mask generation add more than 10% (heuristic) to TPOT in vLLM/SGLang with XGrammar, compared with the same batch unconstrained, and does a GPU-resident mask path remove that overhead without raising step time?
- **Hypothesis:** The overhead is hidden below a batch and schema-count threshold and appears sharply above it.
- **Cheapest decisive test:** One GPU, a 0.6-1.7B model to get short steps, batch sweep, 1 to 1,000 distinct schemas, structured versus unconstrained TPOT. Kill if overhead stays under 5% at batch 512 with 1,000 schemas.
- **Biggest novelty threat:** Gram2Token [L823], XGrammar-2, vendor engineering.
- **Scale risk:** Inverse: the effect grows with scale, but engines may already fix it upstream.
- **Compute:** Runnable now on Colab with a small model. Ideal: one H100 or B200 with a realistic host core count. Lower-resource: any single GPU with a small model to emulate short steps; cannot show the Grace-host variant. Estimate: 5-10 GPU-hours. Access: Colab now.

## C5. Prefix-aware routing with several router replicas and stale state

- **Seeds:** G1.
- **Lens:** L-10 load balancing and elasticity, L-05 caching.
- **Existing mechanism:** Prefix-aware routers score backends by cached prefix and load. Academic routers use one central scheduler [L707] [L710]. llm-d's precise router runs one replica because active-active replicas each see only part of in-flight load [L723]. Dynamo syncs replicas best-effort, with no measurement [L724]. A toy decentralized setup sent 65-76% of requests to one node [L725].
- **Problem:** Several routers acting on the same stale snapshot can herd onto the same warm backend.
- **Why now:** Router high availability is required in production; KV-aware routing is now default in llm-d and Dynamo.
- **Existing work:** Single-router affinity at 60 H100 [L710]; load-balancing theory on stale information exists in general systems (not yet opened).
- **Exact gap:** Routing quality against router replica count and sync mode under batched LLM serving.
- **Research question:** As router replicas grow from 1 to 8 with best-effort sync, does prefix-aware routing lose more than 10% (heuristic) of its hit-rate or p99 TTFT advantage over load-only routing, and does a simple fix (power-of-two choices among prefix-holding backends, or partitioning prefixes across routers) recover it?
- **Hypothesis:** Herding appears at hot prefixes and grows with replicas; power-of-two choices fixes most of it.
- **Cheapest decisive test:** A calibrated simulator with N=8-32 backends and R=1-8 routers on a public trace with shared prefixes. Kill if the loss stays under 5%.
- **Biggest novelty threat:** Classical stale-information load balancing (Mitzenmacher-style), llm-d and Dynamo engineering.
- **Scale risk:** Inverse: grows with R and N.
- **Compute:** Runnable now (simulator on Mac). Ideal: 8-16 single-GPU replicas plus 4 routers. Lower-resource: 4 GPUs with small models plus simulator. Estimate: under 10 GPU-hours for calibration. Access: simulator now; GPUs unconfirmed.

## C6. Many engines sharing one remote KV tier: when to load and when to recompute

- **Seeds:** B2.
- **Lens:** L-05 caching and memory hierarchy, L-13-adjacent admission (L-04).
- **Existing mechanism:** LMCache and Mooncake pool KV across engines [L216]. On 8xB300, remote hits are slower than recompute below a bandwidth B*=sR and contention from several engines is "estimated, not measured" [L222]. LMCache calls for adaptive load-versus-prefill without building it [L216]. A production pool is network-bound [L223].
- **Problem:** Pooling raises hit rate but each engine's delivered bandwidth falls; past a point, loading is slower than recomputing and creates unstable queues (p99 83 s with GPUs 7% busy in [L222]).
- **Why now:** Shared KV tiers are shipping (LMCache, Mooncake Store, Dynamo KVBM).
- **Existing work:** Static thresholds and per-rank sharding [L222].
- **Exact gap:** A per-request load-or-recompute rule under measured contention as N engines grow.
- **Research question:** As 1 to 8 engines share one KV store, does a per-request rule (load if predicted load time under current contention is below recompute time, else recompute) keep at least 90% (heuristic) of the hit-rate TTFT gain while avoiding the tail collapse of always-load, compared with always-load and never-load?
- **Hypothesis:** Always-load collapses past a contention point; the rule tracks the better of the two.
- **Cheapest decisive test:** One node, several engines, one store with throttled bandwidth so B is near B*. Kill if always-load never collapses in the realistic bandwidth range or if a static threshold matches the rule.
- **Biggest novelty threat:** LMCache and Mooncake adaptive loaders, CacheBlend-style mixed loading, PolarKV [L223].
- **Scale risk:** Inverse: contention grows with N.
- **Compute:** Partly runnable now (one Colab GPU with a bandwidth-throttled local store shows B versus B*). Ideal: one 8-GPU node, 8 engines, one store. Lower-resource: 2-4 GPUs. Estimate: 10-30 GPU-hours. Access: multi-GPU unconfirmed.

## C7. What batch invariance costs under expert parallelism

- **Seeds:** M1, M5.
- **Lens:** L-16 hardware-aware placement, L-11 isolation (reproducibility per tenant).
- **Existing mechanism:** Batch-invariant kernels make outputs independent of batch composition. Detent gets 1.04-1.17x stock TPOT for TP on one node [L1309]. LLM-42 verifies with a fixed-shape replay [L1308]. vLLM and SGLang trackers list EP and MoE combine as open; one user reports 100 to 60 tok/s on 8xH200 DeepSeek-V3.1 [L1306] [L1310].
- **Problem:** Under EP, reduction order depends on token-to-expert routing and all-to-all combine order; fixing it may cost much more than for TP.
- **Why now:** RL rollouts and audits need determinism; MoE with EP is the dominant large-model layout.
- **Exact gap:** The cost and its sources (grouped GEMM tiles, combine order, DP attention) under EP.
- **Research question:** Can batch-invariant decoding for a fine-grained MoE under EP8 run within 1.2x (heuristic) of stock TPOT using Detent-style kernel-selection pinning plus a fixed combine order, compared with stock and with the engines' deterministic modes?
- **Hypothesis:** Per-expert GEMMs are small and memory-bound, so pinned tiles lose little; combine-order pinning is the main cost.
- **Cheapest decisive test:** EP2 on 2 GPUs with Qwen3-30B-A3B, stock versus SGLang deterministic mode versus pinned kernels, breaking down the step budget.
- **Biggest novelty threat:** Detent extending to EP; upstream tracker work [L1306] [L1310].
- **Scale risk:** Cross-node all-to-all ordering adds costs not seen in one node.
- **Compute:** Blocked on compute. Local: none (CUDA kernels). Ideal: 2 x 8 H100. Lower-resource: 2-4 GPUs EP2/EP4 in one node; loses inter-node all-to-all. Estimate: 10-30 GPU-hours. Access: unconfirmed.

## C8. Recurrent-state placement and preemption for hybrid models

- **Seeds:** K1.
- **Lens:** L-05 caching, L-03 preemption and recovery.
- **Existing mechanism:** Hybrid models hold a fixed-size recurrent state per sequence (about 2.57 MiB per Mamba layer state in vLLM's example) [L1104]. vLLM snapshots per block and added a retention interval because snapshots filled the pool [L1107]. SGLang keeps separate LRU lists and lists HiCache for linear layers as open [L1103]. SuffixReplay rebuilds states approximately [L1108]; FrontierReplay checkpoints at turn ends [L1109].
- **Problem:** Swapping, recomputing or rebuilding a recurrent state on preemption costs differently from KV paging, and no engine has a stated policy.
- **Why now:** Qwen3-Next, Nemotron-H and other hybrids are shipping and served at scale.
- **Exact gap:** A preemption and tiering policy for exact recurrent state.
- **Research question:** Under KV-and-state pressure with multi-turn sessions, can choosing per preempted request among swap to host, recompute from tokens, and recompute from the nearest checkpoint cut p99 TTFT and preemption cost compared with vLLM's recompute-only default and with SuffixReplay, while keeping exact outputs?
- **Hypothesis:** Swap wins for long contexts because a state is fixed size; recompute wins for short ones; a simple length threshold captures most of the gain.
- **Cheapest decisive test:** Microbenchmark on one GPU: swap time for one state versus recompute time by context length. If the crossover is trivially obvious and a one-line threshold suffices, it is engineering.
- **Biggest novelty threat:** SuffixReplay [L1108], FrontierReplay [L1109], upstream HiCache work.
- **Scale risk:** Preemption may be rare in well-provisioned serving.
- **Compute:** Runnable now on one Colab GPU with a 4B hybrid model. Ideal: one H100. Estimate: under 10 GPU-hours. Access: Colab now.

## C9. Where megakernel gains come from at TP>1 under online load

- **Seeds:** D1, D2.
- **Lens:** L-16 hardware-aware placement.
- **Existing mechanism:** Megakernels fuse a whole forward pass into one persistent kernel. MPK reaches 1.7x over vLLM/SGLang offline up to 8 H100 [L411]. Hazy's TP8 70B is offline throughput [L409]. Cohere's decode megakernel serves batch up to 8 on one H100 [L424]. Two 2026 papers find correctly ordered separate kernels match the megakernel [L418] [L422].
- **Problem:** Online serving at TP>1 adds host launch, collectives and continuous batching; it is unknown which part of the gain survives.
- **Exact gap:** A decomposition of the gain into launch removal, operator overlap and communication overlap at TP 2/4/8 under online arrivals, against a separate-kernel baseline with correct ordering.
- **Research question:** At TP2-TP8 under online arrivals, does a megakernel beat a CUDA-graphed separate-kernel engine with tile-level overlap (MegaOps-style) by more than 10% in TPOT, and which component accounts for the gain?
- **Hypothesis:** Once ordering and overlap are matched, the megakernel's remaining gain is under 5%.
- **Cheapest decisive test:** 2-4 GPUs, 8B model, MPK versus SGLang versus a MegaOps-style baseline.
- **Biggest novelty threat:** L418 and L422 already argue the premise.
- **Compute:** Blocked on compute (2-4 NVLink GPUs). Estimate: 20-40 GPU-hours. Access: unconfirmed.

## C10. Do per-node DVFS energy savings survive fleet consolidation?

- **Seeds:** J1.
- **Lens:** L-17 power/capacity constraints, L-10 elasticity.
- **Existing mechanism:** DVFS controllers lower GPU clocks when SLO slack allows. Savings fall with load: 27.5% at 1 QPS to 6.8% at 10 QPS on one DGX-A100 [L1012]. throttLL'eM combines throttling with TP autoscaling inside one node [L1011]. Clock changes take 23 ms on GB200 [L1018]. Multi-node operator DVFS holds load per node fixed [L1020]. Consolidation plus operating point on 8 H100 uses Poisson arrivals [L1022]. Dynamo supports only fixed caps [L1031].
- **Problem:** An autoscaler packs load onto fewer instances, pushing each toward high load where DVFS headroom vanishes; single-node savings may not add to consolidation savings.
- **Exact gap:** The joint energy saving of consolidation and DVFS at full-rate production arrivals across several instances.
- **Research question:** On N single-GPU instances behind a router and autoscaler replaying a full-rate trace, does adding per-instance DVFS to consolidation save more than 5% (heuristic) additional energy per token at equal SLO attainment, compared with consolidation alone?
- **Hypothesis:** Most DVFS savings come from low-load instances that consolidation removes; the residual is small except at diurnal troughs.
- **Cheapest decisive test:** Simulation from measured per-GPU power-versus-load curves on one GPU, then an 8-instance replay.
- **Biggest novelty threat:** DynamoLLM-style cluster controllers (not yet opened), [L1022].
- **Compute:** Partly runnable (one Colab GPU can give power curves if nvidia-smi power reads are allowed). Ideal: one 8-GPU node as 8 instances. Estimate: 20 GPU-hours. Access: unconfirmed.

## C11. Does length-prediction scheduling still help at large batch?

- **Seeds:** A3.
- **Lens:** L-04 scheduling and admission control.
- **Existing mechanism:** SJF/SRPT with predicted output lengths reduces latency over FCFS. Evaluations used batch 4 on V100s [L118], one 8B model on one A100 [L107], or 8 A100 with a note that deep queues weaken priority [L116]. vLLM has priority scheduling with preemption [L129]. Prediction quality keeps improving [L126].
- **Problem:** Ordering matters only when requests wait; larger batch and KV capacity shrink waiting.
- **Exact gap:** The gain as a function of max batch and KV capacity under bursty arrivals.
- **Research question:** On one H100-class GPU with an 8B model, does predicted-length SRPT keep more than half (heuristic) of its mean-latency gain over FCFS when max batch rises from 16 to 256 and KV capacity from 4 GB to 40 GB under a bursty public trace?
- **Hypothesis:** The gain shrinks with capacity except during bursts.
- **Cheapest decisive test:** Simulation with Vidur-style step model, then one-GPU check.
- **Biggest novelty threat:** Queueing theory already predicts this; a benchmark answer may be trivial.
- **Compute:** Runnable now (simulator; Colab check). Estimate: under 10 GPU-hours.

## C12. Speculation break-even for fine-grained MoE under expert parallelism

- **Seeds:** N1.
- **Lens:** L-08 speculative execution, L-16 hardware-aware placement.
- **Existing mechanism:** Speculation helps dense models at small batch and fades at large batch [L1404] [L1418]. MoESD expects the MoE penalty to vanish under wide EP but never ran EP [L1416]. MoE-Spec caps experts in verification at batch 1 [L1417]. SGLang MTP gains +60% at 2 requests per rank and +14.2% at 128 per rank on 128 H200 [L1425].
- **Exact gap:** A controlled sweep of batch per rank by EP degree, with expert-load and all-to-all volume added by draft tokens.
- **Research question:** For Qwen3-30B-A3B at EP1-EP8, at what batch per rank does EAGLE-3 or MTP stop improving throughput, and does the break-even batch move with EP degree as MoESD predicts?
- **Cheapest decisive test:** One 8-GPU node sweep.
- **Biggest novelty threat:** Unopened 2026 MoE speculation papers named by sweep N (2609.22156, 2610.38981, 2610.34440).
- **Compute:** Blocked on compute (8 GPUs). Estimate: 20-40 GPU-hours. Access: unconfirmed. R04 to R06 already covered speculation; this is the only scale seed left there.

## C13. When encoder disaggregation pays for multimodal serving

- **Seeds:** K3.
- **Lens:** L-06 resource disaggregation, L-10 elasticity.
- **Existing mechanism:** EPD runs the vision encoder on separate instances. vLLM's GB200 run loses at concurrency 16, breaks even at 32, wins at 64-128, and says the benefit depends on load and allocation [L1123]. EPD papers note aggregated serving can outperform [L1119]; HydraInfer picks a split offline [L1121].
- **Exact gap:** A predictive model of the crossover and an online switch.
- **Research question:** Can the EPD-versus-aggregated crossover be predicted within 20% (heuristic) of measured concurrency from encode/prefill compute ratio, embedding transfer cost and encoder-cache hit rate, and does switching online at the predicted point beat both fixed configurations on a bursty multimodal trace?
- **Cheapest decisive test:** 2 GPUs, one VLM, sweep concurrency and image count, fit the model, test on held-out images-per-request.
- **Biggest novelty threat:** vLLM EPD engineering [L1123], ElasticMM [L1120], HydraInfer [L1121].
- **Compute:** Blocked on compute (2 GPUs). Estimate: 10-20 GPU-hours. Access: unconfirmed.

---

# Pass 1 review

Run 2026-12-02 by four fresh Opus 5.5 subagents (`pass1/BRIEF.md`), one per candidate group, each with its own searches. Full attack lines, queries and estimates follow, copied from `pass1/p1a.md` to `pass1/p1d.md`. Lead-judge decisions are in the "Pass 1 outcome" table after them.


---

## Pass 1: C1. Keeping in-flight KV through a prefill or decode instance failure in disaggregated serving

**Attacks:**

1. Novelty: Narrows. No opened source evaluates P/D specifically. LUMEN only cites DistServe [L1501], KevlarFlow is pipeline-parallel [L1502], RaidServe/FailSafe is TP [L1503] [L1504], and Tarragon is attention-expert disaggregation [L1508]. But the mechanism (keep a KV copy off the failed worker, restore it instead of re-prefilling, use a load-aware rule) already exists in all of them. DéjàVu combined disaggregation with KV replication in 2024 [L1506]. xLLM claims a production recompute-or-migrate decision for interrupted requests, with no public numbers [L1505]. What remains is the P/D-specific placement of the copy.
2. Adjacent work: Narrows. Checkpoint-or-redo given MTBF, save cost and restore cost is closed-form HPC theory (Young/Daly) [L1514]. Applying it to KV is a parameter fit, not a new primitive.
3. Combination: Narrows. The one new coupling P/D adds is that the prefill instance already holds the prompt KV after transfer. That is not new state to manage. vLLM's prefill holds the blocks under a lease (default 30 s) [L1510] [L1511]. After release, hashed blocks stay in the LRU prefix cache until evicted [L1512].
4. Simplicity: Kills. The candidate's mechanism ("retain transferred KV on the prefill side for a bounded window") is the default behavior: the lease plus the prefix cache [L1510] [L1511] [L1512]. Token-replay migration (Dynamo) [L1509] combined with prefix-aware routing back to that prefill instance turns most of the re-prefill into a cache hit. Only the generated tokens and any evicted prompt blocks get recomputed. How often that routing happens is not measured, so this kill rests on code and docs, not a benchmark.
5. Scale: Kills for goodput. Per-GPU unexpected interruptions are about 2e-5 per GPU-hour (419 in 54 days on up to 16K GPUs [L1516]). That gives one fault per 8-GPU decode instance every ~6,300 h. Infrastructure is the root cause of only ~20% of high-severity inference incidents [L1515]. The phenomenon is real per event but vanishes in steady-state averages.
6. Oracle: Kills (estimate). See the estimate below. The fleet-average goodput saved is under 1e-4 %. Per event, it is at most ~10-20% of one minute of prefill-pool capacity, before prefix-cache hits reduce it further.
7. Correctness: Narrows. The hard parts are ownership and consistency, not moving bytes: committed-token boundary, no duplicate output, lease release, and a stale owner. Dynamo is already specifying these for planned migration [L1517] and recovery policy [L1518].
8. Feasibility: Open (resource blocker). P/D on 2-4 GPUs is unconfirmed, and nothing meaningful runs on the Mac. Missing compute alone does not kill.
9. Relevance: Survives (weakly). Production stacks abort or replay [L1509], and a 2026 survey names the missing recovery model [L1513]. Node faults are a minority of incidents [L1515].
10. Scoop risk: Narrows. Dynamo has open DEPs for KV-preserving decode migration [L1517] and a unified recovery-strategy selector [L1518]. xLLM claims the decision rule already [L1505].

**Queries:**
- KevlarFlow fault tolerant LLM serving KV cache
- RaidServe LLM serving fault tolerance
- xLLM technical report arXiv fault tolerance prefill decode KV recovery
- fault tolerance prefill decode disaggregated serving decode instance failure KV cache retain prefill side recovery 2026 (extended)
- Dynamo OR llm-d OR Mooncake decode worker failure in-flight request KV migration re-prefill issue RFC
- arXiv 2026 resilient disaggregated LLM inference prefill decode failure KV cache backup host memory goodput
- "disaggregated" LLM serving "fault tolerance" decode node failure "prefill" KV preserved arXiv 2026 paper (extended)
- vLLM kv_load_failure_policy recompute KV connector failed load fallback PR
- Young Daly optimal checkpoint interval formula checkpoint restart HPC
- LLM inference serving GPU failure rate production mean time between failures inference cluster 2025 2026
- gh: ai-dynamo/dynamo "migration"; llm-d/llm-d "decode failure in-flight"; vllm "decode instance failure recovery P/D", "fault tolerance disaggregated"; vllm code search `delay_free_blocks`

Full reads: LUMEN (HTML, whole paper), KevlarFlow (HTML, whole paper), FailSafe (the arXiv HTML of RaidServe; RaidServe's own page links only OpenReview), xLLM (HTML, both halves of the 165k-character text). xLLM has no fault-recovery evaluation anywhere in the report.

**Verdict:** Kill. Prefill-side retention for a bounded window is already the default lease plus prefix-cache behavior. Generic KV checkpoint-and-restore is covered by LUMEN, KevlarFlow, FailSafe, Tarragon and GhostServe. At measured failure rates, the oracle goodput gain is negligible.

**Oracle or upside estimate (estimate):**
- Failure rate: 419 / (54 d x 24 h x 16,384 GPUs) ≈ 1.97e-5 per GPU-hour. For an 8-GPU decode instance, MTBF ≈ 6,300 h.
- Re-prefill per failure: batch 128 x 8k context ≈ 1.05M tokens. At an assumed 100k tok/s prefill pool, that is ≈ 10 s of prefill capacity.
- Fleet average: 10 s / 6,300 h ≈ 4e-7 of prefill time. Even at 1,000x that failure rate, it stays under 0.05%.
- Per event: ≈ 10-20% of one minute of prefill capacity. That is near the card's own 10% kill line, before prefix-cache hits on the prefill side remove the prompt portion.
- Reported gains vs recompute when a copy exists: 1.1-1.2x P50/P99 (GhostServe, online) [L1507] and 41.5x state recovery (FailSafe) [L1504].

---

## Pass 1: C6. Many engines sharing one remote KV tier: when to load and when to recompute

**Attacks:**

1. Novelty: Kills. Cake loads from the back and computes from the front of each request. Its merge point "shifts accordingly" whenever I/O or compute availability changes, so it tracks the better of loading and recomputing per request without prediction [L1520]. CacheFlow plans load-vs-recompute jointly across a batch under shared I/O [L1521]. The candidate's rule ("load if predicted load time < recompute time") is a weaker version of Cake.
2. Adjacent work: Kills. KVStream, an HPC group's work, shows uncoordinated per-replica completion-driven adaptation under contention on one shared parallel file system. It stays stable from 16 to 128 GPUs, while a static split raises mean TTFT 3.9x [L1522]. It chooses tiers rather than load vs compute, but the contention-adaptation primitive is the same.
3. Combination: Narrows. The only new constraint at N engines is the fixed per-request overhead T0. Below ~17k tokens, a remote hit loses at any bandwidth [L1519]. Cake still starts computing at once, so T0 only delays the loading half. The remaining question is whether per-engine greedy choices oscillate under shared contention. KVStream's result suggests they do not [L1522].
4. Simplicity: Kills. LMCache is adding a load deadline with recompute fallback for the not-yet-loaded part [L1523] [L1524]. With Cake-style bidirectional loading, that covers the always-load tail collapse without any predictor.
5. Scale: Open. Multi-engine contention on a shared store is "estimated, not measured" [L1519]. Cake simulated its I/O [L1520]. KVStream measured 32 replicas sharing a PFS, but for tier choice [L1522].
6. Oracle: Narrows. Against always-load, the gain can be huge: p99 83.32 s with GPUs 7% busy [L1519]. Against a Cake or deadline baseline, the remaining margin is likely a few percent (estimate, unmeasured).
7. Correctness: Kills. The problem is pure data movement and scheduling. Partial-hit semantics and late-completion cleanup are being handled in LMCache already [L1524].
8. Feasibility: Survives. A throttled store and one Colab GPU can show B versus B* [L1519]. More engines need 2-8 GPUs, which is unconfirmed.
9. Relevance: Survives. Production remote tiers do lose to recompute [L1519], and LMCache users ask for the fallback [L1523].
10. Scoop risk: Narrows. LMCache PR #5255 is open [L1524], and CacheFlow and KVStream appeared in 2026 [L1521] [L1522].

**Queries:**
- Compute or Load KV Cache? Why Not Both? Cake bidirectional prefill
- adaptive load versus recompute KV cache remote storage bandwidth contention multiple engines shared KV pool 2026 arXiv (extended)
- gh: LMCache/LMCache issues "recompute", "load or recompute", "bandwidth aware"; PRs "recompute"
- Reopened [L1519] in full for its policy, limitations and related work. Opened Cake v2, CacheFlow and KVStream (PDF, extracted).

**Verdict:** Kill. Cake's bidirectional loading already is the adaptive per-request load-or-recompute rule. KVStream shows that per-replica adaptation to shared-tier contention works without coordination at 128 GPUs. LMCache is shipping the deadline fallback. What remains, measuring whether these hold with N engines on one store, is a benchmark, not a thesis mechanism.

**Oracle or upside estimate (estimate):**
- Vs always-load: unbounded in the unstable regime (p99 83.32 s vs a stable queue [L1519]). Under ~17k tokens, recompute always wins [L1519].
- Vs Cake plus the LMCache deadline: estimated ≤5% mean TTFT. Neither has been measured with several engines.

---

## Pass 1: C7. What batch invariance costs under expert parallelism

**Attacks:**

1. Novelty: Narrows. Detent evaluates TP only: TP 1-8, and Qwen3-30B-A3B at TP4 runs 1.11x Stock. It has no EP, all-to-all or DeepEP [L1525]. LLM-42 has no MoE or EP [L1535]. SGLang's blog covers dense models only [L1536]. No opened paper or PR measures the cost of deterministic EP. But correctness is done upstream. vLLM made the MoE combine deterministic under DP+EP (fixed-root reduce + scatter, merged 2026-08-21) [L1528], runs DP=4+EP determinism CI on H100 and MI300 [L1529], and reports bitwise-equal GLM-4.5-Air under EP [L1526]. A deterministic EP dispatch/combine megakernel exists for training [L1533]. Remaining: the cost decomposition of deterministic EP decode.
2. Adjacent work: Narrows. Order-independent reproducible summation is an HPC primitive [L1537]. A fixed-order combine is the vLLM fix [L1528]. Porting either is engineering. Only the measurement of cost is open.
3. Combination: Narrows. Detent-style selection pinning plus a fixed combine order is A applied to B. Per-expert token counts depend on batch composition, so grouped-GEMM selection must be pinned, which Detent already does for fused-MoE rows [L1525]. A DeepEP-side comment says forward inference should not need deterministic dispatch [L1532]. That undercuts the card's hypothesis that combine order is the main cost.
4. Simplicity: Narrows. FlashInfer's batch-invariant MoE kernel runs at 0.87-1.03x the best existing backend's speed on one GPU [L1534]. The simple fixed-root reduce + scatter is already merged [L1528]. Whatever cost remains is in the communication path at EP>2 and in DeepEP or all-to-all backends.
5. Scale: Open. Combine nondeterminism appears only at DP/EP > 2; DP ≤ 2 is bit-exact [L1528] [L1530]. Cross-node all-to-all is untested anywhere I opened.
6. Oracle: Open. The best estimate is below. The margin a new mechanism could win over the upstream deterministic mode is likely ≤0.15x step time. This is unmeasured and is the first experiment.
7. Correctness: Survives (partly). Bitwise invariance across DP rank, CUDA graphs, and the topk router is a real consistency problem: router tiers bypassed the invariant path [L1526], and deterministic dispatch is not graph-capturable [L1532]. But upstream is fixing these one by one.
8. Feasibility: Open (resource blocker). The card's cheapest test, EP2 on 2 GPUs, cannot show the combine problem, because DP ≤ 2 is already bit-exact [L1528] [L1530]. The minimum is EP4 on 4 GPUs. Colab's single GPU and the Mac cannot run it.
9. Relevance: Survives. Users hit DP+EP inconsistency [L1530], RL rollout teams build deterministic EP kernels [L1533], and DeepEP is adding deterministic modes [L1531].
10. Scoop risk: Narrows (high). FlashInfer says EP batch invariance is "a later PR" [L1534]. DeepEP deterministic dispatch is in progress [L1531]. vLLM is closing gaps monthly [L1526] [L1529].

**Queries:**
- deterministic inference expert parallelism MoE batch invariant all-to-all combine order 2026 (extended)
- DeepEP combine deterministic batch invariant low latency kernel issue
- batch-invariant deterministic MoE serving expert parallel overhead measured DeepSeek SGLang deterministic inference benchmark 2026 arXiv (extended)
- reproducible floating point summation MPI allreduce bitwise reproducibility overhead ReproBLAS
- gh: deepseek-ai/DeepEP "deterministic"; sglang "deterministic expert parallel", "deterministic deepep"; vllm "batch invariant deepep" (no hits); read vLLM PRs #45683, #52231, issue #30321, FlashInfer PR #9283
- Opened: Detent HTML in full, LLM-42 HTML, the SGLang deterministic blog, and the Cursor MoK post.

**Verdict:** Narrow to "What does batch-invariant decode cost under EP4-EP8 on one node? Split it into grouped-GEMM pinning, fixed-order combine (NCCL reduce+scatter vs DeepEP), and router, against stock and the vLLM deterministic mode." This is MEASURE-FIRST. Correctness is already solved upstream, the cost is unmeasured, the scoop risk is high, and the result is a characterization rather than a new mechanism.

**Oracle or upside estimate (estimate):**
- Grouped-GEMM invariance: 0.87-1.03x the best backend's speed [L1534], and TP-only Detent at 1.11x [L1525].
- Combine: reduce-to-root plus scatter should cost at most ~2x the reduce-scatter time. If combine is 10-20% of an EP decode step (assumption), that adds ≤10-20%.
- Total deterministic-EP cost: ~1.1-1.35x. The room for a new mechanism over upstream is ≤~0.15x of step time. The card's 1.2x target may already be met by upstream defaults.


## Pass 1: C2. Retaining a parent agent's KV while its subagents run

**Attacks:**
1. Novelty: Kills - CacheScout already keeps a waiting parent live, learns each agent's return time from its request type (including spawn), runs a SWE-bench orchestrator-worker workload, and beats Continuum's TTL [L1609]; TokenCake raises a lagging branch's priority as it falls behind at a join, which is "order children to release the parent sooner" [L1611]; TOPAS orders fork/join DAG requests by remaining path under a shared KV budget [L1610]; KVFlow covers declared graphs [L1614].
2. Adjacent work: Narrows - API-level "retention-on-spawn" (1h TTL written before child dispatch) is the same primitive at the prompt-cache layer [L1615]; single-agent residency by predicted return exists [L1613].
3. Combination: Kills - the join of TTL retention and DAG-aware ordering is already made in L1609 and L1611; no new constraint appears beyond what they model.
4. Simplicity: Narrows - pinning on spawn is a one-line rule and gave a 6.0% subagent prompt-cost cut in one user's Claude Code transcripts [L1615]; CacheScout's simple "waiting parent stays live" is already the policy [L1609]. What a child-progress signal adds beyond this is unmeasured.
5. Scale: Open - card's own risk (ample HBM or host tier makes retention free) not tested; CacheScout halves GPU KV to create contention [L1609].
6. Oracle: Open - no GPU-side oracle found; API-side estimate is 6.0% subagent prompt cost from retention-on-spawn [L1615].
7. Correctness: Survives as a non-issue - no consistency or recovery problem; the hard part is prediction and policy, not bytes. Not a reason to keep it.
8. Feasibility: Survives - trace oracle is CPU-only; L1615 shows a public way to extract fan-out timing from Claude Code transcripts.
9. Relevance: Survives - parent caches die while blocked on children: 96% true cache deaths at a ~9-minute median idle gap [L1615] [L1616]; Basin names parent-child workflows as its open limitation [L1612].
10. Scoop risk: High - vLLM plans "agent hints" for session lifecycle and eviction [L1617]; three 2026 papers cover parts [L1609] [L1610] [L1611].

**Queries:**
- subagent fan-out KV cache retention parent agent serving multi-agent LLM 2026 arXiv
- multi-agent workflow aware KV cache eviction dependency DAG LLM serving parent child agents
- agentic serving KV cache pinning tool call wait time-to-live hierarchical agents orchestrator worker scheduling 2026
- Claude Code subagent trace KV cache parent context reuse serving measurement fan-out agents prefix cache hit rate
- multi-agent LLM serving subagent orchestrator KV cache 2026 "fork" "join" retention scheduling paper
- Opened: CacheScout, TOPAS, TokenCake, Basin section 9, UNISON, KVFlow, claude-code #74318, DEV post, vLLM AgentX blog.

**Verdict:** Kill. Parent retention during subagent runs (CacheScout) and child ordering toward the join (TokenCake, TOPAS) are both published and evaluated in 2026; what is left is a refinement of their predictors.

**Oracle or upside estimate:** Estimate from L1615: retention-on-spawn cuts subagent prompt cost 6.0% (API billing, one user). No GPU-side number found for the parent-specific share.

## Pass 1: C3. Does cutting reasoning tokens buy more throughput than tokens saved?

**Attacks:**
1. Novelty: Survives - no fetched source measures throughput or goodput as a function of a thinking budget or early-exit savings while varying KV pool size. Closest: SART says pruning lets it "batch more requests" but reports latency only and never varies the pool [L1604]; Dynasor reports request-rate gains but no elasticity [L1605]; LearnStop holds concurrency at 16 [L1606]; LASER adapts early exit to load but reports latency and SLO [L1601].
2. Adjacent work: Narrows - memory-constrained queueing models already make output length the driver of KV dynamics [L1602]; Little's law gives the predicted elasticity in closed form (see oracle). The measurable part is where reality departs from that model.
3. Combination: Narrows - early exit plus KV admission meet in one new constraint: a budget clips the long tail, and KV-time per request grows with the square of output length, so the tail dominates residency. That coupling is real, but it is a property to measure, not a mechanism.
4. Simplicity: Open - the "simple baseline" is the closed-form model itself. If the measured elasticity matches it, the result is a confirmation, not a contribution. Needs the measurement.
5. Scale: Narrows - counter-evidence: Dynasor saw equal tokens/s in memory-bound online runs [L1605], meaning request gain tracked token savings; LearnStop saw time per token flat at concurrency 16 [L1606]. The superlinear effect, if it exists, lives only when KV binds and the max running-request cap does not.
6. Oracle: Open - estimate below says up to 1.8x more requests than tokens saved alone; the two fetched measurements point to about 1x. Measure first.
7. Correctness: Open - no consistency problem; the accuracy cost of budgets is the only correctness-like issue and needs per-budget accuracy runs.
8. Feasibility: Survives - one GPU, vLLM's shipped budget [L1607], a 4-8B reasoning model and a capped KV pool reproduce the regime.
9. Relevance: Survives - operators deploy budgets and ask for load-responsive ceilings [L1607] [L1608].
10. Scoop risk: Medium - LASER [L1601] and LearnStop [L1606] are one experiment away; many KV-budget papers for reasoning serving appeared in 2026 [L1603].

**Queries:**
- thinking budget throughput batch serving KV cache reasoning length reduction goodput vLLM
- early exit reasoning serving throughput continuous batching KV memory admission 2026 arXiv
- output length aware KV cache admission control LLM serving predicted length memory reservation
- budget-aware scheduling reasoning LLM serving token budget admission throughput arXiv 2026
- reasoning model serving early termination throughput gain under memory pressure "batch size" larger than token savings
- efficient reasoning serving system early stopping redundant thinking paths SLO throughput arXiv (SART OR "thought pruning" OR "length control")
- "reasoning length" OR "overthinking" serving cost concurrency KV cache occupancy throughput per GPU ... 2026
- vLLM thinking_token_budget performance benchmark issue throughput
- gh: vllm issues/PRs "thinking_token_budget", "thinking budget"; sglang issues "thinking budget"
- Opened: LASER, Service-Induced Congestion, GrowPage, SART (abstract and evaluation), Dynasor v2, LearnStop full text, vllm #55382, sglang #19200.

**Verdict:** Narrow to a MEASURE-FIRST question: under KV-bound continuous batching on one GPU, is the request-throughput elasticity of a thinking budget above 1, and which limit (max running-request cap, step time growing with batch, preemption churn, or accuracy loss) holds it to about 1 as Dynasor and LearnStop observed? Novelty survives, but Simplicity, Scale and Oracle are open and the two fetched measurements lean against superlinearity.

**Oracle or upside estimate:** Estimate. KV-token-steps per request = P*L + L^2/2. With prompt P = 500 and output L = 8,000, a budget halving L cuts KV-token-steps from 36M to 10M, so a KV-bound server with flat step time admits about 3.6x more requests while tokens fall only 2x: elasticity about 1.8. Fetched measurements in non-KV-bound or capped settings show about 1.0 [L1605] [L1606]. Kill threshold from the card (within 10% of 1 in every KV-bound setting) is the right test.

## Pass 1: C8. Recurrent-state placement and preemption for hybrid models

**Attacks:**
1. Novelty: Narrows - no fetched source picks per preempted request among swap, recompute and checkpoint for hybrid models. But Stint already has a save-versus-rebuild cost model that covers a pure KDA block [L1618], vLLM ships Mamba CPU offload and resume [L1620], and SGLang HiCache tiers mamba state to host [L1619]. SuffixReplay and FrontierReplay are prefix caching, not preemption [L1622] [L1623].
2. Adjacent work: Kills - preemption by offload-or-recompute is published for dense models with victim selection [L1618]; extending its cost model to a fixed-size state is arithmetic, and the engine paths exist [L1619] [L1620].
3. Combination: Kills - the only new constraint at the meeting point is that recurrent state is fixed size, which makes swap strictly cheaper as context grows [L1618]; the attention layers' KV in a hybrid behaves like dense KV. No new coupling.
4. Simplicity: Kills - the card's own hypothesis is that a length threshold captures most of the gain; with a fixed state the threshold is low and obvious (see oracle). Stint itself uses no per-request threshold and still gains 12.0% throughput over recompute [L1618].
5. Scale: Open - preemption frequency in hybrid serving is unmeasured; Stint shows preemption matters for long outputs on dense models [L1618].
6. Oracle: Narrows - estimate below shows swap of the recurrent part wins above a few hundred tokens; the remaining cost is the attention KV, same as dense.
7. Correctness: Narrows - the one non-trivial finding: resume-from-state and cold recompute are not bit-exact (about 0.8% mean relative error by layer 47) and greedy outputs flip on about 1 prompt in 4 in vLLM's own test [L1620]. "Keeping exact outputs" across swap and recompute fails today. This is a known kernel-path issue that batch-invariant mode would address, not a policy gap.
8. Feasibility: Survives - one Colab GPU and a small hybrid model suffice for the microbenchmark.
9. Relevance: Narrows - real users hit hybrid host-tier problems, but the one fetched case is a pool-sizing bug with a proposed fix [L1619]; vLLM's default stays recompute [L1624].
10. Scoop risk: High - both engines are actively adding hybrid offload and HiCache paths [L1619] [L1620]; Stint names hybrid and MoE models as unmeasured [L1618].

**Queries:**
- hybrid Mamba model serving preemption swap recurrent state SSM state offload CPU recompute vLLM SGLang
- SSM state hierarchical caching tiering host memory hybrid linear attention model serving 2026 arXiv Marconi
- preemption policy hybrid SSM transformer LLM serving recurrent state swap vs recompute checkpoint arXiv
- gh: sglang "mamba hicache" issues and PRs; vllm "mamba preemption swap", "mamba offload", "preemption hybrid mamba state recompute", "mamba preempt"; sglang "mamba retract"
- Opened: Stint (main text and appendix F), sglang #45400, vllm #53146, Native Dual Pools abstract, SuffixReplay abstract, FrontierReplay abstract, vLLM optimization docs.

**Verdict:** Kill. Swap of a fixed-size state is trivially cheaper than rebuilding it, engines already offload it, and Stint's cost model covers the comparison; the residue is engineering (host pool sizing, bit-exact resume).

**Oracle or upside estimate:** Estimate. Stint's pure KDA block saves 2,195,456 bytes per state [L1618]; at an assumed 20 GB/s host link, a 40-layer recurrent part (about 88 MB) moves in about 4-5 ms each way, while rebuilding a 4,000-token context at an assumed 10,000 prefill tokens/s takes about 400 ms. The policy decision therefore reduces to the attention-layer KV, which dense-model preemption work already handles.

## Pass 1: C11. Does length-prediction scheduling still help at large batch?

**Attacks:**
1. Novelty: Survives (narrowly) - no fetched source sweeps max batch and KV capacity for predicted-length SRPT. Seed evaluations are batch 1-4 [L1628], one A100 with memory discussed only qualitatively [L1629], and serial backends [L1626].
2. Adjacent work: Kills - size-based scheduling gains in real servers are an established queueing result [L1631]; the LLM version under a fixed KV capacity now has a fluid-optimal priority rule with proofs [L1630].
3. Combination: Kills - the question sweeps two parameters of a known policy; no new constraint, coupling or mechanism appears.
4. Simplicity: Narrows - the simple prediction is that the gain tracks load, not capacity, and capacity matters only through how full the queue is. ELIS observed deep queues weaken priority [L1628]; that is the same load story.
5. Scale: Kills - at 364,736 usable KV tokens (about the card's 40 GB top end for an 8B model) and traffic intensity about 0.95 on an H800, a size-aware priority rule cut average latency from 29.356 s to 8.412 s, about 71%, versus default vLLM [L1630]. The gain does not vanish at large capacity when load is high, which answers the card's hypothesis for the regime that matters.
6. Oracle: Narrows - estimate below; the upside is large at high load and near zero at low load, both already predicted.
7. Correctness: Survives as a non-issue - pure scheduling; no consistency problem. Not a reason to keep it.
8. Feasibility: Survives - simulator plus one GPU.
9. Relevance: Narrows - an SJF RFC in vLLM closed for inactivity [L1627]; length-prediction work has moved on to robustness and attacks [L1625].
10. Scoop risk: Low - the area is mature; risk is irrelevance, not scooping.

**Queries:**
- shortest job first output length prediction LLM serving gain diminishes large batch size KV capacity evaluation
- queueing analysis LLM inference scheduling SRPT continuous batching batch size memory constraint theory 2025 2026
- Harchol-Balter SRPT web server size-based scheduling improve performance mean response time load multiserver
- gh: vllm "shortest job first", "SJF scheduling"; sglang "length prediction scheduling"
- Opened: Jumping the Line abstract, Clairvoyant abstract, vllm #29406, ELIS full text, TRAIL full text, cmu-rule abstract and main text, Harchol-Balter et al. TOCS 2003 first page.

**Verdict:** Kill. The cmu-rule paper already shows about a 71% mean-latency gain at the card's top-end KV capacity under high load, queueing theory predicts the rest, and a parameter sweep of a known policy has no mechanism to contribute.

**Oracle or upside estimate:** Estimate from L1630: about 71% lower mean latency at 364,736 KV tokens and load about 0.95 on one H800 (versus default vLLM, which is FCFS-ordered). At low load the gain approaches zero because no request waits.


## Pass 1: C4. CPU grammar-mask work as decode steps get shorter

**Attacks:**
1. Novelty: Narrows - Gram2Token (full text) already builds the GPU-resident mask path and shows its gain over parser baselines grows with batch up to B=512 under schema-diverse batching in SGLang; but it never runs an unconstrained baseline, so the share of step time lost to masks is unmeasured, and its XGrammar baseline looks broken (561 grammar updates/s at B=512) [L1701, L1702]. XGrammar-2 measures structured vs unconstrained only up to batch 128 [L1704]. The GPU-path half of the RQ is taken; the measurement half remains.
2. Adjacent work: Survives - the nearest neighbors are overlap of CPU work with GPU forward (TRT-LLM host callbacks in CUDA graphs) and CPU vs GPU trie walks; LEGIT found the GPU walk slower than an overlapped CPU walk on B200 [L1705, L1711]. No neighbor settles when the overlap breaks at large batch.
3. Combination: Survives - the coupling is real: mask work scales with batch and schema count on the host while step time shrinks, and TP multiplies host grammar work per rank [L1709]. This is a new constraint, not A applied to B.
4. Simplicity: Open - overlap plus vLLM's 8-thread parallel fill above 128 requests is the baseline [L1710, L1712]. Estimate from L820's XGrammar number (about 6 us per request per step): batch 512 needs about 3.1 ms on one thread, about 0.4 ms on 8 threads, which a 10 ms step hides. LLGuidance (about 29 us per request) needs about 1.9 ms on 8 threads, still hidden. Mask compute alone likely stays hidden; the measured gaps come from somewhere else (next items). Needs a profile.
5. Scale: Narrows - the hypothesis "hidden below a threshold, sharp above" is not what current data show. XGrammar-2 stays within 6% of unconstrained at batch 128 with 0.6B-8B models on an RTX 5090 (short steps) [L1704]. vLLM 0.23 shows a 1.05-1.27x slowdown already at batch 8 that does not grow by batch 32 [L1706]. The overhead that exists today is not batch-driven mask compute.
6. Oracle: Narrows - the most any fix can recover is the full structured-vs-unconstrained gap: 5-27% in vLLM 0.23 at batch 8-32 [L1706], at most 6% in SGLang+XGrammar-2 at batch up to 128 [L1704]. A 2x production regression came from a 12 MB host allocation per step, not grammar compute [L1707]. Margin is real in vLLM, small in SGLang.
7. Correctness: Survives - a GPU path must match the parser's semantics exactly; Gram2Token only guarantees this over the preprocessed state space and needs a parser fallback [L1701]. Not only data movement.
8. Feasibility: Survives - single GPU, small model, Colab, 5-10 GPU-hours; no blocker beyond host core count, which Colab cannot vary.
9. Relevance: Survives - live performance issues in vLLM (2x regression from bitmask staging, 11x slow forced tool choice) and SGLang (per-rank grammar work under TP) [L1707, L1708, L1709].
10. Scoop risk: Open - XGrammar-2 is integrated into vLLM and SGLang [L1704]; Gram2Token is published [L1701]; vLLM's V2 runner reportedly bypasses the regressed path [L1707]. Risk is high for any "GPU mask path" contribution; lower for a measurement of where the remaining gap comes from.

**Queries:**
- Gram2Token GPU-native grammar-constrained decoding arXiv (then Exa: Gram2Token full text; found PMLR PDF)
- XGrammar-2 structured generation engine
- vLLM structured output performance bitmask overhead large batch issue
- does CPU grammar mask generation overhead grow with batch size constrained decoding TPOT GPU
- GPU token mask generation constrained decoding high concurrency CPU bottleneck 2026 arXiv
- structured outputs benchmark high concurrency vLLM SGLang xgrammar overhead percentage TPOT 2026
- gh search issues vllm-project/vllm: "bitmask"; "structured output" performance; sgl-project/sglang: grammar
- gh api vllm main `vllm/v1/structured_output/__init__.py`

**Verdict:** narrow to: in current vLLM and SGLang, where does the structured-vs-unconstrained TPOT gap (5-27% in vLLM at batch 8-32) come from, split into grammar mask compute, host plumbing (bitmask staging, H2D copy, apply) and synchronization, and does any part grow with batch (8-512), schema count, or TP? The GPU-resident path is Gram2Token's, and the evidence says mask compute is already hidden at batch 128, so the threshold hypothesis is unlikely. MEASURE-FIRST (Simplicity Open). Risk: the answer may be an engineering profile rather than research.

**Oracle or upside estimate:** estimate, at most the measured gap: 5-27% TPOT in vLLM 0.23 at batch 8-32 [L1706], at most 6% in SGLang+XGrammar-2 up to batch 128 [L1704]. Grammar compute alone at batch 512 with 8 threads is about 0.4 ms (XGrammar) to 1.9 ms (LLGuidance), below a 10 ms step (estimate from L820 per-request costs).

## Pass 1: C5. Prefix-aware routing with several router replicas and stale state

**Attacks:**
1. Novelty: Narrows - Dynamo PR 19491 measures herding across synced router replicas (19 frontends, 12 decode workers: 48-74% repeat picks vs 8% chance, ITL 42.7 vs 20.9 ms) and fixes it with power-of-d or router_temperature=0.5, but only for the load-only decode stage; the PR states p2c is wrong where cache overlap decides cost [L1717]. SkyWalker uses several LBs only across regions [L1726]. PARK handles delayed load reports, multi-router unclear from the abstract [L1724]. The prefix-aware stage with several routers is not measured.
2. Adjacent work: Narrows - stale-information herding and its fixes are classical: power-of-two with old information [L1713], age-aware load interpretation [L1714], multi-dispatcher JIQ pathologies [L1716], locality-aware dispatch [L1725]. All assume interchangeable servers. What is not ported is the case where cache affinity shrinks the useful candidate set to the few prefix holders.
3. Combination: Survives - the coupling is new: randomization fixes herding by spreading picks, while prefix affinity rewards concentrating them; a random pair seldom contains the prefix holder [L1717]. The conflict appears only when both meet.
4. Simplicity: Open - candidate simple fixes: router_temperature (softmax over the existing cost, works with prefix terms), sticky consistent hashing at the ingress [L1722], CRDT state sync [L1721], or active-passive (current EPP choice) [L1719, L1720]. None is measured on the prefix stage. A simulator answers this cheaply.
5. Scale: Survives - the effect grows with replica count and with clumped arrivals; 19 frontends already show a 2x ITL penalty in the decode stage [L1717].
6. Oracle: Open - decode-stage herding costs 2x ITL [L1717]; the SGLang gateway docs estimate a 10-20% hit-rate drop without radix sync, unmeasured [L1722]. The prefix-stage loss is not bounded by any source.
7. Correctness: Survives - staleness costs only cache misses, not wrong outputs [L1723]; the hard part is a consistency and decision problem (what each replica sees and when), not byte movement; Dynamo's sync is fire-and-forget and drops events when full [L1715].
8. Feasibility: Survives - a calibrated simulator runs on the Mac; real calibration needs a few GPUs (unconfirmed), but the simulator alone can settle the oracle.
9. Relevance: Survives - Gateway API Inference Extension saw degradation at 3 and 5 EPP replicas and chose active-passive [L1719, L1720]; Dynamo plans replica sync for Global Frontends [L1718]; SGLang's gateway leaves radix trees unsynced [L1722].
10. Scoop risk: Open - Dynamo is actively working on this (PR 19491 opened 2026-11-24, DEP 17639, replica-sync fixes) [L1717, L1718]. High risk for the decode-stage version; moderate for the prefix stage.

**Queries:**
- Mitzenmacher "The Useful of Old Information" load balancing stale information herd
- prefix-aware KV cache routing multiple router replicas stale state herding LLM serving
- Join-Idle-Queue multiple dispatchers load balancing
- consistent hashing with bounded loads cache affinity load balancing
- arXiv 2026 decentralized multiple routers cache-aware LLM request routing stale load information prefix cache hit rate
- sglang model gateway router mesh high availability cache-aware routing multiple router instances
- Scalable content-aware request distribution distributed front-ends LARD
- consistent hashing with bounded loads LLM prefix routing KubeAI PrefixHash multiple load balancer replicas
- gh search ai-dynamo/dynamo: "router replica sync", "multiple router replicas", "replica-sync", PRs "replica sync"; llm-d and gateway-api-inference-extension: replicas, active-active, high availability

**Verdict:** narrow to: in the prefix-aware stage (prefill or aggregated), with R=1-16 router replicas sharing prefix events but best-effort load state, how much hit rate and p99 TTFT does herding onto warm backends cost, and which affinity-preserving randomization (temperature, power-of-d among prefix holders, bounded-load hashing, age-aware load interpretation from Dahlin) recovers it? Two Narrows, so this is a rewritten card that must rerun all attacks. MEASURE-FIRST (Simplicity and Oracle Open). Biggest risk: Dynamo ships a fix for this stage before the thesis does.

**Oracle or upside estimate:** estimate: the decode-stage analogue loses 2x ITL at 19 frontends (42.7 vs 20.9 ms) [L1717]; the SGLang gateway estimates a 10-20% hit-rate drop with unsynced trees (unmeasured) [L1722]. No bound exists for the prefix stage; the simulator's first run gives it.

## Pass 1: C9. Where megakernel gains come from at TP>1 under online load

**Attacks:**
1. Novelty: Narrows - offline TP decomposition exists: MPK ablates compute-comm overlap (1.1x at TP4) and launch cost (0.2 ms/token with CUDA graphs) [L1730]; MegaOps shows separate kernels with tile-level overlap reach 1.11x vLLM at TP8 decode while megakernel compilers trail vLLM [L1729]; residency study finds fused GEMM-AllReduce at TP8 slower than separate at 31 of 48 points [L1728]. Remaining: online arrivals, and MoE models.
2. Adjacent work: Survives - persistent-kernel and overlap work is all in the ML-kernel literature itself; no HPC or OS neighbor provides a ready decomposition method for this case beyond standard ablation.
3. Combination: Narrows - for dense models offline, "megakernel at TP" decomposes into known parts (launch, pipelining, comm overlap) with no new constraint [L1729, L1730]. The coupling that is not yet studied is online continuous batching (varying batch shape, prefill pauses) with in-kernel scheduling at TP; Cohere and the vLLM MonoKernel RFC both run prefill and mixed batches as stock kernels [L1732, L1733].
4. Simplicity: Narrows - for dense models the simple baseline (CUDA graphs plus PDL or tile-level overlap of separate kernels) already matches or beats megakernels offline [L1728, L1729]. Not established for MoE at TP8, where MonoKernels give 1.5-2.3x over graph-mode vLLM [L1733].
5. Scale: Narrows - gains shrink with batch size (MonoKernel 2.31x at batch 1, 1.51x at batch 8) [L1733]; MPK and MegaOps test batch up to 16 [L1729, L1730]. The question lives only at small batch.
6. Oracle: Narrows - dense TP8 decode: the whole separate-kernel overlap gain is about 1.11x over vLLM [L1729], so any decomposition splits about 10%. MoE TP8 small batch: 1.5-2.3x undecomposed [L1733]. Only the MoE part has a margin worth decomposing.
7. Correctness: Survives - ordering and memory-fence costs are a real correctness-performance problem (19-73.5 us per step for required ordering) [L1728], not byte movement.
8. Feasibility: Open - needs 2-8 NVLink GPUs; the live MonoKernel results are on MI350X [L1733]. Multi-GPU access unconfirmed. Resource blocker, not a kill.
9. Relevance: Survives - vLLM is standardizing MonoKernel decode paths at TP4-8 with many model PRs; LMSYS runs a TP8 megakernel on GB300 [L1731, L1733].
10. Scoop risk: Open - very high: AMD, NVIDIA and SGLang contributors are shipping TP8 megakernels; a vendor could publish a breakdown at any time [L1731, L1733]. MPK's vLLM backend RFC went stale [L1734].

**Queries:**
- megakernel tensor parallel online serving continuous batching decomposition launch overhead communication overlap 2026
- where does megakernel speedup come from ablation kernel launch removal vs overlap vs CUDA graphs LLM decode
- vLLM SGLang megakernel RFC Mirage persistent kernel integration tensor parallel 2026
- fused GEMM all-reduce overlap tensor parallel decode TPOT gain small batch Flux TileLink comet 2025 2026
- megakernel LLM serving system online request arrivals multi-GPU persistent kernel scheduler 2026 arXiv evaluation SLO
- gh search vllm-project/vllm and sgl-project/sglang: megakernel

**Verdict:** narrow to: for MoE decode at TP4-8 and batch 1-8 under online arrivals, how much of the MonoKernel gain (1.5-2.3x over graph-mode vLLM) does a separate-kernel engine with PDL and tile-level overlap recover, and what remains? The dense-model question is answered offline (gain about 10%, separate kernels match). Four Narrows mean the original card is too broad; the rewrite must rerun all attacks. Compute-blocked (multi-GPU unconfirmed) and high scoop risk; low priority.

**Oracle or upside estimate:** estimate: dense TP8 decode about 1.11x total over vLLM (MegaOps) [L1729], of which comm overlap about 1.1x at TP4 and launch about 0.2 ms per token with graphs (MPK) [L1730]. MoE TP8 small batch: 1.51-2.31x time per token, 1.68x online time between tokens at 8 users (MonoKernel, MI350X) [L1733], not decomposed.


## Pass 1: C10. Do per-node DVFS energy savings survive fleet consolidation?

**Attacks:**
1. Novelty: Kills - DualScale runs exactly the ablation the question asks for: PlaceOnly (instance count and placement at fixed frequency) against placement plus DVFS, on 16 H100 with an Azure trace at 67% and 85% of capacity. DVFS adds about 6% decode energy (range -4% to 20%) and about 15% prefill energy on top of placement. DynamoLLM already jointly controls instance count, TP and frequency on production traces, with single-knob variants (ScaleInst 4.1%, ScaleFreq 19%, joint 35%). throttLL'eM gives a third autoscaling-only versus both comparison inside one node. [L1802] [L1801] [L1803]
2. Adjacent work: Narrows - how consolidation and DVFS combine is an old datacenter question. HP Labs studied DVFS together with consolidation and power-off, but never tested consolidation alone. [L1809]
3. Combination: Kills - the coupling (consolidation pushes instances to high load, where DVFS headroom shrinks) is the specific effect DualScale's PlaceOnly ablation measures, and OpScale reports it at cluster level. Nothing new appears beyond those measurements. [L1802] [L1804]
4. Simplicity: Narrows - consolidation alone gets most of the saving. PlaceOnly gives 37-45% decode and 16-29% prefill, and OpScale beats DynamoLLM+DVFS on cluster power by using fewer GPUs. DVFS is still a 6-15% residual, so the simple baseline does not take all of it. [L1802] [L1804]
5. Scale: Survives - the effect persists at 16 GPUs at 85% load, and DynamoLLM ran it at 11-12 servers. The phenomenon does not vanish at scale; it is already measured there. [L1802] [L1801]
6. Oracle: Survives - the measured residual (about 6% decode, about 15% prefill) is above the card's 5% heuristic. That refutes the card's hypothesis that the residual is small rather than bounding the idea. [L1802]
7. Correctness: Kills - no consistency or recovery problem. It is a control and measurement question. Clock changes take about 23 ms (card, L1018, not reopened). [L1802]
8. Feasibility: Open - one Colab GPU can give a power curve. An 8-instance replay needs a node, and access is unconfirmed. Not a reason to kill.
9. Relevance: Survives - Dynamo has an open DEP (Nov 2026) to let the Planner scale with a power budget while an external controller sets caps. [L1807] [L1808]
10. Scoop risk: Kills nothing alone, but the field is crowded: DynamoLLM, DualScale, OpScale, PALS and the Dynamo DEP. [L1801] [L1802] [L1804] [L1808] [L1807]

**Queries:**
- "does GPU frequency scaling still save energy after autoscaling consolidation LLM inference cluster" (extended)
- "2026 arXiv cluster-level energy controller LLM serving DVFS autoscaling instance count joint optimization" (extended)
- "vLLM OR llm-d OR Dynamo GPU frequency power controller autoscaler energy issue 2026"
- "server consolidation versus DVFS energy proportionality data center consolidation DVFS interplay study"
- Direct opens: DynamoLLM, DualScale, throttLL'eM, OpScale, GreenLLM, Dynamo #17919, PALS, Tolia et al., 2609.11133 (unreadable)

**Verdict:** Kill. DualScale's PlaceOnly ablation and DynamoLLM's joint controller already measure DVFS savings left after consolidation on production-derived traces. The residual (6-15%) answers the card's question. The only setting left is aggregated single-GPU instances at a trace rate that is not time-dilated, which is a configuration change, not a research gap.

**Oracle or upside estimate:** Estimate from L1802: DVFS on top of consolidation saves about 6% decode and about 15% prefill energy at 67-85% load (16 H100, Llama 3.3 70B). Estimate from L1801: instance scaling alone 4.1% and joint 35% versus a static pool over one hour.

## Pass 1: C12. Speculation break-even for fine-grained MoE under expert parallelism

**Attacks:**
1. Novelty: Survives - none of the named threats vary EP degree. 2609.22156 is batch 1 on one A100. 2610.38981 sweeps batch 1-128 over 10 MoE models but uses TP only and has no all-to-all. 2610.34440 sweeps draft length, not batch or EP. XShare measures speculation on one GPU at BS=4 and EP without speculation. EcoSpec stops at BS=8 with no EP. [L1810] [L1811] [L1812] [L1813] [L1814]
2. Adjacent work: Open - no neighbor found that measures how speculative verification interacts with collective communication. The searches turned up only MoE papers. Next action: search HPC speculative-execution and communication-amortization literature.
3. Combination: Survives - EP adds a coupling that TP studies lack. Draft tokens widen the expert union per rank and the all-to-all dispatch volume, and MoESD predicts that EP bandwidth removes the small-batch penalty. That prediction is stated but untested. [L1815] [L1811]
4. Simplicity: Open - the simple baseline is to turn speculation off above a fixed batch threshold, which engines already support as a static setting. Whether a static threshold tuned at EP1 transfers to EP8 is exactly the measurement. Needs the sweep.
5. Scale: Open - the evidence conflicts. SGLang reports MTP +14.2% at 128 requests per rank on 128 H200 under wide EP. EcoSpec reports 0.65-0.69x at BS=8 without EP in an HF prototype. 2610.38981 finds that fine-grained models peak at batch 1. The break-even batch could sit anywhere from 8 to beyond 128 per rank. [L1816] [L1814] [L1811]
6. Oracle: Open - upside ranges from +60% at 2 requests per rank to +14.2% at 128 per rank (SGLang, different clusters). The value of a thesis here is a predictive break-even model, not a speedup. [L1816]
7. Correctness: Narrows - nothing to keep consistent. The work is characterization plus a cost model, not a mechanism, so the contribution is an EP-aware extension of an expert-union cost model. [L1811] [L1812]
8. Feasibility: Open - EP1 is screenable on one GPU (2610.38981 runs Qwen3-30B at TP1 on H100; a Colab 40 GB GPU would need FP8). EP2-EP8 needs a multi-GPU node, and access is unconfirmed. [L1811]
9. Relevance: Survives - production runs MTP under large-scale EP, and SGLang is actively merging speculation-with-parallelism PRs (PP x EAGLE/MTP, #31139, from search results; not opened). [L1816]
10. Scoop risk: High - 2610.38981 (Oct 2026) already has the batch sweep and expert-union model across 10 MoE models, so adding EP is its natural next step. MoESD states the EP prediction. [L1811] [L1815]

**Queries:**
- "speculative decoding MoE expert parallelism batch size per rank break-even all-to-all draft tokens EAGLE MTP throughput" (extended)
- "sglang OR vllm github issue EAGLE speculative decoding expert parallel deepep throughput regression large batch Qwen3-30B-A3B"
- "github sglang issue speculative deepep OR ep-size EAGLE MTP expert parallel performance 2026" (extended)
- "2026 arXiv MoE speculative decoding expert parallelism all-to-all communication verification multiple GPUs scaling study" (extended)
- Direct opens: arXiv 2609.22156 (abs, html), 2610.38981 (abs, html), 2610.34440 (abs), XShare 2602.07265 (abs, html), 2607.12696, MoESD, SGLang MTP blog

**Verdict:** Narrow, MEASURE-FIRST, to this question: "For Qwen3-30B-A3B with EAGLE-3 or MTP, does the break-even batch per rank move with EP degree (EP1, EP2, EP4, EP8), and does an expert-union model like 2610.38981's IPF model, extended with all-to-all dispatch volume, predict the moving break-even within a stated error?" The EP axis is unmeasured. Scale and Oracle stay open and need the sweep. Scoop risk is high.

**Oracle or upside estimate:** Estimate: speculation upside under EP runs from +60% (2 requests per rank) to +14.2% (128 per rank) [L1816]. Without EP, it can drop below 1x by BS=8 in naive engines [L1814]. The break-even batch is unknown, somewhere from 8 to more than 128 per rank.

## Pass 1: C13. When encoder disaggregation pays for multimodal serving

**Attacks:**
1. Novelty: Narrows - EAServe already has a continuous knob between colocated and remote prefill on encode GPUs (offload ratio s). It picks s offline per rate and leaves drifting-load re-estimation untested. HydraInfer picks E+P+D, EP+D or ED+P by trace replay, taking minutes plus a model reload. The NVIDIA blog characterizes the crossover factors qualitatively. 2603.12707 has a closed-form ratio cost model with no load or cache term. Nobody predicts the load crossover or switches online. [L1820] [L1819] [L1821] [L1824]
2. Adjacent work: Narrows - TaiChi moves a single deployment between PD aggregation and disaggregation with sliders. Search results describe HyperFlexis doing load-driven collocated versus disaggregated PD (not opened). What remains specific to the encoder is the encoder-cache hit rate and the embedding-transfer cost. [L1823]
3. Combination: Narrows - a predictive model plus an online switch combines L1824 with TaiChi-style switching. The new constraint is that encoder-cache state and in-flight embeddings must move or be invalidated when topology changes. [L1824] [L1823] [L1817]
4. Simplicity: Open - the simple baselines are strong. The NVIDIA post says a homogeneous disaggregated setup always underperforms a colocated encoder setup, and EAServe's offline s beats vLLM by 1.7x. Online switching has to beat the colocated baseline and offline-tuned s, not just fixed EPD. [L1821] [L1820]
5. Scale: Survives - the crossover is real at production scale: on GB200, EPD loses at concurrency 16, breaks even at 32, and wins at 64-128. [L1817]
6. Oracle: Open - estimate: the vLLM result bounds the throughput gain of picking the right mode at about 6.6-9.5% per GPU at high load, with P90 TTFT 44-47% lower. A perfect switch gains at most the gap between the best and the worst fixed setting at each load level. That gap may fall below a reviewer's margin once colocated and offline-s baselines are included. [L1817]
7. Correctness: Narrows - the only state problem is encoder-cache and embedding ownership during a switch. Otherwise the work is moving bytes over NIXL. [L1817] [L1822]
8. Feasibility: Open - 2 GPUs are needed, and access is unconfirmed. EAServe-style colocation can be screened on one GPU with a small VLM.
9. Relevance: Survives - vLLM (Nov 2026) and Dynamo ship EPD, and the vLLM post tells operators to choose the split by hand. [L1817] [L1822]
10. Scoop risk: High - EAServe names periodic re-estimation as future work, and vLLM has an ongoing design discussion on demand-driven encode. [L1820] [L1817]

**Queries:**
- "adaptive switching between encoder disaggregation and colocated multimodal LLM serving based on load 2026" (extended)
- "vllm OR sglang OR dynamo RFC encoder disaggregation auto scaling encoder workers dynamic E/PD ratio planner multimodal"
- "dynamically switch between prefill-decode aggregation and disaggregation based on load SLO arXiv"
- "cost model predict when vision encoder disaggregation beats colocated serving encode prefill compute ratio embedding transfer encoder cache hit rate"
- Direct opens: vLLM EPD blog, ElasticMM, HydraInfer, EAServe, NVIDIA "When to Use EPD" blog, Dynamo encoder-disaggregation docs, TaiChi, 2603.12707, 2603.26498 (unreadable)

**Verdict:** Narrow (three Narrows, so rewrite from the core): "Under bursty or drifting multimodal load, does adapting EAServe's local-versus-remote offload ratio online, using encode/prefill ratio, embedding-transfer cost and encoder-cache hit rate, beat the best offline-tuned ratio and a colocated-encoder baseline?" Fixed-EPD versus aggregated is already characterized, and the baselines that matter are now colocated encoders and offline-tuned s. MEASURE-FIRST on Oracle and Simplicity.

**Oracle or upside estimate:** Estimate: per-GPU throughput gap between the best and the worst fixed mode is at most about 10% at high load on GB200 (EPD +6.6-9.5% at concurrency 64-128, a loss at 16) [L1817]. TTFT upside is larger (P90 44-47%) [L1817]. Against the offline-s baseline, the oracle gain of online control is unmeasured.


## Pass 1 outcome (lead judge)

| Card | Outcome | Deciding attacks | Evidence |
|---|---|---|---|
| C1 | KILL | Simplicity, Oracle | Bounded prefill-side retention is vLLM's default lease plus prefix cache [L1510]; at measured failure rates the fleet-average oracle is under 1e-4 % of goodput (estimate from [L1516]); checkpoint-restore is covered by [L1501] [L1504] [L1507]. |
| C2 | KILL | Novelty, Combination | CacheScout keeps a waiting parent live and beats TTL on an orchestrator-worker workload [L1609]; TokenCake and TOPAS order branches toward the join [L1611] [L1610]. The problem is real [L1615]. |
| C3 | Narrow to C3' | Scale, Oracle and Simplicity Open | No source measures throughput elasticity of a thinking budget while varying the KV pool [L1604] [L1605] [L1606] [L1601]; two measurements lean toward elasticity near 1 [L1605] [L1606]. |
| C4 | Narrow to C4' | Novelty, Scale, Oracle Narrow | GPU mask path exists [L1701]; XGrammar-2 within 6% at batch 128 [L1704]; vLLM gap 5-27% already at batch 8 [L1706]; a 2x regression came from host staging [L1707]. |
| C5 | Narrow to C5' | Novelty, Adjacent Narrow; Combination Survives | Decode-stage herding measured and fixed by power-of-two in Dynamo, which warns it breaks cache affinity [L1717]; classical stale-information results assume interchangeable servers [L1713] [L1716]; Gateway API chose active-passive [L1719] [L1720]. |
| C6 | KILL | Novelty, Adjacent, Simplicity | Cake already adapts load-versus-compute per request [L1520]; KVStream adapts to shared-tier contention without coordination to 128 GPUs [L1522]; LMCache deadline fallback in PR [L1524]. |
| C7 | Narrow to C7' | Novelty, Simplicity Narrow; Feasibility Open | Deterministic combine merged upstream [L1528]; batch-invariant MoE kernel 0.87-1.03x [L1534]; Detent is TP-only [L1525]. EP2 is already bit-exact, so the minimum test is EP4. |
| C8 | KILL | Adjacent, Combination, Simplicity | Fixed-size recurrent state makes swap trivially cheaper; Stint's cost model covers it [L1618]; engines already offload [L1619] [L1620]. |
| C9 | Deprioritized (not carried) | Four Narrows; Feasibility Open | Dense decomposition answered offline at about 1.11x [L1729] [L1730]; the MoE residue [L1733] needs 4-8 NVLink GPUs and vendors are shipping it. Low thesis fit for this lab (kernel engineering on unavailable hardware). |
| C10 | KILL | Novelty, Combination | DualScale's placement-only ablation measures the DVFS residual after consolidation (about 6% decode, 15% prefill) [L1802]; DynamoLLM controls both [L1801]. |
| C11 | KILL | Adjacent, Combination, Scale | cμ-rule gives about 71% lower mean latency at 364,736 KV tokens and load 0.95 [L1630]; size-based scheduling theory predicts the rest [L1631]. |
| C12 | Narrow to C12' | Novelty, Combination Survive; Scale, Oracle Open | No opened paper varies EP degree [L1810] [L1811] [L1812] [L1813]; production numbers conflict [L1816] [L1814]. |
| C13 | Narrow to C13' | Novelty, Adjacent, Combination Narrow | EAServe has an offline-chosen offload ratio [L1820]; vLLM EPD crossover measured [L1817]; colocated encoders are a strong baseline [L1821]. |

Pass 2 reviews the six narrowed cards below with fresh searches; that review also serves as the rerun of all ten attacks the decision rules require for a narrowed card.

---

# Narrowed cards (input to pass 2)

## C3'. Throughput elasticity of a thinking budget when KV binds

- **From:** C3. **Lens:** L-04 scheduling and admission control, L-05 caching.
- **Existing mechanism:** vLLM and SGLang ship per-request thinking budgets; operators ask for server-wide or effort-mapped ceilings [L1607] [L1608]. Early-exit serving work reports latency or request rate, never the KV pool as a variable [L1604] [L1605] [L1606] [L1601].
- **Problem:** A KV-bound server's request capacity depends on KV-token-steps per request, which grow with the square of output length (P*L + L^2/2). Cutting the tail of L should raise capacity more than it cuts tokens. Two measurements in non-KV-bound or concurrency-capped settings saw elasticity near 1 [L1605] [L1606].
- **Exact gap:** The measured elasticity across KV pool sizes and running-request caps, and which limit holds it to 1.
- **Research question:** On one GPU under continuous batching, when a thinking budget cuts reasoning tokens by X%, does correct-answers-per-GPU-second rise by more than X% when the KV pool binds, compared with the same budget when the pool does not bind and with no budget, at an accuracy drop under a preset tolerance?
- **The answer is no if:** elasticity is within 10% of 1 (heuristic) in every KV-bound setting, or the gain comes entirely from fewer decode steps.
- **Hypothesis:** Elasticity rises toward the closed-form estimate (about 1.8 for P=500, L=8,000 halved) as the pool shrinks, and is capped by max_num_seqs and step-time growth with batch.
- **Cheapest decisive test:** vLLM, Qwen3-4B or 8B reasoning, budgets at 25/50/75% of median length, KV pool sizes chosen so 4 to 64 requests fit, a closed-loop load generator. Measure completed correct answers per GPU-second, preemptions, running batch.
- **Biggest novelty threat:** LASER [L1601], LearnStop [L1606], Dynasor [L1605].
- **Scale risk:** Large-HBM GPUs with few users never bind KV; the effect then disappears.
- **Compute:** Runnable now on one Colab GPU (L4 or A100). Local screening on the Mac with vllm-metal at small pools. Ideal: one H100 80GB. Lower-resource: L4 with Qwen3-4B and an artificially capped pool, which preserves the KV-bound regime. Estimate: 10-20 GPU-hours. Access: Colab now.

## C4'. Where the structured-output TPOT gap comes from

- **From:** C4. **Lens:** L-16 hardware-aware placement, L-04 scheduling.
- **Existing mechanism:** Grammar masks are computed on the CPU and overlapped with the forward pass; vLLM fills them in parallel above 128 requests [L1710] [L1712]. XGrammar-2 stays within 6% of unconstrained at batch 128 [L1704]. vLLM 0.23 shows a 1.05-1.27x slowdown at batch 8-32 [L1706]. A 2x regression came from bitmask staging [L1707].
- **Exact gap:** A decomposition of the gap into mask compute, host plumbing (staging, host-to-device copy, apply kernel) and synchronization, and how each part scales with batch, schema count and TP.
- **Research question:** In vLLM and SGLang at batch 8-512, mixed schemas and TP1-TP4, which component accounts for most of the structured-versus-unconstrained TPOT gap, and does removing it (e.g. preallocated pinned staging, apply fused into sampling) close the gap to under 3% without a GPU grammar engine?
- **The answer is no if:** the gap is already under 3% in current releases at every tested point, or mask compute itself is the dominant part (then Gram2Token answers it).
- **Hypothesis:** Host plumbing, not grammar compute, dominates the remaining gap.
- **Cheapest decisive test:** One GPU, Qwen3-0.6B/1.7B, nsys profiles at batch 8-512 with 1 and 1,000 schemas, structured versus unconstrained.
- **Biggest novelty threat:** Upstream engineering fixes [L1707]; XGrammar-2 [L1704].
- **Scale risk:** If upstream fixes land, the gap disappears and the result is a bug report.
- **Compute:** Runnable now on Colab. TP needs 2-4 GPUs (unconfirmed). Estimate: 5-10 GPU-hours.

## C5'. Herding in prefix-aware routing with several router replicas

- **From:** C5. **Lens:** L-10 load balancing and elasticity, L-05 caching.
- **Existing mechanism:** Prefix-aware routers score backends by cached-prefix overlap plus load. With several replicas, each sees partial in-flight load. Dynamo measured herding in the load-only decode stage (19 frontends: 42.7 versus 20.9 ms ITL) and fixed it with power-of-two or temperature, warning that power-of-two breaks cache affinity [L1717]. Gateway API's EPP degraded at 3-5 replicas and chose active-passive [L1719] [L1720]. SGLang's gateway leaves radix trees unsynced and estimates a 10-20% hit-rate drop [L1722]. Classical stale-information theory assumes interchangeable servers [L1713] [L1716].
- **Problem:** Prefix affinity shrinks the useful candidate set to a few prefix holders; randomization that cures herding spreads picks away from them.
- **Exact gap:** The cost of herding in the prefix-aware stage as replicas grow, and an affinity-preserving way to break it.
- **Research question:** With R=1-16 router replicas sharing prefix events but best-effort load state, how much served prefix-hit rate and p99 TTFT does herding cost relative to one router, and does an affinity-preserving randomization (power-of-d among prefix holders, softmax temperature over the cost, bounded-load consistent hashing, or age-aware load interpretation) recover at least 80% (heuristic) of the single-router result, compared with active-passive and with load-only routing?
- **The answer is no if:** at R=8 the loss versus one router is under 5% in hit rate and p99 TTFT on realistic traces, or temperature alone recovers it.
- **Hypothesis:** Loss grows with R and with hot-prefix skew; power-of-d restricted to prefix holders recovers most of it; temperature trades hit rate for balance.
- **Cheapest decisive test:** Discrete-event simulator with a calibrated step model, N=8-32 backends, R=1-16 routers, sync delay 0-500 ms, on public traces with shared prefixes (Mooncake, agent traces). Then a 4-GPU calibration run.
- **Biggest novelty threat:** Dynamo shipping a prefix-stage fix [L1717] [L1718].
- **Scale risk:** Inverse; grows with R and N.
- **Compute:** Runnable now (simulator on the Mac). Calibration: 4 single-GPU replicas with small models, unconfirmed. Estimate: under 10 GPU-hours.

## C7'. Cost of batch-invariant decode under expert parallelism, by component

- **From:** C7. **Lens:** L-16 hardware-aware placement.
- **Existing mechanism:** vLLM's deterministic combine (fixed-root reduce plus scatter) is merged [L1528]; FlashInfer's batch-invariant MoE kernel runs 0.87-1.03x the best backend on one GPU [L1534]; Detent is TP-only at 1.04-1.17x [L1525]. EP2 is already bit-exact.
- **Research question:** For a fine-grained MoE at EP4-EP8 on one node, what is the TPOT cost of batch-invariant decode split into grouped-GEMM pinning, fixed-order combine (NCCL versus DeepEP) and router, and can the combine cost be removed with an order-independent reduction while keeping bitwise invariance, compared with stock and the vLLM deterministic mode?
- **The answer is no if:** upstream deterministic mode is already within 1.1x of stock at EP4-EP8.
- **Cheapest decisive test:** One 4-8 GPU node, Qwen3-30B-A3B, stock versus deterministic mode, nsys breakdown.
- **Biggest novelty threat:** FlashInfer EP follow-up [L1534], DeepEP deterministic mode [L1531], vLLM trackers [L1526].
- **Compute:** Blocked on compute (4-8 GPUs, unconfirmed). Estimate: 10-20 GPU-hours.

## C12'. Does speculation's break-even batch move with EP degree?

- **From:** C12. **Lens:** L-08 speculative execution, L-16 hardware-aware placement.
- **Existing mechanism:** 2610.38981 sweeps batch 1-128 for ten MoE models with an expert-union model, TP only [L1811]. MoESD predicts EP removes the small-batch penalty, untested [L1815]. SGLang MTP: +60% at 2 per rank, +14.2% at 128 per rank, different clusters [L1816].
- **Research question:** For Qwen3-30B-A3B with EAGLE-3 or MTP, does the break-even batch per rank move from EP1 to EP8, and does an expert-union model extended with all-to-all volume predict it within 20% (heuristic)?
- **The answer is no if:** the break-even batch per rank is the same within noise across EP degree, or the TP-only model already predicts it.
- **Cheapest decisive test:** One 8-GPU node sweep; EP1 screen on one 80 GB GPU (FP8).
- **Biggest novelty threat:** A follow-up to [L1811] adding EP.
- **Compute:** Blocked on compute (8 GPUs). EP1 partly screenable on one 80 GB GPU. Estimate: 20-40 GPU-hours.

## C13'. Online control of encoder offload under drifting multimodal load

- **From:** C13. **Lens:** L-06 resource disaggregation, L-10 elasticity.
- **Existing mechanism:** EAServe picks a local-versus-remote encode ratio s offline per rate [L1820]. vLLM EPD loses at concurrency 16 and wins at 64-128 on GB200 [L1817]. NVIDIA finds colocated encoders beat homogeneous disaggregation [L1821].
- **Research question:** Under bursty or drifting multimodal load, does adapting the offload ratio online from encode/prefill ratio, embedding transfer cost and encoder-cache hit rate beat the best offline-tuned ratio and a colocated-encoder baseline on goodput at a P90 TTFT SLO?
- **The answer is no if:** the best fixed offline ratio is within 5% (heuristic) of the oracle online schedule on a bursty trace.
- **Cheapest decisive test:** Oracle first: measure goodput for each fixed s at each load level on 2 GPUs, then compute the best per-window schedule offline from a bursty trace.
- **Biggest novelty threat:** EAServe's named future work [L1820]; vLLM demand-driven encode [L1817].
- **Compute:** Blocked on compute (2 GPUs). Estimate: 10-20 GPU-hours.

---

# Pass 2 review

Panel (confirmed by T3): Claude Fable 5.1 (claudeAgent), GPT-6.1 Sol (codex), Claude Opus 5.5 at medium effort (claudeAgent). Grok 4.7 (cursor) failed with a usage-limit error and was dropped, so the panel has two vendors, not three. Full reviews: `pass2/fable-5-1.md`, `pass2/gpt-6-1-sol.md`, `pass2/opus-5-5.md`. Every new source the reviewers cited was reopened by a fresh subagent on this session's behalf and added as L1901-L1942; claim-by-claim grades are in `pass2/verification.md`. Four reviewer claims were not supported by their pages and are not used below (Fable on #49919 fixing the root cause, Fable on the Neuron root URL, Fable on "3.25 accepted tokens per step", Opus on L1707's URL).

Reviewer rankings: Opus C5' > C3' > C13' > C4' > C12' > C7'. Sol C5' > C12' > C13' > C3' > C7' > C4'. Fable C5' > C3' > C12' > C7' > C13' > C4'. All three put C5' first.

## Pass 2: C3'

- **Merged rejection (all three models):** The mechanism is known. Lower KV residency per request raises the admitted batch and throughput more than proportionally, and KV-compression serving papers already measure it: ThinKV batch 13 to 290 for 15.8x throughput [L1904], AbridgeKV 1.05x / 1.38x / 2.43x at batch 1 / 8 / 32 with a 3.54x smaller cache [L1906], ReasonAlloc max batch 4 at 8K to 2 at 16K on an RTX 4090 [L1905]. A queueing simulator predicts output-length elasticity of goodput [L1933]. A thinking budget differs from a max_tokens cap only in accuracy (Opus, Fable).
- **Answered?** Partly. No source varies a thinking budget together with the KV pool [L1601] [L1605] [L1606]. The measured near-1 elasticity at concurrency 16 [L1606] against the closed-form 1.8 is a live disagreement. On frontier hardware with compressed KV, KV may not bind at all [L1939], and decode caps change the deployed workload [L1901].
- **Sol's definitional point (accepted):** define elasticity as log(throughput ratio) / log(token ratio), and model KV-token-seconds, not KV-token-steps, because step time grows with batch.
- **Outcome:** MEASURE-FIRST, low thesis fit. A result that matches the model is a confirmation. It becomes a thesis only if the measurement departs from the model for a fixable scheduler reason (Opus, Fable). Gap confidence low.

## Pass 2: C4'

- **Merged rejection (Opus, Fable; Sol narrows):** Upstream is doing the decomposition in public. #49013 bisected a 2x gap to the bitmask staging rewrite [L1925]; PR #61456 measures mask fill at about 25% of the decode step at batch 64 with guidance and cuts it 62% [L1930]; plain requests pay +7-42% TPOT in shared batches because any structured request makes the batch synchronous [L1910]; TensorRT-LLM's llgtrt puts overhead "mostly" in the apply kernels at 1-3% [L1920]; AWS Neuron reports near-zero per-token overhead [L1912]. The card's "no" condition (mask compute dominant) is met at batch 64 in vLLM.
- **Answer:** The verifier found #49013's own fix did not resolve the reporter's case and #62442 remains open [L1929] [L1707]. That makes the residue an open engine bug, not a research question.
- **Outcome:** KILL (Novelty and Simplicity). Kept as a lab measurement if structured output becomes relevant.

## Pass 2: C5'

- **Merged rejection (all three models):** Fixes exist and the rest is a knob study. Ray merged atomic select-and-reserve with best-effort broadcast to peer ingress replicas for exactly this herding [L1923]; bounded-load consistent hashing [L1913] and DualMap's two-hash choice [L726] give every router replica the same candidate set by construction; Dynamo ships temperature and replica sync [L1717] [L1715] and removed power-of-two in v1.7.0 [L1918]. Scoop risk is high (Dynamo, Ray, llm-d).
- **Answer, with sources:** No opened source measures prefix-hit rate or p99 TTFT against router replica count in the prefix-aware stage. Ray's PR shows only a more even spread and lower p50 TTFT over 8 replicas [L1923]. Dynamo's sync drops the newest event under queue pressure [L1914]. llm-d still runs one router because active-active replicas would each see half the load [L1921]. Hash-based candidate sets lose precision when eviction changes who holds a prefix, which event-based routers track (Opus); that crossover is untested.
- **New threat to relevance (Fable, verified):** In a simulated 8-replica test, prefix affinity alone already put 31-32.5% of requests on one replica under Zipf prefixes, but on the Mooncake agent trace "the router did not matter" [L1936]. The upside may vanish on real traces.
- **Outcome:** Narrow to C5'' (below). MEASURE-FIRST. Simplicity and Oracle stay Open.

## Pass 2: C7'

- **Merged rejection (Opus, Fable):** The vLLM team published the decomposition at DP8/EP8. Consistent decode started 33% slower, about 83% of it from non-overlappable low-latency communication, and with matched transport it ended 3.2% faster than the baseline, with the expert merge local in FP32 slot order [L1938]. TP>1 is not supported yet [L1938]. DeepInfer ships batch-invariant inference [L1919].
- **Outcome:** KILL (Novelty). The residue (TP>1 with EP, cross-node) needs 8+ GPUs and upstream is moving on it.

## Pass 2: C12'

- **Merged rejection (all three, as "incremental"):** EP is one more parameter in an existing expert-union cost model; the Cohere-authored sweep shows target efficiency rising with TP and precision for Qwen3-30B [L1811]. Production recipes already validate spec x EP x DP and note acceptance thins at large batch [L1924]; draft communication offsets wide-EP gains at DEP32 [L1939]; MTP speedup falls from 2.11x to 1.25x with concurrency on 8 MI300X [L1935].
- **Answer:** No opened source varies EP degree with speculation on and off (all three agree).
- **Outcome:** MEASURE-FIRST, blocked on compute (one 8-GPU node), low thesis fit (characterization), high scoop risk. Not the dossier survivor.

## Pass 2: C13'

- **Merged rejection (all three):** Online control is ordinary feedback control (Sol); EAServe's offline knob [L1820] leaves little throughput room; reactive scaling exists [L1934]; Dynamo's encode-planner design used the r = T_e(1-hit)/T_p signal and was closed as completed [L1917]. The fixed-mode oracle gap is about 10% at high load [L1817].
- **Outcome:** KILL (Novelty, Oracle).

---

# Post-pass-2 card

## C5''. Router replicas versus a shared routing view: what herding costs in prefix-aware routing, and which design avoids it

- **From:** C5' plus the pass-2 reviewers' baselines. Not re-reviewed by a separate pass-2 round; it adds baselines and a relevance condition to C5' without changing its core question.
- **Lens:** L-10 load balancing and elasticity, L-05 caching.
- **Research question:** With R = 1-16 router replicas over N = 8-32 backends, does prefix-aware routing lose at least 10% p99 TTFT or 5 points of served prefix-hit rate (heuristics) relative to one router, on at least one real shared-prefix trace, under the strongest multi-replica designs (event-based routing with replica sync and tuned temperature, select-and-reserve broadcast, two-hash and bounded-load hashing), and does any one design recover at least 80% of the single-router result across sync delay and eviction churn?
- **The answer is no if:** at R = 8 the best tuned multi-replica design is within 5% of one router on p99 TTFT and within 2 points of hit rate on every trace, or the loss appears only on synthetic Zipf prefixes.
- **Key separation (Sol):** report served cached tokens and TTFT separately; herding can keep hit rate while destroying TTFT.
- **Compute:** Runnable now as a simulation on the Mac. Calibration: one Colab GPU gives one replica's step model; 4-8 single-GPU replicas for a live check are unconfirmed.
