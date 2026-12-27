# R17 confirmation review: Part 0 cards (C01'', C02'', C11'')

None of the three cards is answered by published work, so I would kill none of them. C02'' ranks first. C01'' should pivot to a narrower question. C11'' is still blocked on compute, but public data now allows a partial laptop test of it.

Two design problems in the cards need fixing before any test runs:
- **C02'':** the card's "no" result can probably never be proven. A relaxation bound can only show "under 5%" if it is tight on the fixed layouts, and published numbers already show switching above 5% in at least one small-fleet setting.
- **C01'':** with 3 loads and 2 repeats per arm, the experiment cannot resolve a 5% difference.

On tools: I had web search and page fetch. I wrote no files in the repo. I did save one scratch file, `/tmp/ix_r1.json`, from a read-only query to the public InferenceX API.

---

## C01''. What is left of tensor parallelism's lead once replicas can move requests?

**1. Shortest rejection.** Two parts of the three-way split are already known. Floor-First Triage [L579] models goodput under a TPOT target as \(B_{max}/t_{step}\), which separates KV room from step time. TKNP [L501] already ran a comparison at matched KV capacity. What remains is the pooling term, and published numbers put it near or below 5% once routing is fresh, except for long outputs. This does not fully reject the card, but it narrows it twice.

**2. Attacks.**
1. **Novelty: Narrows.**
   - [L88] only states "stranded capacity" in prose and has no control.
   - OrionInfer (new source below) compares static TP with DP replicas plus live migration under joint TTFT and TPOT targets on dense Qwen 14B, 32B and 72B models. It does this only at natural KV room and never splits the causes. Its own text concedes that reduced KV capacity remains a limit even with migration.
   - [L501] uses a capacity-matched comparison to separate capacity from execution speed, but for 405B models across nodes.
   - [L579] gives the analytic split between room and step time.
   - What is left is the measured pooling term, and whether migration recovers it, for a dense model at equal room.
2. **Adjacent work: Survives.** The card asks for a measurement, not a new mechanism. The neighbouring primitive (live migration, in [L7] and VM migration) is already the rival in the design.
3. **Combination: Survives.** Holding KV room equal while letting replicas migrate requests is a new control. No study I found ran it.
4. **Simplicity: Open.**
   - EvoDP [L392], real H200s: capacity-aware rank scheduling beats token-count balancing by only +3.9% in 4-second TTFT goodput, and beats a cache-aware gateway by +9.3%.
   - [L7]: stranded memory falls from 7.9% to 0.7% with migration.
   - Fresh routing may capture most of the gain. This is the card's own first test.
5. **Scale: Narrows.** The stranding bound is \((R-1)L_{max}/(R \cdot C)\), where \(R\) is replicas, \(L_{max}\) the longest request and \(C\) the KV room per replica. Worked through for Qwen3-32B in BF16 on a 96 GB GH200:
   - KV costs \(2 \cdot 64 \cdot 8 \cdot 128 \cdot 2\) B = 256 KiB per token.
   - At 0.9 memory utilisation, one TP1 replica holds about 68k tokens. TP4 at natural room holds about 1.02M tokens, 3.76 times the four replicas combined.
   - The bound by request length on four replicas:

   | Request length | Requests per replica | Stranding bound |
   |---|---|---|
   | 2k tokens | 34 | 2.2% |
   | 8k tokens | 8.5 | 8.8% |
   | 16k tokens | 4.2 | 17.7% |

   The pooling term only exists for reasoning-length outputs.
6. **Oracle: Open.** Published proxies ([L7] memory share 7.9%, [L392] goodput 3.9–9.3%) sit right at the 5% threshold. The laptop replay is the right next step.
7. **Correctness: Survives.** This is a measurement study. Moving the data is not the contribution.
8. **Feasibility: Open.**
   - **Migration is not off the shelf.** Independent vLLM engines have no live migration between them. [verl #9160](https://github.com/verl-project/verl/pull/9160) is a draft that migrates by re-running prefill (0.1–0.25 s per move). [SGLang #57873](https://github.com/sgl-project/sglang/pull/57873) only covers disaggregated decode engines.
   - **The design is too coarse.** 3 loads × 2 repeats cannot locate the highest sustainable rate to within 5%. [L686] reports 25–63% run-to-run spread at high concurrency for some cells.
9. **Relevance: Survives.**
   - OrionInfer's migration ablation shows P99 TTFT and TPOT improve under heavy load.
   - [L392] uses a production agent trace.
   - SGLang, verl and llm-d all have migration and rebalancing work open.
10. **Scoop risk: recorded.** Migration mechanisms are converging in [SGLang #57873](https://github.com/sgl-project/sglang/pull/57873) (opened 2026-12-14), [verl #9160](https://github.com/verl-project/verl/pull/9160), and llm-d [#2345](https://github.com/llm-d/llm-d-router/issues/2345) and [#3286](https://github.com/llm-d/llm-d/issues/3286). None of these measures the attribution.

**Earlier objections, checked.**
- Selector removed: yes, answered.
- Migration as the rival: yes, answered.
- Astra's replay that keeps replica speeds: yes, answered.
- Neon's point that matched room is artificial: partly answered, since natural room is kept.
- The order-reversal and interaction run from C01' was dropped without a reason. It should come back.

**Design check: can it separate the three causes?** Only as a sequential split.
- Natural against capped TP4 gives the room term.
- Capped TP4 against the walls-removed replay at TP1 speeds gives speed.
- Replicas against replicas plus migration against the walls-removed replay gives pooling, plus what migration fails to recover.

Problems with the current design:
- **The split depends on order.** It needs both orders, or Shapley values.
- **The speed term can be negative.** When the TPOT target is loose, replicas beat TP4 on throughput (the [zenn benchmark](https://zenn.dev/hyeonjae/articles/llm-tp-dp-serving-lab-ja?locale=en) below). Then "within 5%" passes trivially. Results must be reported with sign, and with the TPOT target swept.
- **Hidden caps can confound the arms.** `max_num_seqs`, CUDA-graph batch sizes and the preemption mode must be identical across arms.
- **"No" is ambiguous.** It cannot distinguish speed from pooling that migration failed to recover. The walls-removed replay resolves this only if it is anchored to measured step times.

**3. New sources (not in the ledger).**

- **OrionInfer**, KDD '26, [ACM PDF](https://dl.acm.org/doi/pdf/10.1145/3770855.3817626).
  - Quote: "OrionInfer consistently achieves lower P99 TTFT and P99 TPOT than Orion- across all request rates."
  - Proves: TP compared with DP plus migration under joint TTFT and TPOT targets on dense models (A800 and A100).
  - Does not prove: anything at equal KV room, or any split by cause.
- **TP/DP Multi-GPU Serving Benchmark on 4×A100**, 2026-10-16, [zenn](https://zenn.dev/hyeonjae/articles/llm-tp-dp-serving-lab-ja?locale=en).
  - Quote: "As long as memory is sufficient, TP seems to only increase all-reduce communication with no benefit."
  - Proves: for 8B and 14B models, DP=4 beats TP=4 on throughput.
  - Does not prove: much beyond that. It is a single run at maximum load.
- **verl PR #9160** (draft), [GitHub](https://github.com/verl-project/verl/pull/9160).
  - Quote: "The KV cache is not transferred: the target re-prefills the current context (about 0.1–0.25 s per move in our runs)."
  - Proves: re-prefill migration is a cheap stand-in for live migration.
  - Does not prove: it is a draft with no A/B results.
- **SGLang PR #57873** (open), [GitHub](https://github.com/sgl-project/sglang/pull/57873).
  - Quote: "With request migration it hands its running requests to other decode engines and is idle in seconds."
  - Proves: upstream engines are converging on migration.
  - Does not prove: it covers only disaggregated decode engines, not plain replicas.

**4. Queries I ran.**
- "tensor parallelism vs data parallel replicas goodput KV cache capacity breakdown attribution 2026"
- "KV cache fragmentation across data parallel replicas request migration vs tensor parallelism memory pooling"
- "arxiv 2026 tensor parallelism data parallelism KV capacity equal decomposition step time pooling replicas serving SLO"
- "OrionInfer DP to TP switching unified logical KV…"
- "data parallel replicas KV cache imbalance preemption … migration closes gap to tensor parallel, ablation"
- "dense model 4 GPU TP4 vs 4xTP1 vs 2xTP2 goodput SLO … 2026"
- "vLLM OR SGLang OR llm-d pull request 2026 migrate running request KV … data parallel ranks"
- "stranded KV cache memory across replicas quantify goodput loss … 2026"

**5. What would change my mind.**
- Kill: the laptop replay shows a walls-removed bound under 5% at the output lengths of a public reasoning trace.
- Kill: a source measures pooling at equal room.
- Raise: the bound exceeds 10% at 8k–16k outputs even with fresh routing.

**6. Compute.**
- **Ideal setup:** one four-GPU GH200 node, Qwen3-32B in BF16 (TP4 gives each GPU 2 KV heads, so no KV duplication).
- **Arms:**
  - capped TP4
  - natural TP4
  - 4×TP1
  - 4×TP1 with migration
  - optionally 2×TP2
- **Run plan:** at least 6 loads and 3 repeats, 5 minutes each, on four GPUs. That is about 24–30 GPU-hours, ±40%. The card's 18 GPU-hours is too coarse.
- **Smaller setup that keeps the effect:** laptop replay only. Or re-prefill migration as a conservative migration arm, at about 12 GPU-hours.
- **Hidden cost:** live migration between vLLM V1 engines takes weeks of engineering.

**7. Verdict: narrow (PIVOT).** The new card, C01''':

> On four GPUs with a dense model and outputs of at least 8k tokens, at equal logical KV room and with fresh KV-aware routing, how much goodput under joint TTFT and TPOT targets do separate KV pools lose to one pool, and how much of that does request migration recover?

"No" means the walls-removed replay bound is under 5% at every output length in a fixed grid. TP4 stays only as the reference arm, reported with sign.

**Status: PIVOT, then MEASURE-FIRST.**

| Rating | Level | Reason |
|---|---|---|
| Gap confidence | Medium | OrionInfer, [L501] and [L579] are close but distinct, and the area moves fast. |
| Upside | Low to medium | Published proxies are 4–9%, and above 5% only for long outputs. |
| Relevance | Medium to high | Migration and rebalancing work is live in SGLang, verl and llm-d, and [L392] uses production traffic. |
| Scoop safety | Medium | Mechanisms are converging upstream, but nobody is doing the attribution. |
| Thesis fit | Medium | A strong chapter or workshop paper, thin for a whole thesis on its own. |

---

## C02''. How much could any layout-switching policy win on hours of real traffic?

**1. Shortest rejection.** None sticks. The likely "no" result cannot be reached. Nitsum's own ablation already shows dynamic TP adding 18.9% (33.3 against 28.0 req/s) over the same SLO-aware scheduler with the best static TP, on 8 H100s. So a bound under 5% "in every cell" is already contradicted for small fleets. The question must be stated per fleet size.

**2. Attacks.**
1. **Novelty: Survives.** No source I found gives a proven upper bound under joint TTFT and TPOT targets over contiguous hours of traffic, with pauses charged.
   - The closest is an AMD-sponsored student project summary (new source below). Its own simulator replays AzureLLM and BurstGPT and finds re-partitioning per window worth about 15% over the best static shape. That is a simulation, with no proof, no stated latency targets, and no fixed-mix rival.
   - [L680] gives a bound without targets or resident KV.
   - [L380]'s oracle covers ten minutes.
2. **Adjacent work: Narrows.** Offline optimisation with reconfiguration costs is studied theory. MoE Serving (arXiv 2607.17880) gives competitive and approximation results and shows the offline problem is NP-hard. Fluid and deadline relaxations are standard in operations research. The contribution is therefore the LLM-specific capacity model, measured pauses and trace results, not the bounding method.
3. **Combination: Survives.** A new constraint appears when the two meet: the pause depends on how much KV is resident, because KV must be resharded ([L3]). Switching cost is therefore tied to occupancy.
4. **Simplicity: Open, with a stronger rival than the card names.**
   - ATP (new source below) keeps every TP width fixed and routes each prefill and decode sub-request across a mixed pool. It reaches 1.34–1.82 times the goodput of a static optimum.
   - The "best fixed mix" rival must include ATP-style routing by stage and length, not just a fixed split.
5. **Scale: Narrows.** The card already hypothesises that gains are small at fleet scale. Nitsum's +18.9% is at 8 GPUs, so the result is a map by fleet size.
6. **Oracle: Open.** This attack is the question itself.
7. **Correctness: Survives.** The hard part is the validity of the proof, not moving bytes.
8. **Feasibility: Survives on the laptop**, with the design risk under the design check below.
9. **Relevance: Survives.** Moebius, Flying Serving, Nitsum, OrionInfer, ReMP, Amoeba and ATP, plus SGLang's role-switch migration PR.
10. **Scoop risk: recorded.** The AMD project uses the same public traces with per-window hindsight. ReMP (arXiv 2606.18741) and the Two-Layer framework [L680] are active.

**Earlier objections, checked.**
- Fixed-mix rival: added, but weaker than ATP's version.
- [L3]'s policy as the one to beat: added, as the threshold policy.
- Neon's "10% is unrealistic": answered, threshold lowered to 5%.
- [L680]'s missing latency targets: addressed by the card's design.

**Design check: is the bound provable with latency targets and resident KV?** Yes, if done as follows.
- **Latency targets as deadlines.** Meeting both targets implies the first token is due by \(a+\text{TTFT}\) and the last token by \(a+\text{TTFT}+\text{TPOT}\cdot(n-1)\), where \(a\) is the arrival time and \(n\) the number of output tokens. The deadline set contains every policy that meets the targets, so it is a valid relaxation.
- **Resident KV.** Add it as a lower bound on occupancy (prompt plus generated tokens, held for at least \(n\) times the minimum step time). That keeps the relaxation valid.
- **Pauses.** Charge them with integer layout variables per time slot, which makes this a mixed-integer program. Within a slot, mixing layouts for free is acceptable only if slots are no longer than about a third of the pause (the break-even point at a 1.5 speed ratio). Below roughly 0.3 s pauses, the bound falls back to free switching. That is harmless, because such pauses barely matter.

**The design flaw: the "no" result may be ambiguous.** The provable gain is bounded by \(UB_{switch} - Actual_{best\,fixed}\), the switching upper bound minus what the best fixed setup actually achieves. The relaxation's own slack on fixed layouts adds straight into that number. If the slack is 3 points or more, a "no" under 5% is out of reach no matter how small the true gain.
- **Required first step:** compute the relaxation's bound for each fixed layout and compare it with a replay of that layout. Do this before trusting any switching bound.

**The card's arithmetic is wrong for the skewed splits.**
- With speed ratio \(s\) and minority work share \(m\), free switching raises throughput by \((s-1)m\).
- At \(s = 1.5\): 25%, 15% and 12.5% for even, 30/70 and 25/75 splits. As time saved, that is 20%, 13.0% and 11.1%.
- The card's 11% and 9% for the skewed splits are low by about 2 points.
- Its 20% for the even split is time saved, not throughput.

**3. New sources (not in the ledger).**

- **ATP: Workload-Adaptive Scheduling for Goodput-Optimized Tensor-Parallel LLM Serving with PD Disaggregation**, ACM, DOI 10.1145/3828523.3857038, dated 2026-11-14 (venue not confirmed), [link](https://doi.org/10.1145/3828523.3857038).
  - Quotes: "Rather than changing the TP degree of a running instance, we keep TP specialization stable at the execution layer" and "1.82× that of an enhanced static baseline".
  - Proves: a fixed mix of TP widths with smart routing is a strong rival to switching.
  - Does not prove: any upper bound, and it uses 1500-second Mooncake segments.
- **Adaptive Multi-Node GPU Reconfiguration for LLM Inference Serving**, AMD-sponsored student project summary, year not stated, [PDF](https://assets.swoogo.com/uploads/7907950-0d89fa6a1a89367f836d5b8e5c648a11.pdf).
  - Quote: "re-partitioning per window is worth ~15% over the best static shape".
  - Proves: someone has a hindsight-per-window estimate on public traces.
  - Does not prove: anything beyond simulation. No proof, no stated targets, no mix rival.
- **Nitsum blog**, WukLab, 2026-05-16, [link](https://mlsys.wuklab.io/posts/nitsum/).
  - Quotes: "Nitsum's SLO-aware scheduler raises this to 28.0" and "The full Nitsum system reaches 33.3 req/s".
  - Proves: a measured +18.9% from dynamic TP over the same scheduler at static TP (14B model, 8 H100s, 70 req/s).
  - Does not prove: anything against a fixed mix, or over hours of traffic.
- **Mixture-of-Experts Serving**, arXiv 2607.17880, [link](https://arxiv.org/abs/2607.17880).
  - Quote: "Our main result is a polynomial-time \(O(\sqrt{\log k})\)-competitive online algorithm".
  - Proves: theory exists for serving with reconfiguration costs.
  - Does not prove: anything about layouts, latency targets or traces.

**4. Queries I ran.**
- "offline optimal oracle upper bound dynamic parallelism reconfiguration LLM serving production trace hours SLO attainment switching cost"
- "metrical task system OR competitive ratio OR hindsight optimal reconfiguration tensor parallel degree LLM inference switching 2026 arxiv"
- The exact title of [L680]
- "how much does runtime parallelism switching help over static mixed deployment heterogeneous replicas TP2 + TP1 router … upper bound, trace-driven, December 2026"
- "ReMP Low-Downtime Runtime Model-Parallelism Reconfiguration … 2606.18741"

**5. What would change my mind.**
- Kill: a source with a proven, target-aware bound over hours of traffic.
- Kill: the relaxation's slack on fixed layouts exceeds 3 points on one hour of trace.
- Raise: the bound stays above 5% against an ATP-style mix at 4 or more groups.

**6. Compute.**
- Laptop, weeks, to build the mixed-integer program, the replay and the slack check.
- About 7–10 GPU-hours to measure step-time envelopes and pauses per layout.
- Zero-GPU variant: published pause times ([L3] 0.2–0.4 s, ReMP 1–7 s) plus a roofline step model, at about ±20% step-time uncertainty.

**7. Verdict: keep as measure-first, with required edits.**
- Restate "no" per fleet size, for example "bound under 5% for 4 or more four-GPU groups".
- Make the rival an ATP-style mix with routing.
- Run the slack check first.
- Fix the arithmetic.

**Status: MEASURE-FIRST, laptop kill-test.**

| Rating | Level | Reason |
|---|---|---|
| Gap confidence | Medium | Closest threats (the AMD summary, [L680], [L380]) are distinct. The AMD project is close in spirit. |
| Upside | Medium | +18.9% measured at small fleet and about 15% in simulation, so a bound above 5% somewhere is likely. The fleet-scale answer is unknown. |
| Relevance | High | At least seven systems ship or propose switching. |
| Scoop safety | Medium | The AMD project and ReMP work on the same traces and problem. |
| Thesis fit | High | Laptop-first, public traces, a provable result, cheap GPU validation. |

---

## C11''. Do single-node measurements still rank layouts once expert or tensor parallelism spans nodes?

**1. Shortest rejection.** For the largest wide-EP deployments the premise is weaker: NVL72 racks make multi-node TP and EP flat over NVLink. And DeltaAI's Slingshot cannot run DeepEP across nodes [L231], so any measurement there uses a different expert-exchange path from production. This narrows the card but does not reject it, because HGX nodes over InfiniBand remain common (see the InferenceX counts below).

**2. Attacks.**
1. **Novelty: Survives, narrowly.**
   - [L686] covers ranking inside one node and pipelines across two nodes, plus two-node collectives within about 10%.
   - [AIConfigurator](https://arxiv.org/abs/2601.06288) validates disaggregated serving on two nodes, but with TP and EP inside each node.
   - Where the Interconnect Time Goes in MoE Decode (arXiv 2612.24012) checks one point: EP72 on H100s over InfiniBand, using uniform routing.
   - None scores layout ranking when TP or EP itself spans nodes.
2. **Adjacent work: Narrows.** Training simulators already rank layouts across nodes with 0% top-1 regret in [LM-SimBench](https://arxiv.org/abs/2611.14285). What is specific to inference is collectives at decode-sized messages, which are latency-bound: [L698] shows an assumed 2.7 µs against 48–50 µs observed.
3. **Combination: Survives.** Short calibration meets a non-flat network in the small-message regime.
4. **Simplicity: Open.** Planner shortlist plus one check run is the rival. [L686]'s five-candidate shortlist already reaches near-best inside one node.
5. **Scale: Narrows.** On NVL72 the problem goes away. It lives on HGX over InfiniBand or RoCE, and on Slingshot.
6. **Oracle: Open.** Modelling errors are large: 2612.24012 predicts 2,835 tokens/s per GPU with uniform routing against 1,698 with measured routing, 40% lower. But nobody has measured whether such errors flip rankings.
7. **Correctness: Survives.** This is a measurement study.
8. **Feasibility: Open, blocked.**
   - Ground truth costs 33–100 GPU-hours, which needs a new allocation.
   - On DeltaAI only the allgather/reduce-scatter path works across nodes [L231], and [L221] had to disable NCCL buffer registration on that fabric.
   - InferenceX gives a partial laptop test (below).
9. **Relevance: Survives.** InferenceX has multi-node rows on H100, H200, B200 and MI355X with decode TP16 and EP16, plus [L698].
10. **Scoop risk: Narrows.**
    - aiconfigurator keeps adding multi-node communication data [L698].
    - InferaSim [L686] lists an NVIDIA extension as future work.
    - Planners change fast.

**The raw-data question the confirm brief asked: answered.**
- The [InferenceX API](https://inferencex.semianalysis.com/api) states "Published read endpoints do not require authentication."
- For DeepSeek-R1-0528 alone it returned 1,333 rows, 820 of them multi-node. Fields include `prefill_tp/ep`, `decode_tp/ep`, `num_decode_gpu`, and TTFT, TPOT and throughput metrics.
- Same-hardware single-node rows exist: H200 SGLang and TRT, 10–12 per scenario.
- **Caveats:**
  - Multi-node rows are disaggregated Dynamo runs, while single-node rows are aggregated serving. That is a confound.
  - The layouts are vendor-submitted recipes [L145], so the data is pre-filtered and not a sweep.
  - Only 2–19 distinct multi-node layouts exist per hardware, engine and scenario cell, far short of the card's 50 settings.

**Earlier objections, checked.**
- [L686] covering single-node ranking and two-node pipelines: answered by restricting to TP or EP spanning nodes.
- Astra's contradictory "no": answered, since the new "no" is coherent ("shortlist does as well or better").

**3. New sources (not in the ledger).**

- **InferenceX API reference**, SemiAnalysis, [link](https://inferencex.semianalysis.com/api).
  - Quote: "Published read endpoints do not require authentication."
  - Proves: public multi-node TP and EP rows exist. I confirmed 820 rows by query.
  - Does not prove: that the rows form a sweep. They are vendor recipes, with an aggregated versus disaggregated confound.
- **Where the Interconnect Time Goes in MoE Decode**, arXiv 2612.24012, 2026-12-15, [link](https://arxiv.org/abs/2612.24012).
  - Quote: "with the measured, unbalanced routing it predicts 1,698 tokens/s per GPU".
  - Proves: a datasheet link model fits one EP72 InfiniBand point under uniform routing, and routing assumptions move predictions by 40%.
  - Does not prove: anything about ranking.
- **Searching for Plans You Can Actually Build** (moefs), arXiv 2607.18631, [link](https://arxiv.org/abs/2607.18631).
  - Quote: "the actual top-1 (tp8) is not even in the preregistered top-5".
  - Proves: an uncalibrated planner mis-ranks, and calibration fixes it, on one H800 node.
  - Does not prove: anything across nodes.
- **LM-SimBench**, arXiv 2611.14285, [link](https://arxiv.org/abs/2611.14285).
  - Quote (from its table): "Top-1 hit / regret | 1 / 0% | 1 / 0%".
  - Proves: training planners rank layouts well.
  - Does not prove: anything about inference.

**4. Queries I ran.**
- "multi-node tensor parallel expert parallel LLM serving configuration planner accuracy ranking validation across nodes InfiniBand 2026 aiconfigurator multi-node"
- "InferenceMAX InferenceX raw benchmark data multi-node disaggregated EP TP sweep GitHub results json"
- "simulator predicts best parallelism layout cross-node expert parallelism wide EP real hardware validation regret top-1 ranking 2026 arxiv"
- "inter-node expert parallelism decode step time prediction error simulator validated 16 32 GPUs InfiniBand DeepEP … November December 2026"
- Plus the InferenceX API query.

**5. What would change my mind.**
- Raise: an InferenceX retrospective shows calibration from single-node rows mis-orders published H200 or H100 multi-node layouts by more than 5% in several cells, even after controlling for disaggregation.
- Kill: an NVIDIA or AMD planner paper validates layout ranking with TP or EP spanning nodes.

**6. Compute.**
- **Ideal:** 2–4 HGX nodes with eight GPUs each over InfiniBand, 33–100 GPU-hours.
- **DeltaAI:** two nodes of four GH200 each (8 GPUs), only the non-production expert-exchange path, about 33 GPU-hours.
- **Laptop:** InferenceX retrospective, zero GPU-hours, but confounded.

**7. Verdict: keep as measure-first, blocked on compute.** The first test becomes a laptop retrospective on InferenceX, limited to cells where single-node and multi-node rows share hardware, engine and scenario. Its "no" result: single-node-derived predictions order the decisive multi-node pairs at least as well as AIConfigurator's prediction for the same rows.

**Status: MEASURE-FIRST, compute-blocked.**

| Rating | Level | Reason |
|---|---|---|
| Gap confidence | Medium | Threats are fetched and distinct, but planners update monthly. |
| Upside | Medium | Modelling errors of 18 times on collectives [L698] and 40% from routing are documented. Ranking flips are not. |
| Relevance | Medium | Real on HGX and InfiniBand. Fading on NVL72. |
| Scoop safety | Low to medium | aiconfigurator and InferaSim are moving toward this. |
| Thesis fit | Low to medium | Blocked compute, and the DeltaAI fabric is not the production path. |

---

## Ranking

1. **C02''**, measure-first. Highest thesis fit, laptop-first, and a meaningful bound is likely somewhere on the fleet-size map.
2. **C01'''**, the pivot of C01''. Measure-first, cheap laptop kill-test, but low to medium upside.
3. **C11''**, measure-first and compute-blocked. Its laptop retrospective on InferenceX is now possible.

**The single test that separates the top two** is one shared laptop replay over one contiguous hour of a public reasoning-heavy trace, for a 32B dense model on four GH200-class GPUs using a measured or roofline step model. It produces two numbers at once:
- **C02'' relaxation slack:** the bound for each fixed layout minus its replayed attainment. If slack is 3 points or more, C02'' cannot produce its "no" and drops below C01'''.
- **C01''' pooling bound:** the walls-removed gain at 8k–16k outputs with fresh routing. If it is under 5%, C01''' is killed.

I would fund **C02''**, starting with that slack check.

**Assumptions to review:**
- I used Qwen3-32B in BF16 at 0.9 memory utilisation and 3 GB of activations as the reference model for all KV arithmetic.
- ATP's venue is unconfirmed (only the DOI and the date 2026-11-14 were visible).
- The AMD project summary has no stated year.