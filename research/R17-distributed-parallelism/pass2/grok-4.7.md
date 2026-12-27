# Pass 2 hostile review (R17, T-08)

Tools used: `WebSearch`, `WebFetch`, `Read`, `Grep`, `Glob`. Web search and page fetch were available, so the review proceeded. Read-only. No files written. Ledger grep covered the cited L ids. Part 2, Part 3, `pass1/`, `gaps/`, `inventory.md`, `synthesis.md`, `decisions.tsv`, other `research/R*` folders, and `experiments/` were not read.

Failed fetches: `https://arxiv.org/html/2612.19725` timed out; the PDF at `https://arxiv.org/pdf/2612.19725` opened. `https://arxiv.org/html/2612.16465` timed out; the abstract page opened. GitHub pages for `kvfit`, `lamport`, and `inference-autopilot` returned only the repository header, so those repos are not used as evidence.

---

## C01'. How much of tensor parallelism's lead is KV room stranded in separate replicas?

**1. Shortest rejection.** No rejection sticks. L88 already names stranded capacity, but its TP win is explained by extra KV room after weight sharding, not by a matched-room pooling term. The equal-room measurement is still unmeasured in the sources opened here.

**2. Attacks.**
1. Novelty: Survives. Opened L88, SiDP, CoRE, Flying Serving, L231. L88: "This creates “stranded capacity”, where one replica thrashes (triggering preemption) while another has idle pages." The same paper then credits TP with "released KV capacity": DP leaves "≈ 77 GB" and TP8 "≈ 133 GB" for KV. SiDP raises usable KV by sharing weights. CoRE pools prefix blocks across instances. None of those holds total logical KV room equal and then measures the leftover pooling term.
2. Adjacent work: Narrows. Request migration and capacity-aware routing already exist (L7 Llumnix, L391 BalanceRoute, L392 EvoDP). If those recover most of the pooling loss, the remaining question is only the residual after fresh routing and migration.
3. Combination: Survives. Holding GPU count, model, and logical KV room fixed while changing pool topology is a new control, not A applied to B.
4. Simplicity: Open. KV-aware routing, migration, and 8-bit KV are the named rivals. L617 shows stale KV readings can fake a pooling loss. Whether those rivals leave a 5% gap is unmeasured.
5. Scale: Narrows. Four GPUs can show replica stranding. They cannot show TP8 collective cost. L88's 32B case used eight H200s.
6. Oracle: Open. Perfect routing plus free migration is the oracle. No published matched-room number exists to bound it. The 5% bar is a heuristic.
7. Correctness: Survives. The hard part is ownership of KV across separate pools, not a missing transport.
8. Feasibility: Survives as a screen. One four-GPU DeltaAI node can run the cap. Balance is unconfirmed. Missing hours would be a resource blocker, not a kill.
9. Relevance: Survives. L88 reports stranded capacity and preemption on reasoning workloads. L617 shows a production router sending 10 of 10 short requests to a rank already at 63.87% KV.
10. Scoop risk: Open. SiDP, CoRE, StarInfer, and Flying Serving are all 2026 pooling or switching systems. A matched-room TP-versus-replica study could appear as a characterization paper.

**3. New sources.**
- SiDP: Memory-Efficient Data Parallelism for Offline LLM Inference, 2026, arXiv, https://arxiv.org/html/2605.28095. Quote: "SiDP increases usable KV capacity by up to $1.8\times$ under the same configurations". Proves a rival that recovers KV room without switching the deployment to TP. Does not hold logical KV room equal across TP and replicas, and is offline-throughput only.
- CoRE / Coordinated KV Cache Residency and Adaptive Prefix Eviction for Agentic LLM Serving, 2026, arXiv, https://arxiv.org/html/2612.16206. Quote: "CoRE reduces mean TTFT by up to 38% with a host tier and 52% without one". Proves cross-instance KV pooling is already a live systems target. Does not compare TP with replicas at matched logical KV room.
- Flying Serving HTML, 2026, arXiv, https://arxiv.org/html/2602.22593v1. Quote: "Flying Serving scales KV capacity on demand and supports up to 1.9M tokens". Proves live DP-to-TP switching is sold as a capacity fix. Does not isolate the stranding term.

**4. Queries.** `tensor parallelism vs data parallelism KV cache stranded capacity separate replicas equal memory 2026`; `equal KV cache capacity tensor parallel vs data parallel routing preemption LLM serving experiment`; `site:arxiv.org 2026 KV cache pooling data parallel replicas stranded capacity tensor parallelism`; `arxiv 2026 "tensor parallel" "data parallel" KV cache capacity held equal OR matched OR capped replicas routing`; `site:arxiv.org 2026 equalize KV cache TP DP replicas stranded pooling experiment`.

**5. What would change your mind.** A fetched real-GPU study that caps total logical KV room to the replica total, then shows routing or migration already closes the TP gap to under 5%. Or a matched-room run in which the best layout itself gains under 5%.

**6. Compute.** Ideal: one 8-GPU NVLink node, one dense model that fits one GPU, matched logical KV slots, fresh routing, then migration. Smaller: the card's four-GPU screen. Uncertainty: DeltaAI balance unconfirmed; four GPUs hide TP8 collectives. L87's published arithmetic is the right control: "with two GPUs each equipped with 80 GB of memory, a TP degree of t=1 leaves 2×(80−64)=32 GB available for KV cache" versus "t=2, the model weights are split across GPUs, leaving 2×80−64=96 GB". Any TP-versus-replica comparison that does not cap that 96 GB back to 32 GB is measuring extra room, not stranding.

**7. Verdict.** Keep as measure-first. The cheapest decisive test is the card's cap-then-route-then-migrate sequence. "No" remains: the best layout itself gains under 5%, or stranding adds less than 5% to the selector.

---

## C02'. Is online layout switching worth its pauses on hours of public traffic?

**1. Shortest rejection.** Nitsum already reports that an oracle that picks the best TP layout each second beats fixed layouts by 23% to 29% on a 10-minute ServeGen window, and that full dynamic TP reaches 33.3 req/s against 17.2 req/s for the best static TP per tier. The remaining question is only whether that gain survives contiguous multi-hour public traces after measured pauses, against Moebius's calibrated policy.

**2. Attacks.**
1. Novelty: Narrows. Opened Nitsum (L380), Moebius (L3), Flying Serving (L381), Shift Parallelism (L379), PipeLive (L103), HexGen-3, L625. Nitsum: "The right figure shows the overall goodput of the optimal dynamic TP setup and the fixed TP configurations, with the former being 23% to 29% higher." That answers "does switching ever beat static" on a short window. It does not charge pauses on contiguous multi-hour public traffic, and it does not compare with L3's calibrated policy.
2. Adjacent work: Narrows. Autoscaling and placement already have hindsight bounds (L625, Dynamo Autoscaling Gym). Porting a dwell-time bound is measurement, not a new primitive.
3. Combination: Survives. The coupling is pause cost versus phase length on a fixed GPU set. That coupling is the question.
4. Simplicity: Open. A mixed static split or extra headroom may absorb short bursts. Nitsum's ablation says static TP plus scheduling is not enough on its traces, but those traces are 10-minute windows.
5. Scale: Narrows. A router over many replicas can flatten bursts. The claim is about one model's layout on a fixed GPU set.
6. Oracle: Open. Nitsum's 23–29% oracle is the closest bound, on 10 minutes. A multi-hour hindsight bound with pauses charged is not in the opened sources. The 10% and 5% bars are heuristics.
7. Correctness: Survives. Live switching needs KV ownership transfer. Nitsum, Moebius, and Flying Serving already built that path.
8. Feasibility: Survives. The bound runs on the laptop. Layout step times need about 10 GPU-hours. Balance unconfirmed.
9. Relevance: Survives. Azure and ServeGen traces are the workloads these papers use. Nitsum itself says the original Azure traces are "roughly one hour" and then "we select 10mins representative minutes".
10. Scoop risk: Narrows. Nitsum, Flying Serving, Moebius, PipeLive, and HexGen-3 are all 2026 switching papers. The leftover contribution is the costed multi-hour bound, not another switcher.

**3. New sources.**
- HexGen-3 PDF, 2026, MLSys, https://raw.githubusercontent.com/mlresearch/v306/main/assets/jiang26z/jiang26z.pdf. Quote: "changing tensor parallelism degrees (which require full model reloading), are triggered only when the performance gain is sufficient to amortize the downtime within the expected window." Proves a 2026 autoscaler already prices TP-change downtime against a stability window. Does not bound in-place layout switching on a fixed GPU set over contiguous multi-hour public traffic.
- L625 PDF, 2026, arXiv, https://arxiv.org/pdf/2612.19725. Quote: "temporal variation in model demand increases median hindsight cost savings over static placement from below 6% to over 26%." Proves hindsight placement value on BurstGPT and ServeGen. Does not measure request-level SLO gain for live layout changes inside one model.

**4. Queries.** `online tensor parallel layout switching vs static layout public traffic traces pause cost 2026`; `Nitsum dynamic tensor parallelism Azure Alibaba traces goodput static configuration 2026`; `BurstGPT Azure LLM inference trace multi-hour parallelism reconfiguration dwell time`.

**5. What would change your mind.** A laptop replay of contiguous multi-hour Azure or BurstGPT traffic in which perfect foresight, after charging measured pauses, gains under 5% over the better of the best fixed layout and L3's policy. Or a fetched paper that already ran that bound.

**6. Compute.** Ideal: laptop hindsight on contiguous multi-hour public traces, then one four-GPU node to measure step times and pauses per layout. Smaller: laptop only, using published pause numbers (Nitsum 3.6–24.8 ms, Moebius 215–434 ms, Flying Serving 15 ms). Uncertainty: published step times come from different systems; Slingshot is irrelevant to the bound.

Arithmetic from opened numbers. Nitsum ablation: static best TP 17.2 req/s, scheduler 28.0, full dynamic TP 33.3. Dynamic TP adds (33.3−28.0)/28.0 = 18.9% over the scheduler, and (33.3−17.2)/17.2 = 93.6% over static TP per tier. Card break-even: speed ratio 1.5 needs a phase 3× the pause. At Moebius 434 ms, a phase must last 1.30 s. At Nitsum 24.8 ms, 74 ms. Public traces have minute-scale phases, so pause cost alone does not kill a short-window gain. It can still kill a multi-hour gain if the best fixed layout already tracks the slow envelope.

**7. Verdict.** Narrow. Smaller question: on contiguous multi-hour public traces, after charging measured pauses, does online switching raise joint TTFT/TPOT attainment by at least 10% over the better of the best fixed layout and L3's calibrated policy? "No": a certified hindsight bound with perfect foresight gains under 5%.

---

## C03'. Predict the best scaling fix at a GPU count you have not measured

**1. Shortest rejection.** No rejection sticks for the held-out-width fix-ranking question. InferaSim predicts step time and ranks layouts across TP widths, and L588 already diagnoses one width with a collective bound plus a repeat run, but neither ranks candidate fixes at a held-out TP width and then applies them.

**2. Attacks.**
1. Novelty: Survives. Opened L588, L593, InferaSim, ServeRoofline, L87, Daydream. InferaSim: "we moved a DeepSeek-V4-Pro TP4 anchor to TP8 and compared with measured TP8 steps" at 0.9% median error. That is layout ranking, not fix ranking. L588 applies fixes after a bound, on one node, without a held-out width prediction.
2. Adjacent work: Narrows. Daydream, dPRO, and MGraph already do what-if replay for training. Porting the graph is not the research; the inference-specific held-out check is.
3. Combination: Survives. The new constraint is that kernels and host waits change with shard size, so a fix ranked at TP2 need not be the best fix at TP4.
4. Simplicity: Open. L588's method plus a repeat run is the named rival. L588: repeating the same command changed throughput "by about 24%, from 53.3 to 42.9 requests/s" while GPU compute repeated within 0.7%. A repeat run is a strong rival.
5. Scale: Narrows. The known surprises in L588 appear at TP8. Four GPUs can screen TP1/TP2/TP4. The decisive test needs an eight-GPU switched node.
6. Oracle: Open. Perfect ranking of three fixes is a small discrete choice. If L588's method already picks the same fix, the 5-point bar is missed. Unmeasured.
7. Correctness: Survives. The hard part is attributing wait versus transfer, which L588 showed is not only byte movement.
8. Feasibility: Open. Screen fits one four-GPU node. Decisive TP8 test has no confirmed eight-GPU switched node. That is a resource blocker, not a kill.
9. Relevance: Survives. L588 is a production-engine diagnosis. L87: "throughput at t = 8 is 21% lower than 2× that at t = 4".
10. Scoop risk: Open. InferaSim, ServeRoofline, and Herschel are all 2026 predictors or profilers. A held-out fix-ranking paper could land beside them.

**3. New sources.**
- ROCm InferaSim, 2026, arXiv, https://arxiv.org/abs/2611.04032. Quote: "Eq. 1 has 0.9% median error" for TP4-to-TP8 decode transfer, and "Anchored mode orders 93.4% of decisive throughput pairs". Proves held-out TP-width step-time prediction and layout ranking. Does not rank or apply candidate fixes.
- Estimating LLM Serving Latency Near and Beyond the Training Data, 2026, arXiv, https://arxiv.org/html/2612.25078. Quote: "With one short run on the target GPU, rescaling the bound gives a median error below 7% in every blind test on NVIDIA GPUs". Proves a one-run calibration already predicts TPOT. Does not rank scaling fixes.

**4. Queries.** `predict best tensor parallel width scaling fix held-out GPU count inference what-if replay 2026`; `what-if profiler LLM inference predict optimization gain tensor parallel width Daydream inference 2026`; `arxiv 2026 "held-out" tensor parallel width predict optimization OR fix ranking inference`.

**5. What would change your mind.** A fetched inference study that ranks fixes at a held-out TP width and then applies them. Or a four-GPU screen in which L588's method plus a repeat run picks the same fix, within 5 points, as dependency replay.

**6. Compute.** Ideal: eight-GPU switched node, fit on TP1/TP2, predict TP4 and TP8, apply three fixes alone and together. Smaller: four-GPU screen, 15–30 GPU-hours. Uncertainty: balance unconfirmed; TP8 surprises may not appear at TP4. L588 already saw MoE-block time 4,363 µs at TP4 and 4,466 µs at TP8, "about 2.4% slower", so a four-GPU screen can miss the width where the ranking flips.

**7. Verdict.** Keep as measure-first. Screen on four GPUs. Do not claim the TP8 result without the switched node.

---

## C04'. A slightly slow GPU in a wide expert-parallel group: shift load, eject, or ignore?

**1. Shortest rejection.** ViBE already shifts expert load away from a GPU slowed by up to 13%, which is inside the card's 5–15% band, and the vLLM fault-tolerance RFC already proposes a soft penalty for transient slowness and ejection after persistent degradation. The leftover is a tested three-way rule at EP16 or EP32, which this project cannot run.

**2. Attacks.**
1. Novelty: Narrows. Opened ViBE (L227), GEM (L351), FaultSense, L22, L654, StreamEP, Alcor, Cov-EPLB, SP-ECO abstract. ViBE: "we modify the voltage-frequency curve of GPU 0 ... to induce up to 13% performance deviation" and then assigns fewer tokens to the degraded GPU. That is load shift under a controlled slowdown. It does not compare shift, eject, and ignore at EP16/EP32.
2. Adjacent work: Narrows. Training straggler policy (L656 Guard) already uses a slowdown threshold to defer versus eject. Porting a threshold is not the research; the EP-decode three-way test is.
3. Combination: Survives. Attention on the slow rank cannot be moved by shifting experts, so load shift, ejection, and ignore interact with a part of the step that placement cannot touch.
4. Simplicity: Open. Watchdog-plus-eject and doing nothing are the named rivals. The card's own break-even says ejecting one of 16 ranks costs 1/15 = 6.67%, so a 7% slowdown already beats ignore on capacity arithmetic. Whether shift beats both by 5% is unmeasured at EP16.
5. Scale: Narrows. The claim is EP16 or EP32. Four GPUs overstate the capacity lost by ejection: ejecting one of four costs 33%.
6. Oracle: Open. Perfect load shift is capped by the unshiftable attention share. ViBE reports MoE FFN as 20% of decode and all-to-all as 22.1%, so attention and other work remain. A 5% goodput bar may sit near that cap. Unmeasured at EP16.
7. Correctness: Survives. Ejection is a membership and ownership change, not only byte movement. L22 already treats fail-stop membership as a live EP validity problem and puts gray slowdowns out of scope.
8. Feasibility: Open. Model runs locally. Decisive test needs 16 or more GPUs. No access path. Resource blocker, not a kill.
9. Relevance: Survives. FaultSense: gray failures "inflate serving latency without explicit errors". ViBE: "GPUs within the same node can still differ by up to 7% in MoE kernel time".
10. Scoop risk: Narrows. ViBE, GEM, Alcor, Cov-EPLB, SP-ECO, and the vLLM RFC are all 2025–2026. A three-way rule paper is still possible, but the load-shift half is crowded.

**3. New sources.**
- FaultSense PDF, 2026, APSys, https://dl.acm.org/doi/pdf/10.1145/3838177.3841737. Quote: "gray failures (e.g., GPU stragglers) which inflate serving latency without explicit errors". Proves the failure mode is recognized in MoE serving. Does not compare shift, eject, and ignore.
- vLLM RFC 27774, 2025, GitHub, https://github.com/vllm-project/vllm/issues/27774. Quote: "Persistent degradation: Continues > 3000 passes (tunable) → likely hardware fault → trigger recovery". Proves a public design already chooses penalty versus recovery by duration. The RFC is a proposal; no merged EP-decode measurement of the three-way rule was found.
- Cov-EPLB, 2026, arXiv, https://arxiv.org/html/2612.28972. Quote: "full Cov-EPLB further reaches 103,777.5 tok/s (1.023×) while lowering pure TPOT from 7.278 to 7.110 ms (−2.31%)". Proves decode straggler balancing can land under the card's 5% bar. Does not study a clock-slow GPU.

**4. Queries.** `slow GPU straggler expert parallel inference 5-15% slowdown load shift vs eject 2026`; `GPU gray failure slowdown expert parallel inference eject rank vs ignore decode 2026`; `clock slow GPU inference expert parallel 10 percent slowdown load balancing 2026 arxiv`; `site:arxiv.org December 2026 expert parallel slow GPU eject OR drain OR ignore decode`.

**5. What would change your mind.** An EP16/EP32 measurement in which shift beats the better of eject and ignore by at least 5% goodput at a 5–15% slowdown. Or a fetched paper that already ran that three-way test.

**6. Compute.** Ideal: 16 or 32 GPUs, one GPU slowed 5–15%, decode goodput under joint targets. Smaller: local model from published step breakdowns, plus a four-GPU power-cap screen if the cluster allows it. Uncertainty: no 16-GPU path; power caps unconfirmed; four GPUs distort ejection cost. Break-even arithmetic from the card: eject cost W/(W−1) is 6.67% at W=16 and 3.23% at W=32. ViBE's 7% intra-node spread already sits above the EP16 eject threshold, so ignore is the weak rival once the slowdown is real. The open fight is shift versus eject.

**7. Verdict.** Narrow. Smaller question: at EP16 or EP32, with one GPU slowed 5–15% mid-service, does shifting expert load keep at least 5% more goodput than the better of watchdog-plus-eject and doing nothing, after attention on the slow rank is left in place? "No": the better simple choice is within 5%. Until 16 GPUs exist, this is a model, not a thesis.

---

## C06'. When does a simple bandwidth model pick too many GPUs for quantized weights?

**1. Shortest rejection.** On four GPUs there are only TP1, TP2, and TP4, so measuring every width is cheaper than building a selector, and the card's own simple rival already says so. A bandwidth-plus-collective model is already known to miss step time, so the remaining work is a sweep, not a research question.

**2. Attacks.**
1. Novelty: Narrows. Opened L588, L341, L621, Admission Before Arithmetic, DualCol TP, SGLang autotune PR. Sweeps and precision effects exist. The exact test "does shard-sized kernel timing correct the GPU count" was not found as a named study. That leftover is a measurement note.
2. Adjacent work: Kills the selector framing. Kernel autotune already times shard-sized kernels. SGLang PR 35343: FlashInfer "times every candidate tactic on the rank's own GPU". Choosing a width by timing the kernels you will run is ordinary autotune, not a new mechanism.
3. Combination: Narrows. Quantization plus TP width is a known interaction. L588 already shows small-K padding and layout choice changing with TP degree.
4. Simplicity: Kills. The card states the rival: "Just measure every width. There are only three or four." On the available four-GPU node that rival is complete.
5. Scale: Survives as a sweep. Scale risk is low. The simple rival stays strong at larger width counts only if measuring every width becomes expensive, which it does not on this hardware.
6. Oracle: Kills. Perfect kernel timing cannot beat measuring the widths. The oracle and the simple rival are the same procedure.
7. Correctness: Kills. After the widths are timed, only kernel choice and byte counts remain. Existing autotune and engines already do that.
8. Feasibility: Survives. 8–15 GPU-hours on one four-GPU node. GH200 has no FP4, so int4 or FP8 must stand in. That limits the precision claim, not the sweep.
9. Relevance: Narrows. Deployments do pick TP width, but they already sweep or follow recipes. L341: two replicas beat TP2 at high concurrency on models that fit one Spark. The operational need is a measurement, not a new selector.
10. Scoop risk: Narrows. Vendor datasets already publish FP8 and NVFP4 timings across TP widths (L621). A selector paper would be late.

**3. New sources.**
- Admission Before Arithmetic, 2026, arXiv, https://arxiv.org/html/2612.32537. Quote: "the GPU count falls as a staircase, to an observed maximum of 4× fewer GPUs from BF16 to NVFP4". Proves precision changes GPU count through capacity, not through a bandwidth model of step time. Does not test shard-specific kernel timing against a step-time target.
- SGLang PR 35343, 2026, GitHub, https://github.com/sgl-project/sglang/pull/35343. Quote: "FlashInfer's autotuner times every candidate tactic on the rank's own GPU and keeps whichever came out fastest." Proves shard-local kernel timing is already the production path. Does not choose TP width.

**4. Queries.** `quantized weights FP8 FP4 tensor parallel width kernel timing GPU count selection 2026`; `FP8 tensor parallel width sweep best TP degree quantized LLM decode H100 H200 2026`; `GH200 FP8 tensor parallel sweep decode step time TP1 TP2 TP4 2026`; `int4 FP8 tensor parallel width kernel efficiency small shard GEMM decode 2026`; `site:github.com vllm sglang 2026 tensor parallel width autotune quantized weights`.

**5. What would change your mind.** A setting with many legal widths, where measuring every width is too expensive, and a shard-timed selector halves the GPU count chosen by bandwidth-plus-collectives without missing the step-time target. Four GH200s are not that setting.

**6. Compute.** Ideal: Blackwell node with FP4, TP1 through TP8, batch 1–64. Smaller: GH200 FP8 and BF16, TP1/TP2/TP4, measure every width. Uncertainty: no FP4 on GH200; balance unconfirmed. ServeRoofline already shows the bandwidth bound is a poor absolute predictor: median TPOT error "68.5% for the bound", versus "below 7%" after one measured run. That is evidence for measuring, not for a new model.

**7. Verdict.** Kill. The simple rival measures every width and, on this hardware, is the whole method. A sweep can still be a lab note. It is not a thesis question.

---

## C09'. What is left of link contention after small chunks and network priorities?

**1. Shortest rejection.** Nuska already measured expert all-to-all and KV transfer sharing NICs, found TTFT "prolonged by nearly 50%", and scheduled those flows with hardware priorities. StarInfer already showed deadline-aware chunking on NVLink. What remains is a Slingshot measurement with weight moves added, which this allocation may not be able to run.

**2. Attacks.**
1. Novelty: Narrows. Opened StarInfer (L431), Nuska, TENT (L502), GPUWeaver, CoordFlow, L665, L669. Nuska measures EP all-to-all plus KV on shared NICs and uses DSCP priorities. It does not add expert-weight moves, and it does not ask whether 4 MiB chunks plus priorities plus off-thread submission already stay within 5% of isolated decode step time.
2. Adjacent work: Narrows. Datacenter QoS, chunking, and priority queues are standard. Slingshot already exposes traffic classes. Porting them is engineering unless a residual remains after those three controls.
3. Combination: Survives. Three traffic types on one NIC, with copy-engine or submission-thread limits, can create a constraint that pairwise studies miss. StarInfer already found copy-engine serialization inside NVLink.
4. Simplicity: Open. Dedicated NICs for expert exchange are the named rival. On DeltaAI each GH200 has its own Slingshot NIC, so the simple rival may already be the machine. Unmeasured.
5. Scale: Narrows. Two nodes can show NIC sharing. They cannot show rack-scale congestion. Results depend on whether the job can set Slingshot traffic classes.
6. Oracle: Open. Isolated runs are the oracle. No opened source reports p99 decode step time under all three traffic types after the three simple controls.
7. Correctness: Narrows. If the residual is only queueing behind large copies, chunking and priorities already address it. A leftover would have to be submission-thread or copy-engine interference.
8. Feasibility: Open. Two nodes with shared NICs are unconfirmed. Resource blocker, not a kill.
9. Relevance: Survives. Nuska: "under contention, the overall TTFT is prolonged by nearly 50%." StarInfer: fixed 256 MiB chunks are "2.3-4.1x worse in p99 all-reduce".
10. Scoop risk: Narrows. Nuska, TENT, GPUWeaver, CoordFlow, and StarInfer are 2026. A Slingshot residual study is still possible.

**3. New sources.**
- Nuska, 2026, arXiv, https://arxiv.org/html/2603.17456. Quote: "under contention, the overall TTFT is prolonged by nearly 50%." Also: adapters map priorities "to DSCP values for robust traffic isolation on switches." Proves real multi-GPU measurement of collective-plus-KV contention and a priority scheduler. Does not include expert-weight moves, and the metric is TTFT, not p99 decode step time.
- GPUWeaver, 2026, APSys, https://yunmingxiao.github.io/publication/26apsys-gpuweaver/apsys26-gpuweaver.pdf. Quote: "GPUWeaver reduces the PD KV transfer flow time by 19.4–34.4% and mean TTFT by 2.4–6.1%." Proves software pacing of RDMA versus background copies. Does not run expert exchange, KV, and weight moves together.
- CoordFlow, 2026, arXiv, https://arxiv.org/html/2612.33453. Quote: "CoordFlow accelerates Time-to-First-Token by 1.11-2.16× and Time-between-Token by up to 1.12-1.48×". Proves chunked, priority-aware link scheduling for collectives versus copies. The fabric is PCIe, not Slingshot.
- TENT HTML, 2026, arXiv, https://arxiv.org/html/2604.00368v2. Quote: "payloads are partitioned into slices with a minimum size of 64 KB" and QoS gives "a 15.1% reduction in mice-flow P50 latency". Proves small slices plus priorities on a real RoCE fabric. Does not measure decode step time with all three traffic types.

**4. Queries.** `expert exchange KV transfer weight migration shared NIC contention small chunks network priorities LLM serving 2026`; `Slingshot 11 traffic class QoS GPU collective KV transfer contention LLM serving`; `expert all-to-all KV cache transfer share NIC multi-node measurement chunk size priority 2026 arxiv`; `GPUWeaver RDMA KV transfer NIC service level LLM serving 2026`.

**5. What would change your mind.** A two-node run in which 4 MiB chunks, strict priorities, and off-thread submission already keep p99 decode step time within 5% of isolated runs while expert exchange, KV transfer, and weight moves share the NICs. Or a fetched paper that already ran that test on Slingshot or an equivalent RDMA fabric.

**6. Compute.** Ideal: two or more nodes, shared NICs, decode loop plus background copies, traffic-class control. Smaller: one node, NVLink only, which StarInfer already largely covers. Uncertainty: two-node access unconfirmed; Slingshot class control unconfirmed. DeltaAI docs: "Each superchip has a connected Slingshot11 Cassini NIC totaling 4 NICs per node" and "4x200GbE". 200 Gb/s is 25 GB/s. A 4 MiB chunk is 4/25000 = 0.00016 s = 0.16 ms. If an isolated decode step is about 10 ms, one chunk is 1.6% of the step, so 4 MiB is already small against a step. The residual, if any, is more likely submission or copy-engine queueing than chunk size.

**7. Verdict.** Narrow. Smaller question: on two DeltaAI nodes, with expert exchange, KV transfer, and expert-weight moves on the same NICs, do chunks up to 4 MiB, strict network priorities, and off-thread submission already keep p99 decode step time within 5% of isolated runs? "No" for the gap: those three already stay within 5%. Deadline-aware pacing is justified only if they do not.

---

## C11'. Does five minutes of measurement beat a layout planner across nodes?

**1. Shortest rejection.** InferaSim already uses short anchors and reports 8.1% median TPOT error and 93.4% correct ordering of decisive throughput pairs, and BLIS already compared four planners on one node. The leftover is a shared regret test on a non-flat multi-node network, which likely exceeds the unconfirmed DeltaAI balance.

**2. Attacks.**
1. Novelty: Narrows. Opened BLIS (L363), Frontier (L367), ROSS (L370), L640, InferaSim, ServeRoofline, OmniPilot, Koi. InferaSim is a short-calibration planner. OmniPilot reports regret on single-node GPU/TP/precision choice. None of the opened sources is a shared real-GPU regret test of several planners against a five-minute calibration on a non-flat multi-node network.
2. Adjacent work: Narrows. Autotune and Bayesian search over real runs are the standard rival. The card already names Bayesian search.
3. Combination: Survives. Non-flat topology plus planner ranking plus a short calibration is a real coupling: a planner that is accurate on a flat node can still pick the wrong cross-node layout.
4. Simplicity: Open. Five-minute calibration and Bayesian search are the rivals. InferaSim's anchors took "9.1 GPU-hours" for 11 anchors, not five minutes, and still needed measurement.
5. Scale: Narrows. Four GPUs allow too few layouts. The card already moved the claim to eight or more GPUs and two or more nodes.
6. Oracle: Open. Exhaustive measurement is the oracle. Fifty settings is enough to define regret only if those settings are actually run.
7. Correctness: Survives. The hard part is ranking under topology, not moving bytes.
8. Feasibility: Open. The card says the run is likely above the DeltaAI balance. Fifty settings times a few minutes on eight GPUs is already tens of GPU-hours before repeats. Uncertain access stays Open.
9. Relevance: Survives. L363 shows planner picks that miss the latency target on real hardware. Operators do choose layouts.
10. Scoop risk: Narrows. InferaSim, OmniPilot, Koi, Lamport, and BLIS are 2026. A multi-node regret benchmark could still be useful, and it could also be scooped by a vendor calibration release.

**3. New sources.**
- InferaSim HTML, 2026, arXiv, https://arxiv.org/html/2611.04032. Quote: "On 172 configurations, time per output token has 8.1% median error" and "Its throughput pick is the measured best in 73% of sets and within 0.2% of the best in nine of ten." Proves short measurement plus transfer laws already rank layouts on one vendor's nodes. Does not compare several published planners on a non-flat multi-node network against a five-minute calibration.
- OmniPilot, 2026, arXiv, https://arxiv.org/html/2607.01579. Quote: "the advisor achieves 95% top-1 accuracy with a mean utility regret of just 0.003." Proves a calibrated advisor can already report regret. Scope is single-node vLLM, not multi-node layout ranking.
- Koi, 2026, arXiv, https://arxiv.org/html/2610.24355. Quote: "Koi achieves $1.18\times$ greater goodput than the strongest baseline". Proves a self-calibrating fleet planner. Does not publish a shared multi-node layout-regret test against a five-minute calibration.

**4. Queries.** `LLM inference layout planner vs short calibration regret multi-node topology 2026`; `planner benchmark LLM serving layout TP PP EP regret calibration 2026 arxiv`; `vLLM SGLang layout planner vs microbenchmark calibration multi-node 2026 github`.

**5. What would change your mind.** A fetched shared test on eight or more GPUs across two or more nodes in which a published planner already reaches 5% regret and beats a five-minute calibration by more than 5 points. Or an allocation that can run the 50-setting sweep.

**6. Compute.** Ideal: eight or more GPUs, two or more nodes, at least 50 layout and serving settings, exhaustive measurement as the oracle. Smaller: retrospective scoring on published sweeps, then two nodes if the balance allows. Uncertainty: balance unconfirmed; 50 settings on eight GPUs can consume the remaining hours. Rough bound: 50 settings × 5 minutes × 8 GPUs = 2,000 GPU-minutes = 33.3 GPU-hours, already near the 36 GPU-hours reported for 2026-12-07, before repeats or planner runs.

**7. Verdict.** Narrow. Smaller question: on two DeltaAI nodes, can a five-minute calibration reach at most 5% regret on its top pick against exhaustive measurement, and do published planners fail to beat that calibration by more than 5 points? "No": a planner also reaches 5% regret and beats the calibration by over 5 points. Without a confirmed multi-node allocation, keep this as a retrospective scoring exercise only.

---

## Ranking

1. **C01'** — still a real measurement hole, runnable on four GPUs, and the published TP wins confound extra KV room with pooling.
2. **C03'** — held-out fix ranking is still open; screenable on four GPUs; TP8 remains blocked.
3. **C02'** — worth a laptop bound, but Nitsum already took the short-window claim.
4. **C09'** — residual after chunks and priorities is plausible, but Nuska and StarInfer already occupy the neighbors, and two-node access is unconfirmed.
5. **C11'** — a useful benchmark, mostly blocked by GPU count and hours.
6. **C04'** — load shift under a slow GPU is already shown; the three-way EP16 test has no hardware path.
7. **C06'** — kill. Measuring three widths beats building a selector.

**Fund C01'.** It is the only card whose decisive test fits the stated four-GPU node, whose "no" result is informative either way, and whose published neighbors still leave the matched-room pooling term unmeasured.

Sources:
- https://arxiv.org/html/2605.19775
- https://arxiv.org/html/2605.28095
- https://arxiv.org/html/2612.16206
- https://arxiv.org/html/2602.22593v1
- https://arxiv.org/html/2605.05467
- https://arxiv.org/html/2606.26607
- https://arxiv.org/pdf/2612.19725
- https://raw.githubusercontent.com/mlresearch/v306/main/assets/jiang26z/jiang26z.pdf
- https://vllm.ai/blog/2026-12-15-when-the-trace-blamed-all-reduce
- https://arxiv.org/html/2611.04032
- https://arxiv.org/abs/2611.04032
- https://arxiv.org/html/2612.25078
- https://arxiv.org/html/2606.01927v1
- https://arxiv.org/html/2609.40247
- https://arxiv.org/html/2606.00735
- https://arxiv.org/html/2605.19945
- https://dl.acm.org/doi/pdf/10.1145/3838177.3841737
- https://github.com/vllm-project/vllm/issues/27774
- https://arxiv.org/html/2612.28972
- https://arxiv.org/abs/2612.16465
- https://arxiv.org/html/2612.32537
- https://github.com/sgl-project/sglang/pull/35343
- https://huggingface.co/datasets/nvidia/aisimulate-fpm-dataset
- https://arxiv.org/html/2611.20289
- https://arxiv.org/html/2603.17456
- https://yunmingxiao.github.io/publication/26apsys-gpuweaver/apsys26-gpuweaver.pdf
- https://arxiv.org/html/2612.33453
- https://arxiv.org/html/2604.00368v2
- https://arxiv.org/html/2607.01579
- https://arxiv.org/html/2610.24355
- https://arxiv.org/html/2612.17570
- https://github.com/vllm-project/vllm/pull/74691
- https://github.com/ai-dynamo/dynamo/pull/19951
- https://docs.ncsa.illinois.edu/systems/deltaai/en/latest/user-guide/architecture.html
- https://dam-cdn.nvd.orangelogic.com/AssetLink/h125m07nuew832vthbov0q6b2rs8ta0q.pdf