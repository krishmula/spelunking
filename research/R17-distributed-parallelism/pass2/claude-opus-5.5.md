# R17 pass 2: hostile review of Part 1 (C01', C02', C03', C04', C06', C09', C11')

I had `WebSearch` and `WebFetch`. I read the brief, Part 1 of `candidates.md`, the adversarial checklist, and the ledger rows the cards cite. I followed the reading limits and wrote no files.

**Overall:** Four cards die: C03', C04', C06' and C09'. Three survive only in narrowed form: C01', C02' and C11'. The one I would fund is a narrowed C02', which needs only a laptop.

The two most damaging new sources are:
- **AMD's MORI-IO guide (published 2026-12-24).** It is a real two-node measurement of KV transfer sharing network cards with EP16 decode. It answers C09' "no".
- **ROCm InferaSim (2026-11).** It already compares short calibration against a planner, with ranking and regret scores and two-node projection. That narrows C11' to almost nothing.

A third point cuts across C01'. Llumnix's own fragmentation numbers (ledger L7, a part the ledger does not record) cap how much memory is stranded across replicas.

---

## C01'. How much of TP's lead is KV room stranded in separate replicas?

**1. Shortest rejection.** Llumnix already measured stranding across replicas on real GPUs. Load-balanced dispatch left 7.9% of cluster memory stranded on average, and request migration cut it to 0.7%. So "better routing without collectives" is answered, and the remaining stranding is far below the card's 5% margin. A selector that picks among three layouts loses to simply measuring all three.

**2. Attacks**
1. **Novelty: Narrows.** L7 (Llumnix) measures cross-instance fragmentation and recovers it by migration. NanoCP (ledger) shows "substantial aggregate free memory often coexists with a non-empty head-of-line queue" in vLLM 32DP. Neither compares against a TP layout at matched KV room. That comparison is the only new part.
2. **Adjacent work: Narrows.** This is classic resource pooling and external fragmentation. Llumnix itself frames it as packing versus spreading in VM and big-data scheduling. Migration is the known fix.
3. **Combination: Survives, weakly.** TP couples pooling with collective cost. Separating the two is a real measurement, but it is not a mechanism.
4. **Simplicity: Kills the selector framing.** On 4 GPUs there are three layouts. FleetSieve (L580) certified a full TP{2,4,8} decision in 22,200 GPU-seconds, about 6.2 GPU-hours, using 300-second cells. "Just measure" costs less than building the stranding term.
5. **Scale: Narrows.** Stranding is roughly one request's worth per replica, so it shrinks as requests per replica grow.
   - Assume a dense GQA model with 36 layers, 8 KV heads, head dimension 128, BF16. That is about 144 KiB per token. This is my assumption, not a fetched config.
   - About 60 GB free per GH200 then holds about 400K tokens, or about 50 requests of 8K.
   - Stranding at that size is on the order of 2% or less. It matters only with 100K+ contexts or an artificial KV cap, and the card's design depends on that cap.
6. **Oracle: Kills the 5% selector claim; the residual stays open.** Llumnix's case study gives 7.9% average fragmented memory under balanced dispatch and 0.7% with migration. Free migration therefore bounds the stranding term near 1% of memory. Even without migration, 7.9% of memory is a ceiling on capacity lost, not on goodput.
7. **Correctness: Narrows.** vLLM's built-in DP is not independent replicas. "Two TP=2 instances delivered 7-13% less than twice the throughput of a single TP=2 instance", because DP instances all-reduce batch sizes and pad (Neurocomputing 2026, below). Running replicas in vLLM DP mode would count padding cost as stranding.
8. **Feasibility: Survives.** It runs on one DeltaAI node. The balance is unconfirmed.
9. **Relevance: Narrows.** The premise holds only when KV heads are at least the TP width.
   - For MLA models TP copies the KV: "The latent KV is copied onto every GPU rather than sliced" (ROCm GLM-5.3 blog). DP8+EP8 there held 5.75× TP8's pool.
   - Moebius notes Qwen3-235B's four KV heads halve TP capacity at eight ranks.
   - So the "TP wins by pooling" question applies to dense GQA models only.
10. **Scoop risk: Low** for the exact comparison. The neighbourhood (NanoCP, EvoDP, TokenLake) is active.

**3. New sources** (not in the ledger, or new content from a ledger row)
- **Llumnix, OSDI 2024 (L7; this content is not in the ledger row).** https://arxiv.org/html/2406.03243v1
  - Quote: "The average values during this period are 0.7% and 7.9% for Llumnix and INFaaS++ respectively (92% reduction)".
  - Proves: stranding across replicas is measurable and migration nearly removes it.
  - Does not prove: anything versus TP, or anything on NVLink or Hopper. It ran on A10 GPUs.
- **"Understanding quantization trade-offs in LLM serving", Neurocomputing, 2026.** https://doi.org/10.1016/j.neucom.2026.135716
  - Quote: "Two TP=2 instances delivered 7-13% less than twice the throughput of a single TP=2 instance measured in the same runs."
  - Proves: vLLM DP mode carries a 7–13% synchronization and padding confound.
  - Does not prove: what stranding costs.
- **ROCm blog, "Parallelism for Long-Context Serving: GLM-5.3-Flash on MI300X", 2026-11-11.** https://rocm.blogs.amd.com/artificial-intelligence/glm53flash-mi300x-vllm/README.html
  - Quote: "The latent KV is copied onto every GPU rather than sliced."
  - Proves: TP's KV advantage reverses for MLA models.
  - Does not prove: anything about GQA dense models.

**4. Queries**
- "data parallel replicas vs tensor parallel KV cache fragmentation separate pools preemption LLM serving 2026"
- "KV cache fragmentation across instances data parallel load imbalance preemption pooling router … replicas vs single pool"
- "tensor parallelism versus data parallelism equal KV cache capacity controlled experiment pooled memory benefit decomposition vLLM 2026"
- I also fetched Llumnix in full.

**5. What would change my mind.** A run at matched KV with independent engines where Llumnix-style migration still leaves TP ahead by 5% or more in goodput, at loads below the TP knee.

**6. Compute**
- **Ideal:** one 4×GH200 node. That is 3 layouts × 3 conditions (uncapped, capped, capped with migration) × 3 loads × 2 repeats × 5 minutes, which is 4.5 node-hours or about 18 GPU-hours (±50%).
- **Smaller, keeping the effect:** a laptop queue simulation fed with measured step tables, plus 2 validation points (about 4 GPU-hours). The effect is a scheduling effect, so simulation keeps it.

**7. Verdict: Narrow, measure-first.**
- **Smaller question:** "With a dense GQA model (KV heads ≥ 4), KV blocks capped equal across 4×TP1, 2×TP2 and TP4, replicas run as independent engines behind fresh least-KV routing and behind Llumnix-style migration, how much of TP's goodput lead remains?"
- **"No" result:** with migration, the replica/TP gap at matched KV is under 5% at every load below the knee.

---

## C02'. Is online layout switching worth its pauses on hours of public traffic?

**1. Shortest rejection.** Moebius already switches in 0.2–0.4 s on a single scalar (in-flight count), and is "bounded below by the better feasible static layout". With pauses that cheap, a calibrated threshold policy is near the hindsight optimum by construction. That leaves little room for 10% more. The result also depends on the trace rate scale and the TPOT target chosen, both of which the experimenter controls.

**2. Attacks**
1. **Novelty: Narrows.**
   - Moebius (L3) plots switch points on the Azure 2024 trace (its Fig. 1b) but evaluates end to end only on a 375 s synthetic trace.
   - DynamoLLM (ledger) reshards TP every ~5 minutes on week-long Azure traces with an "Overhead Table" charged, but for energy.
   - PipeLive (L103, per the ledger, not re-opened) compares oracle-like windowed switching with the best static split.
   - ReMP picks one layout per request rate ("At each model–rate pair, ReMP retains the layout with the highest output throughput"), not online.
   - No source I opened gives a costed hindsight bound for goodput on contiguous multi-hour public traces.
2. **Adjacent work: Narrows.** Shen et al. 2026 give a switching-aware fluid oracle that "provably upper-bound[s] any online policy" for configuration selection, with parallelism among its examples. It is tested only on Alibaba CPU/memory traces.
3. **Combination: Survives.** The new constraint is SLO-share under coupled KV feasibility. Moebius must stay in EP when the live KV does not fit TP.
4. **Simplicity: Open, leaning Kills against Moebius.** The rival to beat is not the best static layout but Moebius's threshold policy, which already beat static oracles by 1.16–1.25× on RL rollouts.
5. **Scale: Narrows.**
   - Bursts are short: 47% of the time, about 2.3 s each (TokenScale, L40).
   - A pause of 0.2–0.4 s with a 5 s cooldown cannot follow 2.3 s bursts.
   - At fleet scale a router smooths per-replica load.
6. **Oracle: Open; arithmetic below.**
   - Take Moebius's 1.5× speed ratio and assume switching is free.
   - If a fraction \(f\) of work lies on one side of the crossover, the best static layout reaches \(\max(f + (1-f)/1.5,\; f/1.5 + (1-f))\) of switching throughput.
   - The bound is 20% at \(f = 0.5\), 11.1% at \(f = 0.3\), and 9.1% at \(f = 0.25\).
   - So a 10% gain over the best static layout needs about 30–70% of work on each side, and that is before comparing with Moebius's own policy.
7. **Correctness: Narrows.** A single-instance replay scales the trace's arrival rate, and the scale factor decides how often the crossover is crossed. In Moebius the quiet-period TPOT is 37 ms on TP versus 52 ms on EP, so any TPOT target between those two decides the result alone. Both knobs must be pre-registered.
8. **Feasibility: Survives.** The bound runs on a laptop.
9. **Relevance: Survives.** Moebius: "Production LLM traces exhibit bursty arrivals separated by long quiet periods".
10. **Scoop risk: High.** Moebius, Flying Serving, ReMP, Shift Parallelism and PipeLive all appeared in 2026. Any of them could add a trace-hindsight section.

**3. New sources**
- **Shen, Xu, Glynn, Ye, Jaillet, "A Two-Layer Framework for Joint Online Configuration Selection and Admission Control", arXiv 2602.07663 (2026 by id).** https://arxiv.org/html/2602.07663
  - Quote: "We introduce a switching-aware fluid oracle that accounts for the value of mixing configurations over time, provably upper-bounding any online policy."
  - Proves: the bound method exists.
  - Does not prove: anything about LLM traces, measured pauses or SLOs.
- **Moebius (L3; this content is not in the ledger row).** https://arxiv.org/abs/2606.26607
  - Quote: "leaving Moebius bounded below by the better feasible static layout". Also: policy "fixes $T_{h}=256$ and cooldown $C=5\,$ s", and "On the 375 s bursty trace Moebius switches four times."
  - Proves: the rival is strong and cheap.
  - Does not prove: a gain on a multi-hour real trace.
- **ReMP (L267; full text, where the ledger row is abstract-level only).** https://arxiv.org/html/2606.18741
  - Quote: "At each model–rate pair, ReMP retains the layout with the highest output throughput."
  - Proves: its "dynamic" result is per rate, not online.
- **DynamoLLM (in the ledger; new detail).**
  - Quote: "At every epoch (e.g., every 5 minutes), the pool manager decides how to split the assigned $N$ GPUs".
  - Proves: costed TP resharding on Azure traces exists, for energy.

**4. Queries**
- "hindsight upper bound dynamic parallelism reconfiguration LLM serving traces switching cost 2026 arXiv"
- "LLM serving trace burstiness load variation minute timescale Azure LLM inference trace … phase duration"
- I also fetched Moebius and ReMP in full.

**5. What would change my mind.** A hindsight bound of 10% or more over Moebius's threshold policy on Azure Code, Azure Conversation or BurstGPT, holding across a pre-registered grid of rate scales and SLO pairs.

**6. Compute**
- **Bound:** laptop only, using Moebius's published latency curves. Uncertainty comes from curves taken from a different system.
- **Step tables:** for a 4×GH200 MoE model, 2 layouts × 8 batch sizes × 2 context lengths × about 3 minutes, which is about 6.5 GPU-hours.
- **Optional validation:** a 1-hour trace slice on 3 systems, about 12 GPU-hours. This needs a switching implementation, and whether Moebius code is available is unknown.
- **Open risk:** whether a TP/EP crossover even exists on 4 GH200 for a MoE model that fits.

**7. Verdict: Narrow, measure-first.**
- **Smaller question:** "On Azure 2024 and BurstGPT, replayed at rate scales that put median in-flight count within 2× of the measured crossover, what is the hindsight-optimal SLO-attainment gain over Moebius's calibrated threshold, charging 0.2–0.4 s pauses?"
- **"No" result:** under 5% in every cell of the pre-registered grid.

---

## C03'. Predict the best scaling fix at an unmeasured GPU count

**1. Shortest rejection.** Fitting on TP1 and TP2 to predict TP4 means one held-out width and three fixes. That gives no statistical power to separate two methods by 5 points, and the card admits the decisive test needs hardware the project does not have. The causes in L588 are host contention and tile-padding cliffs. Replay cannot extrapolate host contention, and padding cliffs are measured directly by running the target shard shape on one GPU.

**2. Attacks**
1. **Novelty: Narrows.** Charon (L384) does what-if analysis for inference. Training-side replay with validated interventions exists (L632, L633, L635). Nobody I found validates fix rankings at a held-out inference TP width.
2. **Adjacent work: Narrows.** Daydream, dPRO, MGraph and Coz-style causal profiling exist. Porting them to an inference engine is mostly engineering.
3. **Combination: Survives, weakly.**
4. **Simplicity: Kills.** In L588, the TP8 MoE regression came from `K = 2880/TP` padding: 360 pads to 512 at TP8. That is a single-GPU kernel fact you can time at the target shape without the target width. Host stalls were found with a control rerun. "Microbenchmark the shard shape plus a repeat run" covers both causes.
5. **Scale: Kills on available hardware.** The card says the surprises appear at TP8. DeltaAI tops out at TP4 per node, with direct NVLink and no switch.
6. **Oracle: Open.** At TP4 on GH200 the total recoverable loss may sit within run-to-run noise. L87 reports TP8 21% below 2× TP4, but that is an 8-GPU result.
7. **Correctness: Narrows.** Charon itself says "network communication jitter, dynamic congestion, and data-dependent kernel execution randomness introduce stochastic behaviors" it does not model. Host-contention fixes are exactly that.
8. **Feasibility: Kills the decisive version.** No eight-GPU switched node is confirmed.
9. **Relevance: Survives.** L588 is a real misattribution.
10. **Scoop risk: Medium** (Herschel L593, Koi).

**3. New sources**
- **Koi, arXiv 2610.24355, 2026.** https://arxiv.org/html/2610.24355
  - Quote: "It represents inference behavior as a fixed causal graph linking decisions (e.g., accelerator, parallelism), runtime mediators (e.g., KV-cache pressure, communication overhead), and outcomes".
  - Proves: causal what-if planning for inference exists at fleet level.
  - Does not prove: kernel-level fix ranking at a held-out TP width.
- **L588 (new reading).** Quote: "the MoE block took 4,363 us at TP4 and 4,466 us at TP8, about 2.4% slower".
  - Proves: the TP8 regression was a shard-shape kernel effect.

**4. Queries**
- "what-if analysis LLM inference tensor parallel scaling predict optimization speedup dependency graph 2026"
- "causal profiling what-if LLM inference serving predict benefit of optimization before implementing critical path tensor parallel 2026"
- I also fetched L588 and Charon.

**5. What would change my mind.** Access to two or more eight-GPU switched nodes, and at least 10 fix-by-width cases where the shard-shape microbenchmark ranks fixes wrongly.

**6. Compute.** Screening needs 15–30 GPU-hours on one node, but it cannot decide the question. The decisive version needs an 8-GPU switched node, which is unavailable.

**7. Verdict: Kill.**

---

## C04'. A slightly slow GPU in a wide EP group: shift, eject or ignore?

**1. Shortest rejection.** Even with perfect load shifting, the gain over the better of eject and ignore is at most \((1-x)/(W-1)\), where \(x = s/(1+s)\). That is at most 6.3% at EP16 and at most 3.2% at EP32, before charging attention work that cannot move off the slow rank. The shifting mechanism itself already exists in ViBE's recalibration and vLLM's latency-penalized EPLB.

**2. Attacks**
1. **Novelty: Narrows.**
   - ViBE (L227) "supports lightweight recalibration under workload/performance drift".
   - vLLM RFC #27774 (L654) penalizes slow experts by latency.
   - RFC #27908 then automatically scales down "When failures persist beyond a threshold".
   - The shift-then-eject ladder exists. Only the 5–15% threshold is new.
2. **Adjacent work: Narrows.** Guard (L656) uses tiered defer-or-eject for training.
3. **Combination: Kills.** It is A (speed-aware placement) plus B (eject). The arithmetic below settles the choice in closed form.
4. **Simplicity: Narrows.** The rival "send fewer requests to the slow rank" alone recovers the unshiftable attention share.
5. **Scale: Kills at EP32.** The ceiling is 3.2%, below the card's 5%.
6. **Oracle: Kills as posed.** Normalize to W ranks of speed 1 and let \(x = s/(1+s)\).
   - Ignore gives \(W(1-x)\). Eject gives \(W-1\). Perfect shift gives \(W - x\).
   - When \(x > 1/W\), the gain is \((1-x)/(W-1)\).
   - EP16 with \(s\) = 6.7–15%: 6.3% down to 5.8%. At \(s\) = 5%, ignore is the better simple choice and the gain is 4.7%.
   - EP32: at most 3.2%.
   - With DP attention left on the slow rank, the real gain falls below the 5% margin unless requests are also rerouted, and that is the simple rival.
7. **Correctness: Survives.** It is ownership plus data movement, both handled by EPLB.
8. **Feasibility: Open.**
   - DeltaAI could run EP16 across 4 nodes over Slingshot, though not inside one NVLink domain.
   - Power capping on a shared cluster is unconfirmed. An injected co-running kernel could emulate the slow GPU.
9. **Relevance: Survives.** FaultSense (L652) reports gray stragglers.
10. **Scoop risk: Medium.** MigMoE, RankCast and Cov-EPLB are all 2026.

**3. New sources**
- **vLLM RFC #27908, "Fault-Tolerant Expert parallelism phase 2 (recovery)", 2025–2026.** https://github.com/vllm-project/vllm/issues/27908
  - Quote: "When failures persist beyond a threshold, the system automatically triggers scale-down (remove failed ranks) followed by scale-up (restore capacity)".
  - Proves: an eject-after-shift policy exists in a design.
  - Does not prove: it handles 5–15% slowdowns. Its threshold is 3× the median.
- **MigMoE, ICPP 2026.** https://dl.acm.org/doi/10.1145/3832810.3832811
  - Quote: "improving throughput by up to 56.4% and 68.4%, respectively, while alleviating stragglers".
  - Proves: migration-based straggler relief.
  - Does not prove: anything about stragglers caused by hardware rather than routing.

**4. Queries**
- "straggler GPU expert parallel MoE inference slow rank eject or rebalance experts 2026"
- "vLLM RFC fault-tolerant EPLB unhealthy experts latency median quarantine GPU"

**5. What would change my mind.** Evidence that a slowdown in production lasts long enough and is unequal across kernels, so that the slow rank is slow at MoE but not attention, breaking the uniform-\(s\) model.

**6. Compute.** The model runs locally. The decisive test is 16 GPUs × about 2.5 hours, about 40 GPU-hours, which is over the balance.

**7. Verdict: Kill.**

---

## C06'. When does a bandwidth model pick too many GPUs for quantized weights?

**1. Shortest rejection.** A bandwidth-plus-collective model gives a floor on step time, and measured step time is always at or above that floor. So the model errs toward too few GPUs, not too many. Measured data also point the other way: on 4×H100, 4-bit weights favoured TP4 over two TP2 replicas. With three widths, measuring all of them costs a few GPU-hours.

**2. Attacks**
1. **Novelty: Kills the original sweep gap.** The Neurocomputing 2026 paper sweeps format against TP versus DP split with engine and GPU fixed. L621 provides GB300 FP8/NVFP4 at TP1/2/4.
2. **Adjacent work: Survives.** Not relevant.
3. **Combination: Kills.** It is roofline plus kernel timing, which is standard practice (Floor First, L579).
4. **Simplicity: Kills.** "Just measure every width" is three or four runs. L621's public data allows a retrospective answer with zero GPU-hours.
5. **Scale: Survives.**
6. **Oracle: Kills.** The selector can only drop from TP2 to TP1 or from TP4 to TP2. "Halve the count without missing the target" requires the model to have over-provisioned, which a floor cannot do unless it is deliberately derated.
7. **Correctness: Kills.** The card misreads L588. "The net TP8 benefit came from attention, not from the MoE block", and TP8 "pulls ahead in single-instance throughput at concurrency 8 and above". Only the MoE block got 2.4% slower.
8. **Feasibility: Survives** (about 5 GPU-hours).
9. **Relevance: Narrows.** GH200 has no FP4.
10. **Scoop risk: Not applicable.**

**3. New sources**
- **"Understanding quantization trade-offs in LLM serving", Neurocomputing, 2026.** https://doi.org/10.1016/j.neucom.2026.135716
  - Quote: "For FP8 and INT8 (SQ), TP=2, DP=2 gave 4.3% and 3.2% higher saturation throughput than TP=4, respectively. For GPTQ and AWQ … TP=2, DP=2 gave 7.6% and 6.9% lower throughput than TP=4."
  - Proves: precision changes the best split, and 4-bit weights do not push toward fewer GPUs.
  - Does not prove: anything at a fixed step-time target. It measures saturation throughput.

**4. Queries**
- "quantization changes optimal tensor parallel degree W4A16 FP8 BF16 TP1 TP2 TP4 decode latency sweep same GPU vLLM 2026"
- I also fetched L588 and the L621 page.

**5. What would change my mind.** A case where a calibrated bandwidth model, with no hand-chosen derating, predicts a step time above the measured one.

**6. Compute.** 3 precisions × (1+2+4) GPUs × 7 batch sizes × about 1 minute is about 2.5 GPU-hours, about 5 with overhead. A retrospective on L621 needs zero.

**7. Verdict: Kill.**

---

## C09'. What is left of link contention after small chunks and network priorities?

**1. Shortest rejection.** AMD measured exactly this on two nodes: EP16 vLLM decode with KV writes sharing the network cards.
- Bounding in-flight bytes to 2 MiB kept the decode step at +0.3–0.5%.
- A separate traffic class kept it at +0.1–0.7%.
- "Pacing that keeps large batches" was "Not effective".

That is the card's "no" answer.

**2. Attacks**
1. **Novelty: Kills on mean step time; Narrows for p99.**
   - MORI-IO guide: 16 MiB batches with 2 in flight in EP's class gave +12.2%. In DSCP 0 that fell to +0.1%. With 2 MiB batches and 1 in flight, it was +0.3%.
   - Under 2:1 incast, using both fixes together gave "no retransmissions, EP +0.7%".
   - The gap left: its metric is the average step. It notes bursts made "4 of 19 steps … 6% to 18% longer" at the default settings.
2. **Adjacent work: Kills.** IETF BMWG test 7.4 defines this exact measurement: "Report the contention penalty as the ratio of contended P99 to isolated P99". Mooncake RFC #2568 maps KV, EP and control traffic to traffic classes.
3. **Combination: Kills.** It is chunking plus QoS, both shipped.
4. **Simplicity: Kills.** Bounding bytes in flight is a configuration change.
5. **Scale: Narrows.** The measurement is RoCE on AMD Pollara, not Slingshot.
6. **Oracle: Kills.** From the measured residuals, the most that deadline-aware pacing could add is under 1% of mean step time.
7. **Correctness: Survives.** It is purely data movement, which existing transports handle.
8. **Feasibility: Open, leaning blocked.**
   - On Slingshot, the launcher decides which traffic classes a job may use (fi_cxi(7)).
   - Two-node access is unconfirmed.
9. **Relevance: Survives.**
10. **Scoop risk: Already scooped** (2026-12-24).

**3. New sources**
- **AMD MORI-IO guide, "Sharing NICs with MoRI EP", 2026-12-24.** https://rocm.github.io/mori/MORI-IO-GUIDE.html
  - Quote: "| 2 MiB batches, 1 in flight | 26 | +0.3% |". Also: "Not effective. Pacing that keeps large batches."
  - Proves: small in-flight bounds and traffic classes neutralize KV-versus-EP contention on a real two-node cluster.
  - Does not prove: p99 per step, expert weight moves, or Slingshot.
- **IETF draft-calabria-bmwg-ai-fabric-inference-bench-05, 2026-10-08.** https://datatracker.ietf.org/doc/html/draft-calabria-bmwg-ai-fabric-inference-bench
  - Quote: as in attack 2.
  - Proves: the measurement is being standardized.
- **Mooncake RFC #2568.** https://github.com/kvcache-ai/Mooncake/issues/2568
  - Quote: "allowing callers to express *application semantics* (KV-cache transfer vs. EP all-to-all vs. control-plane RPC)".
- **libfabric fi_cxi(7).** https://ofiwg.github.io/libfabric/main/man/fi_cxi.7.html
  - Quote: "A CXI service is a software container which defines a set of local CXI resources, VNIs, and Traffic Classes which a libfabric user can access."
  - Proves: Slingshot traffic class choice is gated by the launcher.

**4. Queries**
- "interference expert parallel all-to-all KV cache transfer same NIC disaggregated MoE decode p99 measurement RDMA traffic class priority 2026"
- "Slingshot 11 traffic classes user selectable libfabric FI_CXI tclass low latency NCCL"

**5. What would change my mind.** The p99 per-step penalty under 2 MiB bounds plus traffic classes exceeding 5% with expert weight moves added, on Slingshot.

**6. Compute.** 2 nodes × 4 GPUs × 12 conditions × 10 minutes is about 16 GPU-hours, plus admin help for traffic classes.

**7. Verdict: Kill.** The leftover p99 check is a measurement note, not a thesis.

---

## C11'. Does five minutes of measurement beat a layout planner across nodes?

**1. Shortest rejection.** ROCm InferaSim already scores anchored calibration (11 anchors, 9.1 GPU-hours) on ranking and regret against measured truth, beats Vidur heavily, and projects two-node layouts from single-node anchors. Building the ground truth the card needs costs more than the project's whole balance.

**2. Attacks**
1. **Novelty: Narrows heavily.**
   - InferaSim: top-1 pick "the measured best in 73% of sets and within 0.2% of the best in nine of ten". Two-node: "24 two-node pipelines of 2–16 GPUs: 11.6% TPOT". Vidur "median errors are 34%, 40% and 40%" against 14%, 7.2% and 7.4%.
   - OmniPilot reports 95% top-1 accuracy and 0.003 regret.
   - What is left: TP or EP spanning nodes on NVIDIA over a network that is not flat. InferaSim's two-node cases are pipeline-only.
2. **Adjacent work: Narrows.** FleetSieve (L580) covers how to measure efficiently.
3. **Combination: Survives, weakly.**
4. **Simplicity: Narrows.** Calibration already wins in InferaSim.
5. **Scale: Open.**
6. **Oracle: Narrows.** InferaSim's regret at p90 is 0.2%, so there is little room left on one node.
7. **Correctness: Survives.**
8. **Feasibility: Kills on the current balance.**
   - InferaSim's ground truth took "204 GPU-hours (671 runs)".
   - 50 settings × 8 GPUs × 5 minutes × 3 repeats is 100 GPU-hours. Even one repeat is 33 GPU-hours, the whole balance.
9. **Relevance: Survives.**
10. **Scoop risk: High.** InferaSim, OmniPilot, QuettaSim and Koi all appeared in 2026.

**3. New sources**
- **ROCm InferaSim, arXiv 2611.04032, 2026-11.** https://arxiv.org/html/2611.04032
  - Quote: "The 226 fixed-length configurations anchored mode covers took 204 GPU-hours (671 runs) to measure, their 11 anchors 9.1 GPU-hours."
  - Proves: short calibration beats a planner and ranks well, including a two-node projection.
  - Does not prove: anything for TP or EP across nodes, or for NVIDIA or Slingshot.
- **OmniPilot, arXiv 2607.01579, 2026.** https://arxiv.org/html/2607.01579
  - Quote: "the advisor achieves 95% top-1 accuracy with a mean utility regret of just 0.003".
  - Also: "prediction error climbs to 24–46%" outside the training range.
  - Does not prove: anything for multiple nodes.

**4. Queries**
- "benchmark comparing LLM inference simulators configuration planners ranking accuracy regret top-1 pick multi-node real GPUs 2026"
- "DeltaAI NCSA GH200 allocation ACCESS GPU hours Slingshot NVLink node 4 GH200"

**5. What would change my mind.** A confirmed allocation of 100 GPU-hours or more, and evidence that anchoring fails for EP spanning nodes.

**6. Compute.** Ideal is 100–200 GPU-hours on 2–4 nodes. The smallest useful version scores InferaSim-style transfer laws on two GH200 nodes for TP4 across nodes plus EP8, at 15–20 GPU-hours.

**7. Verdict: Narrow, not fundable now.**
- **Smaller question:** "Do single-node anchors predict TP or EP spanning two GH200 nodes over Slingshot within 10% of TPOT, and rank them correctly?"
- **"No" result:** InferaSim-style transfer laws stay within 10% error and keep the top-1 pick.

---

## Ranking and the one I would fund

1. **C02', narrowed.** It needs only a laptop, either answer is decisive, and it bounds a whole 2026 line of systems (Moebius, Flying Serving, ReMP, PipeLive). "Under 5% over Moebius" is itself a publishable limit study.
2. **C01', narrowed.** It is a real measurement, but Llumnix's 0.7–7.9% figures make a "no" likely.
3. **C11', narrowed.** Mostly covered by InferaSim, and over budget.
4. **C09'.** Answered by MORI-IO. Only a p99 check on Slingshot is left.
5. **C03'.** The decisive hardware is missing, and microbenchmarking the shard shape is the stronger rival.
6. **C06'.** The direction of the error is wrong, and the simple rival is decisive.
7. **C04'.** The arithmetic sets a ceiling at or below the margin.

**Fund: C02' as measure-first.** Before running anything, pre-register the rate-scaling rule and the grid of TTFT and TPOT targets, and compare against Moebius's threshold policy, not against static layouts.

Two assumptions to review:
- The KV-per-token figure in C01' comes from an assumed model shape, not a fetched config.
- The C04' ceiling uses a uniform-slowdown, perfect-shift model.