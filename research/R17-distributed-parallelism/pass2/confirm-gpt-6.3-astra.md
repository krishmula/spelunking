# R17 confirmation review

**Fund C02'' first.** C01'' has a worthwhile empirical question but its proposed experiment cannot establish its causal interpretation. C11'' has a real deployment motivation, but its success and failure criteria overlap, and the public measurements I found do not support the proposed evaluation.

I reviewed only [Part 0 of the candidate cards](/Users/krishna/dev/spelunking/research/R17-distributed-parallelism/candidates.md), using the [adversarial checklist](/Users/krishna/plugins/kstack/skills/research-gap-dossier/references/adversarial-checklist.md) and [decision rubric](/Users/krishna/plugins/kstack/skills/research-gap-dossier/references/decision-rubric.md). No experiments were run.

| Rank | Candidate | Status | Gap confidence | Upside | Relevance | Scoop safety | Thesis fit |
|---|---|---|---|---|---|---|---|
| 1 | C02'' — switching bound | MEASURE-FIRST | Medium | Medium | High | Medium | High |
| 2 | C01'' — TP attribution | PIVOT | Medium | Medium | High | Low | Medium |
| 3 | C11'' — cross-node ranking | PIVOT | Medium | Medium | High | Low | Medium |

The most important new threats are [OrionInfer](https://dl.acm.org/doi/pdf/10.1145/3770855.3817626), which already combines parallelism switching and migration with a migration ablation, and [ATP](https://doi.org/10.1145/3828523.3857038), which already routes requests between fixed TP degrees while changing stage allocations. Both deserve ledger entries.

## C01''. What is left of tensor parallelism's lead once replicas can move requests?

**Shortest rejection.** Equal KV capacity and migration do not identify three independent causes of goodput differences: migration changes the batch distribution and incurs costs, while TP changes both prefill and decode service. Even a successful equivalence test would not show that TP's original advantage came only from KV room.

### Ten attacks

1. **Novelty — Narrows.** [OrionInfer](https://dl.acm.org/doi/pdf/10.1145/3770855.3817626) already measures migration enabled versus disabled in a system offering DP and TP, and explicitly discusses the disadvantage of replicated weights. The surviving contribution is controlled equal-capacity attribution, not combining migration with parallelism.
2. **Adjacent work — Survives.** [To Pool or Not to Pool](https://doi.org/10.1287/opre.2019.1976) shows that dedicated queues with shortest-queue routing can outperform pooling on delay attainment. Its model does not capture growing KV allocations or layout-dependent batch service.
3. **Combination — Narrows.** [L88](https://arxiv.org/html/2605.19775), [L7](https://arxiv.org/html/2406.03243), [L684](https://arxiv.org/html/2605.28095v1) and OrionInfer already supply the separate mechanisms. The research contribution must establish their interaction or identify which remedy works under which measured conditions.
4. **Simplicity — Open.** Compare fresh free-block routing, shortest predicted completion time, and a centralized waiting queue before implementing migration. The [Chutes study](https://arxiv.org/html/2608.13573) shows that routing also changes prefix reuse; a cache-blind baseline is insufficient wherever reuse is enabled.
5. **Scale — Open.** [Chutes](https://arxiv.org/html/2608.13573) finds worse imbalance in smaller pools. The card's slot argument is neither a bound on goodput nor a bound for variable-length growing requests. Sweep request-size dispersion and per-replica KV capacity.
6. **Oracle — Open.** Free KV pooling at fixed replica service curves can bound the value of removing memory partitions under a specified scheduler. It cannot bound TP's entire advantage. The present laptop stop rule could discard a large speed effect.
7. **Correctness — Narrows.** The comparison must distinguish logical KV capacity, physical allocation, transient migration duplication, preemption and recomputation. [OrionInfer](https://dl.acm.org/doi/pdf/10.1145/3770855.3817626) reports that its replicated-weight design retains a KV disadvantage. [vLLM Router RFC #430](https://github.com/vllm-project/router/issues/430) also identifies token continuity as an engine-level requirement.
8. **Feasibility — Open.** One four-GPU node is sufficient for the surviving question. The unconfirmed allocation, migration implementation and missing service profiles are blockers, not evidence of infeasibility.
9. **Relevance — Survives.** [Chutes](https://arxiv.org/html/2608.13573) observes instance imbalance and TTFT deterioration at high token load. [Llumnix](https://arxiv.org/html/2406.03243) directly demonstrates fragmentation under a serving workload.
10. **Scoop risk — Narrows.** OrionInfer, [SiDP](https://arxiv.org/html/2605.28095v1), the [vLLM migration RFC](https://github.com/vllm-project/router/issues/430), and [Nitsum](https://arxiv.org/html/2605.05467) leave little protection for a mechanism paper. Publish a controlled decision rule or reproducible attribution result.

### The experiment does not identify the proposed causes

Let \(G(l,c,r)\) be joint-target goodput for layout \(l\), logical capacity \(c\), and routing/migration policy \(r\). Let \(C_D,C_T\) be natural replica and TP capacities, \(r_0\) fresh routing and \(r_m\) migration.

There is a legitimate, exact ordered decomposition:

\[
\begin{aligned}
G(T,C_T)-G(D,C_D,r_0)
={}&[G(T,C_T)-G(T,C_D)]\\
&+[G(T,C_D)-G(D,C_D,r_m)]\\
&+[G(D,C_D,r_m)-G(D,C_D,r_0)].
\end{aligned}
\]

These terms measure:

- The effect of capping TP's KV capacity.
- The residual TP-versus-migrating-replica difference.
- The realized effect of migration on replicas.

They do **not** measure pure room, speed and pooling respectively. The residual includes imperfect migration, migration cost, different batch formation, scheduler behavior, prefill service, decode service and any capacity-by-service interaction. The final term can be negative even when perfect pooling would be valuable.

A counterexample: natural TP goodput 120, capped TP 100, fresh replicas 90, migrating replicas 100. The proposed test says “yes,” yet migration contributed 10 of the original 30 requests/s gap. The advantage was not only KV room.

Conversely, suppose capped TP achieves 100, fresh replicas 90, migrating replicas 93, and genuinely free pooling of replica KV achieves 102. A “no” does not establish superior TP step time. The migration mechanism failed to realize the pooling potential.

The missing contrasts are:

1. Replica routing without migration.
2. Replica routing with perfect instantaneous feasible migration, retaining local allocation limits.
3. Replica routing with genuinely shared capacity, removing local allocation limits.
4. Replica routing with measured migration costs.
5. Capped and uncapped TP with measured prefill and decode service curves.

A shared pool can fit a request larger than any one replica's KV capacity; migration cannot. Those are different counterfactuals even when migration is free.

Use a fixed order for attribution and report sensitivity to alternative orders. If the interactions are large, report them as such instead of asserting additive causes.

### Arithmetic and first-test objection

- [L88](https://arxiv.org/html/2605.19775) reports 6.15× versus 4.9× speedup on its 32B example: \(6.15/4.9-1=25.5\%\) relative throughput advantage. Its stated available-memory comparison yields \(133/77-1=72.7\%\) more room. These numbers establish substantial possible headroom, not the share attributable to each cause.
- [Llumnix](https://arxiv.org/html/2406.03243) measures fragmentation of 7.9% versus 0.7% during a busy period: 7.2 percentage points recovered. Even granting linear conversion of all recovered room, \(0.993/0.921-1=7.8\%\) is an illustrative capacity ratio, not a goodput bound.
- For four equal local capacities \(C\) and equal fixed request footprints \(s\), the difference between \(\lfloor4C/s\rfloor\) and \(4\lfloor C/s\rfloor\) is at most three. Thus \(3/16=18.75\%\) and \(3/64=4.69\%\) are relative slot ceilings under those assumptions. The result does not bound queueing delays or SLO attainment, and says nothing about variable-length fragmentation.
- A full replica and a second replica that can accept the next request are ordinarily evidence that **routing can solve the placement**, not evidence that migration is needed. The useful event is a request that cannot be admitted anywhere despite adequate aggregate free space, or a growing resident request that cannot continue without moving somebody.
- The [Chutes data](https://github.com/HarvardMadSys/chutes_workload) describes served traffic. Do not treat its observed start and finish times as counterfactual admission, occupancy or completion histories under a new policy. Reconstruct the serving process, declare the arrivals proxy and run uncertainty checks.

The stop condition belongs to the **migration subclaim only**. A pooling oracle under 5% can coexist with a large capped TP advantage due to prefill speed.

### New sources

- [OrionInfer: Low-Overhead Parallelism Switching and Live Migration for Efficient LLM Serving](https://dl.acm.org/doi/pdf/10.1145/3770855.3817626), 2026, KDD ’26. “Orion- disables migration-based load balancing.” Table 1 is a direct migration ablation on Qwen2.5-14B. The paper also identifies reduced KV capacity from replicated weights. It does not supply the equal-capacity, independent-replica, three-cause decomposition.
- [To Pool or Not to Pool: Queueing Design for Large-Scale Service Systems](https://doi.org/10.1287/opre.2019.1976), 2020 as cited on the publisher page, *Operations Research*. “The servers’ additional idleness resulting from the dedicated structure will be negligible when the system scale is large.” Establishes a strong queueing rival and a warning against assuming pooled service dominates delay attainment. Does not model KV state.
- [[RFC] In-flight generation migration and token continuity](https://github.com/vllm-project/router/issues/430), 2026, vLLM Router GitHub RFC, open when fetched. “Migration is an engine/backend capability, not a retry policy alone.” Establishes active upstream interest and implementation requirements, not an evaluated balancing algorithm.

### Queries run

- `2026 tensor vs data parallel LLM serving why TP wins equal KV cache capacity isolated memory pooling migration goodput replicas controlled ablation`
- `2026 LLM TP DP serving migration stranded capacity pooled KV cache least loaded replicas production trace Chutes CrossPool goodput`
- `site:github.com 2026 vllm dynamo RFC live migration KV aware routing load imbalance free blocks dynamic parallelism switching DP TP elastic serving`
- `GPU cluster memory fragmentation migration packing resource pooling queueing pooled versus independent queues load balancing join shortest queue`

### What would change my mind

A validated replay showing that free feasible migration recovers at least 5% over strong fresh routing in a realistic, non-overloaded regime, followed by a real-GPU measurement that distinguishes its benefit from altered service rates. Alternatively, a reproducible counterexample where capped TP retains a material advantage despite an optimistic replica oracle would justify a service-curve paper.

### Compute

- **Ideal:** four GH200s, one dense model fitting a single GPU, KV heads divisible by all TP degrees, matched request streams, fixed precision and scheduler configuration. Include real migration.
- **Smaller:** two GH200s, TP2 versus two TP1 engines, plus the replay counterfactuals. This preserves capacity release, partitioning and speed differences, but not the four-way scaling result.
- **Budget correction:** the stated design has four layouts and two KV settings, whereas its estimate uses three layouts and three conditions. The full \(4\times2\times3\times2\times5\times4/60=16\) GPU-hours excludes warm-up, calibration, migration integration and additional controls. A two-GPU, three-arm, two-capacity, three-load, two-repeat screen costs \(3\times2\times3\times2\times5\times2/60=6\) GPU-hours before setup. Some duplicate capacity settings can be removed.
- **Readiness:** conditional on allocation confirmation. Laptop replay is feasible on selected trace partitions, not by assuming the entire trace fits memory.

### Verdict — PIVOT

**Smaller question:** At fixed aggregate logical KV capacity, by how much does feasible request migration close the joint-target goodput gap between fresh-routed independent replicas and TP, and how much of the gap remains even under free feasible migration?

**No:** No preregistered non-overloaded cell has at least 5% improvement from feasible migration over fresh routing, or the best feasible migration remains more than 5% below TP in the specified target regime. These are separate tests; report separately. Neither outcome alone attributes the residual to decode step time.

Use a noninferiority criterion relative to TP, e.g. \(G_D/G_T\ge0.95\), with confidence intervals. The original “within 5%” and “at least 5% remains” overlap at equality.

**Ratings**

- Gap confidence — **Medium:** OrionInfer overlaps strongly, but not the controlled counterfactual comparison.
- Upside — **Medium:** substantial reported raw TP and fragmentation differences; no demonstrated incremental goodput benefit over strong routing.
- Relevance — **High:** production load imbalance and measured serving fragmentation.
- Scoop safety — **Low:** multiple recent systems already combine the relevant mechanisms.
- Thesis fit — **Medium:** bounded hardware needs, but causal validation and migration integration are substantial.
- Kill-test cost — **Medium:** local screening is cheap; decisive validation requires at least two GPUs.

---

## C02''. How much could any layout-switching policy win on hours of real traffic?

**Shortest rejection.** No rejection of the restricted empirical-bound question. A bound obtained by selecting the best measured layout in each interval or by charging average observed pauses would not be a valid upper bound on arbitrary policies.

### Ten attacks

1. **Novelty — Survives.** [Nitsum](https://arxiv.org/html/2605.05467) uses a 600-second per-step oracle; [L680](https://arxiv.org/abs/2602.07663) supplies a switching-aware fluid benchmark; [ATP](https://doi.org/10.1145/3828523.3857038) formulates an offline makespan problem. None of these fetched formulations establishes the proposed long-trace joint-attainment bound with switching costs and resident requests.
2. **Adjacent work — Survives.** [Circuit-switch scheduling](https://doi.org/10.4230/lipics.fsttcs.2019.27) contains a fixed switching dead time and offline demand maximization, but its demands do not create persistent, growing KV state or per-request prefill/decode deadlines.
3. **Combination — Survives.** The coupling is real: a choice that admits a successful prefill now creates future decode service and memory commitments, potentially making later layouts infeasible. ATP explicitly models KV capacity and phase precedence, but optimizes a different oracle objective.
4. **Simplicity — Open.** Add ATP-style stage-aware routing across the best fixed layout mix, where stage separation is permitted, alongside a calibrated threshold with cooldown and a strong static router. A weak fixed mix would exaggerate switching value.
5. **Scale — Open.** [Chutes](https://arxiv.org/html/2608.13573) supports changing fleet imbalance, not the proposition that regime transitions average away. Common-mode traffic changes can survive arbitrarily large replication. Test contemporaneous windows rather than independently sampled per-replica traffic.
6. **Oracle — Open.** The card has no demonstrated tractable tight relaxation. First establish a valid certificate and measure its slack against exact solutions. The reported 1.5× service ratio does not bound deadline attainment.
7. **Correctness — Survives.** Deadline accounting, retained KV, concurrent reconfiguration, pause overlap and an admissible mapping from real schedules into the relaxation are genuine research constraints. [Flying Serving](https://dl.acm.org/doi/full/10.1145/3797905.3800525) illustrates why changing the layout need not imply an ordinary physical KV copy.
8. **Feasibility — Open.** A local small-instance verifier and coarse large-instance bound are credible; a useful certificate over hours is unproven. One-node measurements are conditional on allocation and obtaining a working switch implementation.
9. **Relevance — Survives.** [Nitsum](https://arxiv.org/html/2605.05467), [OrionInfer](https://dl.acm.org/doi/pdf/10.1145/3770855.3817626) and [ATP](https://doi.org/10.1145/3828523.3857038) establish active demand for adaptive serving and competing deployment strategies.
10. **Scoop risk — Narrows.** [SGLang PR #36191](https://github.com/sgl-project/sglang/pull/36191) and the recent systems make another switch mechanism vulnerable. Protect the contribution by publishing a certified bound, its tightness and the circumstances under which a fixed fleet suffices.

### Is the proposed bound provable?

**Yes, for an explicitly defined service model and policy class. Not as an unrestricted theorem about hardware merely from sampled measurements.**

A defensible proof begins with a set inclusion. Let \(\mathcal F\) be legal schedules for the declared hardware, layouts, engine, migration semantics and workload; \(\mathcal R\) the relaxation. Prove that every schedule in \(\mathcal F\) maps to a schedule in \(\mathcal R\) with at least as many successful requests.

Then, for \(N\) offered requests,

\[
\text{attainment of any legal schedule}
\le U=\frac{1}{N}\max_{x\in\mathcal R}\sum_i z_i.
\]

The proof must address the following:

1. **Request identity and deadlines.** For arrival \(a_i\), first token \(f_i\), final token \(e_i\), and \(n_i\) generated tokens, require successful requests to satisfy \(f_i-a_i\le T_i\) and \(e_i-f_i\le(n_i-1)P_i\), if TPOT excludes the first token. Explicitly define the one-token case. Do not replace mean TPOT with a maximum gap between successive tokens.
2. **Work accounting.** Count prefill and all required decode work. Preserve precedence, including no decode before prefill. Relaxing precedence can be safe but weakens the bound. Ignoring failed requests' work is optimistic and safe for an upper bound, provided the measured baseline cannot silently drop them from the denominator.
3. **Service envelopes.** Every real mixed prefill/decode batch must be representable by the relaxed capacity region. Separately measured pure-phase rates are not automatically a valid joint envelope. A fitted mean is not an upper envelope of attainable service.
4. **Resident KV.** Track at least the unavoidable live state of successful requests, including growth with decode progress. Preserve per-group capacity where justified. Relaxing ownership and allowing free redistribution is safe but may destroy tightness. When a layout shrinks capacity, legal migration, offload, recomputation and preemption options must be included or explicitly excluded from the policy class.
5. **Switches.** Charge only an unavoidable lower bound on lost service for the transitioning GPU group. Do not charge an entire node for a partial transition, forbid an overlap that the real engine permits, or charge a median pause as though every realization were at least that long. A zero-cost relaxation is a valid first certificate.
6. **Time discretization.** Round arrivals earlier, deadlines later and switch costs down, or prove an equivalent continuous-time embedding. Restricting switches to a coarse time grid without compensating slack produces a potentially infeasible upper-bound claim.
7. **Trace boundaries.** Declare warm state, requests crossing windows, treatment of unfinished requests and end-of-window drainage. Counting only completed requests lets a policy improve apparent attainment by delaying failures beyond the observation period.
8. **Optimization certificate.** A feasible solution to a maximization problem is a lower bound. Use a proven optimum, valid dual bound or solver-certified upper bound. A timeout with only a good incumbent proves no negative result.

Tiny exact cases are necessary regression tests for the proof. They cannot themselves prove the relaxation contains all schedules.

**An important distinction:** an empirical service envelope plus a mathematical relaxation gives a certificate conditional on that envelope. Report sensitivity to faster-than-profiled service and lower-than-profiled switching cost. Do not describe the result as a universal hardware impossibility theorem.

### A concrete failure of window-by-window oracles

Consider two layouts, A and B. A completes prefills quickly but cannot decode within target. B decodes quickly but cannot prefill within target. A request arriving in the first window can be prefetched under A and decoded under B in the second window. Neither static layout completes a successful request. An oracle taking the larger number of successful requests from the two independent static histories returns zero, yet a legal switch succeeds.

The reverse bias is also possible: stitching individually good windows can erase resident requests from earlier windows. Thus a pointwise envelope of complete static histories is neither generally a safe upper bound nor a feasible schedule.

This is why [Nitsum's Figure 3](https://arxiv.org/html/2605.05467) is an important comparator rather than a proof of the proposed result.

### Arithmetic and necessary decision rule

The card's 20%, 11% and 9% figures follow from a particular throughput model. Normalize the fast rate to 1 and the slow rate to \(1/1.5=2/3\). If the less frequent regime occupies a fraction \(q\) of wall time, and both regimes have continuous divisible work with no carryover, the better fixed layout achieves \(1-q/3\). Free switching gives

\[
\frac{1}{1-q/3}-1.
\]

For \(q=0.5,0.3,0.25\), this is 20%, 11.1%, 9.09%. These are **time shares**, not generally work shares. The distinction must be fixed in the card. These figures also do not bound joint deadline attainment: moving a large mass of requests just across a deadline can change attainment from near zero to near one despite a small service difference.

There is a much cheaper, universally valid preliminary test. Let \(B\) be the better baseline's attainment on the same offered requests.

- Absolute improvement is at most \(1-B\). If \(B>95\%\), a five-percentage-point improvement is impossible.
- Relative improvement is at most \(1/B-1\). If \(B>1/1.05=95.238\%\), a 5% relative improvement is impossible.
- A baseline at 90% has at most 10 percentage points or 11.11% relative upside, even with perfect switching.

Declare which margin is intended. I recommend **five percentage points** for attainment, and a non-strict success threshold. Then:

- **NO:** \(U-B<0.05\) in every preregistered cell.
- **YES:** a feasible policy achieves at least \(B+0.05\) in at least one preregistered cell, with uncertainty accounted for.
- **INCONCLUSIVE:** the certified upper bound clears the threshold but no feasible policy does.
- **PIVOT:** the relaxation remains too loose to distinguish a valuable improvement from a negligible one after tightening.

A large upper bound is not evidence that implementing a new switching policy will pay off. Require a feasible offline witness before committing to an online system.

### New sources

- [ATP: Workload-Adaptive Scheduling for Goodput-Optimized Tensor-Parallel LLM Serving with PD Disaggregation](https://doi.org/10.1145/3828523.3857038), 2026, [ACM SIGOPS Annual Technical Conference](https://api.crossref.org/works/10.1145/3828523.3857038). “It organizes GPUs into serving instances with different fixed TP degrees, each able to serve either prefill or decoding.” Its offline formulation says “the oracle problem is therefore to minimize the makespan subject to the feasibility conditions above”. This is a serious fixed-width scheduling rival and closely related oracle formulation, but not the proposed maximum-attainment certificate for live layout switching.
- [Online and Offline Algorithms for Circuit Switch Scheduling](https://doi.org/10.4230/lipics.fsttcs.2019.27), 2019, LIPIcs/FSTTCS, DROPS. “the natural linear programming relaxation for the problem has an unbounded integrality gap”. Establishes prior offline switching-cost theory and a warning about relaxation tightness. Does not establish that the specific LLM relaxation has the same gap.
- [[CP][AMD] Add runtime TP/CP switching for MLA](https://github.com/sgl-project/sglang/pull/36191), 2026, SGLang GitHub PR, closed draft when fetched. “keep replicated KV as the safe dynamic-DCP default”. Demonstrates concrete per-batch switching and residency concerns, not a general switching bound or a merged production feature.
- [OrionInfer](https://dl.acm.org/doi/pdf/10.1145/3770855.3817626), 2026, KDD ’26, as above. “runtime switching between data parallelism and tensor parallelism with negligible overhead”. Demonstrates another working adaptive competitor, not a certified all-policy comparison.

### Queries run

- `2026 LLM serving dynamic parallelism switching offline oracle upper bound long trace SLO attainment reconfiguration fixed mixed parallelism KV state`
- `2026 LLM serving offline optimal scheduling TTFT TPOT ILP upper bound goodput real traces dynamic parallelism fixed heterogeneous replicas routing oracle`
- `offline upper bound deadlines throughput scheduling reconfiguration delay optical switches time indexed LP resource pooling fragmented memory bin packing cluster scheduling migration`
- `site:github.com 2026 elastic parallelism TP DP runtime switching RFC vllm SGLang layout change serving dynamic TP`
- The shared routing and production-trace queries listed under C01''.

### What would change my mind

A fetched result giving an admissible, pause-aware upper bound on joint attainment against strong mixed-layout routing on contiguous public traffic would kill the novelty claim. Experimentally, I would stop if even exact small cases routinely show relaxation slack larger than the decision margin and tightening cannot be made tractable, or if all relevant cells are settled by the trivial baseline ceiling alone.

### Compute

- **Ideal:** small exact verifier, scalable relaxed solver, multiple contiguous public traffic windows, then one four-GPU node for engine-specific service and switch calibration. Include a switching implementation actually supported on that layout.
- **Smaller:** two GPUs, TP2 versus two replicas, per-request deadlines and live KV commitments, with fixed service-envelope sensitivity experiments. This preserves the mathematical phenomenon but not the full mixed-fleet comparison. Four GPUs are preferable because they allow one TP2 group plus two TP1 replicas.
- **Local screening:** restrict to a model and contiguous time partitions; start with small exact instances and a free-switch upper bound. At a 15 ms time grid, one hour already has \(3600/0.015=240{,}000\) slots. A naïve per-request, per-slot integer program is not a credible laptop plan. Use event compression, interval demand constraints or decomposed windows with optimistic boundary conditions.
- **GPU budget:** 7–10 GPU-hours means 1.75–2.5 four-GPU wall-clock hours. Credible for a small calibration grid, not enough to assume successful integration and validation of a switching engine. Keep the resource estimate conditional.
- **Readiness:** laptop proof and tightness tests ready; hardware calibration unconfirmed.

### Verdict — MEASURE-FIRST

Retain the question, explicitly conditional on a declared engine and service-envelope model. The first result must be a valid upper/lower sandwich, not a new scheduler.

**Ratings**

- Gap confidence — **Medium:** strong nearby oracle and fixed-layout work exists, but the stateful long-trace certificate remains distinguishable.
- Upside — **Medium:** published switching gains establish plausibility; none of the opened sources establishes the incremental gain over both proposed strong rivals.
- Relevance — **High:** several operating mechanisms and a direct fixed-width alternative make the deployment decision real.
- Scoop safety — **Medium:** mechanism space is crowded, but the particular certified-negative empirical claim is less exposed.
- Thesis fit — **High:** meaningful positive or negative result, local first test, bounded hardware calibration and a reproducible artifact.
- Kill-test cost — **High:** a small exact-versus-relaxed certification test is possible locally, before acquiring GPUs.

---

## C11''. Do single-node measurements still rank layouts once expert or tensor parallelism spans nodes?

**Shortest rejection.** The proposed “no” is not the negation of the question: a calibrated choice can be within 5% of optimal while losing to a shortlist, and beat the shortlist while missing optimal by much more than 5%. The public data I found supports useful failure examples, but not the proposed comparison against a measured optimum.

### Ten attacks

1. **Novelty — Narrows.** [ROCm InferaSim](https://arxiv.org/html/2611.04032) already transfers from local anchors, evaluates cross-node collectives and reports ranking fidelity. Its explicit two-node serving evaluation is PP with TP inside each node, leaving the cross-node TP/EP selection question distinguishable.
2. **Adjacent work — Narrows.** [Primus Tuning](https://cdn.sessionize.com/download/jvapjeg~KwNDfJfM7fXNk88Cd1uzjz.pdf~primus_tuning_pytorchconf2026-v2.pdf) already predicts distributed configurations using single-node measurements and evaluates selection regret. The surviving contribution must isolate serving-specific ranking failures from live KV admission, arrival-dependent batching or collective-path selection.
3. **Combination — Survives.** [AIConfigurator PR #1593](https://github.com/ai-dynamo/aiconfigurator/pull/1593) shows a serving framework can select a different communication path across nodes, and that correcting a path for one engine can harm another. A test of when this changes the winning layout has a real coupling.
4. **Simplicity — Open.** A planner shortlist with one actual cross-node check, a static “avoid cross-node TP when possible” rule, and one network calibration point are strong competitors. [Dynamo issue #10352](https://github.com/ai-dynamo/dynamo/issues/10352) explicitly proposes prefiltering expensive candidate sweeps.
5. **Scale — Open.** [L231](https://arxiv.org/html/2612.17570) establishes a multi-node benchmark space but the tested ordering can depend on demand and KV capacity. A single ladder of increasing GPU counts is not a fixed-budget selection problem. Test independent load, prompt and topology strata.
6. **Oracle — Open.** There is no observed spread in *joint-target goodput* across the full candidate sets. Large collective latency errors alone do not imply large decision regret. Screen sets for both a consequential winner gap and a plausible ranking reversal.
7. **Correctness — Narrows.** Rank comparisons require identical GPU budgets, model precision, admissible workloads, service objectives, tuning allowance and configuration search spaces. A predictor must account for configurations unable to admit the workload. Otherwise the apparent network error can be a feasibility or backend mismatch.
8. **Feasibility — Open.** Public two-node measurements exist, but I did not verify a raw dataset supplying same-budget TP/EP alternatives, matched one-node anchors, request-level joint-target outcomes and repetitions. The original large sweep remains blocked on new compute.
9. **Relevance — Survives.** [AIConfigurator PR #1593](https://github.com/ai-dynamo/aiconfigurator/pull/1593), [SGLang issue #3812](https://github.com/sgl-project/sglang/issues/3812), and [the EFA decode measurements](https://raw.githubusercontent.com/whn09/deepseek-v4-sglang/main/results/RESULTS_decode.md) establish concrete multi-node differences.
10. **Scoop risk — Narrows.** InferaSim, ongoing communication model corrections and Dynamo prefilter work converge on this decision. A generic planner bake-off will age quickly. A mechanistic test of the minimum additional calibration needed is more defensible.

### The stated failure criterion is logically wrong

Define the goodput regret of method \(A\) in a fixed candidate set \(S\):

\[
R_A=1-\frac{G(A)}{\max_{s\in S}G(s)}.
\]

Let the best measured layout achieve 100.

- Single-node calibration picks 98; shortlist picks 100. Calibration is within 5%, **and** the card's “no” holds.
- Single-node calibration picks 85; shortlist picks 80. Calibration fails the 5% target, **and** the card's “no” does not hold.

Use two independent claims:

1. **Absolute transfer:** Does \(R_A\le0.05\) in at least a preregistered fraction of held-out choice sets?
2. **Decision value:** Does \(A\) reduce regret compared with \(B\) under the same total measurement budget?

Specify whether the budget is GPU-hours, elapsed provisioning time, or both. A five-minute eight-GPU check costs twice as many GPU-hours as a five-minute four-GPU anchor. If the shortlist has one check run, it needs a declared fallback rule; otherwise it can merely confirm that its initial choice was bad without identifying a replacement.

Do not report all-pairs rank accuracy as the primary metric. A method can rank almost every pair correctly while making the wrong consequential top choice.

### Public measurements found

| Evidence | What is available | Why it falls short |
|---|---|---|
| [SGLang issue #3812](https://github.com/sgl-project/sglang/issues/3812) | Two eight-H800 nodes over RoCE v2, TP16 versus TP16+EP16; commands and benchmark outputs | Two alternatives, one offered rate, no matched single-node anchors, aggregated latency rather than per-request joint success |
| [DeepSeek-V4-Flash EFA results](https://raw.githubusercontent.com/whn09/deepseek-v4-sglang/main/results/RESULTS_decode.md) | One versus two B300 nodes, five matched per-rank batch points, dispatch-capacity intervention | GPU count changes, not a same-budget ranking set; decode measurements are not joint goodput |
| [SGLang backup results.csv](https://huggingface.co/datasets/crmsndu/sglang-test-backups/blob/1f62b33e9ba8c89c70fc536fe1c66e0036f1640f/results.csv) | Public machine-readable multi-node run summaries, topology, routing, workload and aggregated latency fields | Node count is not proof that the TP/EP group crosses nodes; no verified request-level joint outcomes or complete choice set |
| [L231](https://arxiv.org/html/2612.17570) | Published multi-node vLLM parallelism sweeps | I did not locate an associated raw per-request benchmark artifact in the opened paper or artifact search |
| [InferaSim](https://arxiv.org/html/2611.04032) | Single-node anchors, ranking measurements, two-node collectives, two-node pipeline results | Its two-node pipeline uses TP within each node; collective tests are not served cross-node TP/EP ranking results |

The best immediately useful lead is the SGLang pair. It is suitable for a **sanity check of an assumed error mechanism**, not a thesis-level held-out benchmark.

### Arithmetic

From [SGLang issue #3812](https://github.com/sgl-project/sglang/issues/3812):

- TP16 request throughput: 5.46 requests/s.
- TP16+EP16 request throughput: 5.73 requests/s.
- Relative improvement: \(5.73/5.46-1=4.95\%\).
- Selecting the worse layout gives regret \(1-5.46/5.73=4.71\%\).

Thus, the observed throughput spread between those two configurations is already **below the candidate's 5% regret threshold**. No throughput-based selector can fail the proposed absolute test on that pair. Yet mean TTFT falls from 11,972.90 to 5,950.21 ms, a 50.3% reduction. The joint-target ranking could be consequential, but aggregated numbers do not establish it.

From [AIConfigurator PR #1593](https://github.com/ai-dynamo/aiconfigurator/pull/1593), the reported 16-rank all-reduce discrepancy implies an illustrative serialized difference of

\[
185(48.8-2.7)\,\mu s=8.53\,ms
\]

per decode step. This is not a guaranteed exposed step-time penalty. The PR explicitly observes that the same simplistic repricing would break a validated vLLM case. Its hardware is a GB200 NVL72 segment modeled as four-GPU nodes, not proof of the same effect on Slingshot.

From [the EFA results](https://raw.githubusercontent.com/whn09/deepseek-v4-sglang/main/results/RESULTS_decode.md), at batch 8 per rank the two-node step changes from 21.74 to 17.57 ms when dispatch capacity is reduced:

\[
1-17.57/21.74=19.2\%.
\]

One-node step time was 12.97 ms. The apparent inter-node penalty consequently changes from 8.77 to 4.60 ms without changing the network. This is a useful objection to attributing a ranking reversal to network topology before controlling the actual dispatch configuration.

### New sources

- [Benchmark results of Expert Parallelism on DeepSeek-v3/R1](https://github.com/sgl-project/sglang/issues/3812), 2025, SGLang GitHub issue. “GPU server: 2 * 8 * h800” and “network: ROCE v2 + RDMA”. Directly provides the same-budget cross-node TP16 and TP16+EP16 benchmark outputs. Does not supply the required per-request data or local calibration.
- [Decode results — DeepSeek-V4-Flash, DeepEP v2 on EFA, 1 vs 2 × p6-b300](https://raw.githubusercontent.com/whn09/deepseek-v4-sglang/main/results/RESULTS_decode.md), 2026, public GitHub benchmark report. “The +8.7 ms floor is not an EFA latency floor”. Demonstrates a controllable implementation-dependent contribution to the apparent network penalty, not planner regret.
- [results.csv — crmsndu/sglang-test-backups](https://huggingface.co/datasets/crmsndu/sglang-test-backups/blob/1f62b33e9ba8c89c70fc536fe1c66e0036f1640f/results.csv), Hugging Face dataset, year not independently verified from the opened page. “Model,GPU,# node,workload,topology,parallelism,routing policy,concurrency”. Verifies a machine-readable multi-node results source, not a complete cross-node TP/EP comparison.
- [Primus Tuning: Hybrid Projection and Agentic Search for Distributed Training](https://cdn.sessionize.com/download/jvapjeg~KwNDfJfM7fXNk88Cd1uzjz.pdf~primus_tuning_pytorchconf2026-v2.pdf), 2026, PyTorch Conference North America. “0% selection regret on all three”. Demonstrates direct prior use of single-node projection and measured distributed selection regret for training, not online serving under joint latency targets.
- [[CONTRIBUTION]: opt-in AI-Configurator pre-filter for Profiler THOROUGH candidate sweep](https://github.com/ai-dynamo/dynamo/issues/10352), 2026, Dynamo GitHub issue, closed when fetched. “each candidate is a full `deploy → wait-ready → AIPerf measure → tear-down` loop” (capitalization normalized at sentence start). Establishes a concrete upstream motivation for shortlist-based evaluation and its cost. Does not establish the resulting shortlist's measured decision regret.

### Queries run

- `2026 LLM inference simulator rank correlation multi-node TP EP parallelism configuration regret planner single node calibration measured goodput`
- `github huggingface raw benchmark results multi node DeepSeek EP TP sweep SGLang vllm goodput 16 GPUs json dataset 2026`
- `2026 site:github.com ai-dynamo aiconfigurator multi node TP EP ranking validation measured sweep top k planner issue`
- `2026 LLM inference multi-node EP TP raw dataset results.csv zenodo Alps parallelism Singhania artifact inference configuration choice latency ranking regret`
- The shared dynamic-parallelism repository query listed under C02''.

### What would change my mind

A published artifact with matched anchors and complete cross-node decision sets would substantially improve feasibility. A recent study already reporting held-out goodput regret for this specific transfer would defeat novelty. A pilot in which all legal choices lie within 5% of one another, or a single cheap cross-node calibration eliminates every consequential ranking reversal, would remove the case for a broader planner contribution.

### Compute

- **Ideal:** two full four-GH200 DeltaAI nodes, controlled placement, one dense and one MoE model, repeated same-budget layout sets and matched in-node profiles. Additional topology pairs are needed for a general network-transfer claim.
- **Smaller:** two nodes with two GPUs each, TP4 across nodes versus two node-local TP2 groups, and a supported EP alternative. Match this to separate single-node anchors. A four-GPU experiment confined to one node does **not** preserve the cross-node phenomenon.
- **Screening budget:** three configurations × three loads × two repeats × five minutes × four GPUs / 60 = 6 GPU-hours, plus anchors, startup and failures. If whole nodes are billed, this doubles to 12 GPU-hours before setup. Verify allocation granularity.
- **Full estimate:** \(50\times5\times8/60=33.3\) GPU-hours per pass, or 100 for three passes, before initialization and anchor runs.
- **Readiness:** blocked on multi-node access or substantially better public data. The blocker does not itself justify rejection.

### Verdict — PIVOT

**Smaller question:** For fixed-budget layout choices whose best and worst measured joint goodputs differ by more than 5%, does one calibrated cross-node collective or serving measurement reduce held-out selection regret below 5% compared with a single-node-only predictor and an equal-budget planner shortlist?

**No:** The additional measurement fails to reduce regret by a preregistered meaningful margin, or the strong simple shortlist obtains equivalent or lower regret for the same cost. Report separately whether single-node calibration already meets the absolute criterion.

Preregister the candidate universe independently of predictor output. Do not evaluate only the predictor's proposed frontier. The spread-qualified analysis must be accompanied by the fraction of all decision sets that actually have consequential spread.

**Ratings**

- Gap confidence — **Medium:** close serving and training precedents; the exact cross-node joint-goodput comparison remains distinguishable.
- Upside — **Medium:** substantial implementation-dependent prediction errors, but no demonstrated corresponding goodput regret.
- Relevance — **High:** real multi-node measurements, planner correction attempts and profiling-cost discussions.
- Scoop safety — **Low:** active planner and profiling work directly targets the same operational decision.
- Thesis fit — **Medium:** crisp after rewriting, but dependent on access and a controlled, expensive ground-truth matrix.
- Kill-test cost — **Low:** public data supports screening only; decisive testing requires multi-node hardware.

## Fetch limitations

The direct HTML fetches for [L680](https://arxiv.org/abs/2602.07663) and [L231](https://arxiv.org/abs/2612.17570) initially timed out. I recovered the L680 abstract and the L231 abstract and full text through the search results. My distinction for L680 is consequently based on its verified abstract formulation, not a full-text exclusion of every extension.

The GitHub-rendered page for the EFA benchmark initially returned an empty source listing. The [raw report](https://raw.githubusercontent.com/whn09/deepseek-v4-sglang/main/results/RESULTS_decode.md) opened successfully. I did not verify a downloadable collection of request-level logs underlying it.

## Final ranking and funding decision

1. **C02'' — MEASURE-FIRST.** Best combination of an unanswered question, inexpensive early falsification and a publishable negative outcome. Fund the certificate-tightness test, not a switching implementation.
2. **C01'' — PIVOT.** Strong empirical fallback. Its current attribution and stop rule overclaim what the experiment establishes, but a controlled migration-versus-TP comparison remains useful and potentially within the hardware budget.
3. **C11'' — PIVOT.** Important operational question with credible failure examples. The ambiguous outcome definition and lack of suitable ground truth make it a weaker first commitment.

**The single test separating C02'' from C01''** is a local exact-versus-relaxed switching experiment on small, contiguous trace slices with two layouts, growing resident KV, mixed prompt lengths, joint deadlines, and a real fixed-mix routing baseline. Include adversarial arrivals spanning a regime boundary.

Preregister a **two-percentage-point certificate slack** as a heuristic, smaller than the five-point decision margin. The relaxation must never underestimate the exact optimum. If it stays within two points on most informative cases, gives a tight decision on both sides of the five-point threshold, and admits a credible longer-horizon implementation, continue C02''. If its looseness routinely straddles the decision threshold despite tightening, fund the narrowed C01'' instead.

No candidate merits GO before its kill-test runs.

## Sources

Existing ledger sources reopened for this review:

- [L7 — Llumnix](https://arxiv.org/html/2406.03243)
- [L88 — Understanding Inference Scaling for LLMs](https://arxiv.org/html/2605.19775)
- [L231 — Evaluating Parallelism Strategies in LLM Inference](https://arxiv.org/html/2612.17570)
- [L380 — Nitsum](https://arxiv.org/html/2605.05467)
- [L381 — Flying Serving](https://dl.acm.org/doi/full/10.1145/3797905.3800525)
- [L680 — A Two-Layer Framework for Joint Online Configuration Selection and Admission Control](https://arxiv.org/abs/2602.07663)
- [L683 — Chutes workload repository](https://github.com/HarvardMadSys/chutes_workload)
- [L684 — SiDP](https://arxiv.org/html/2605.28095v1)
- [L686 — ROCm InferaSim](https://arxiv.org/html/2611.04032)
- [L695 — A Year in LLM Serving](https://arxiv.org/html/2608.13573)
- [L698 — AIConfigurator multi-node communication data](https://github.com/ai-dynamo/aiconfigurator/pull/1593)

New sources:

- [OrionInfer](https://dl.acm.org/doi/pdf/10.1145/3770855.3817626)
- [ATP](https://doi.org/10.1145/3828523.3857038) — [venue metadata](https://api.crossref.org/works/10.1145/3828523.3857038)
- [To Pool or Not to Pool](https://doi.org/10.1287/opre.2019.1976)
- [Online and Offline Algorithms for Circuit Switch Scheduling](https://doi.org/10.4230/lipics.fsttcs.2019.27)
- [vLLM Router migration RFC](https://github.com/vllm-project/router/issues/430)
- [SGLang runtime TP/CP switching draft](https://github.com/sgl-project/sglang/pull/36191)
- [SGLang DeepSeek EP benchmark](https://github.com/sgl-project/sglang/issues/3812)
- [DeepSeek-V4-Flash EFA decode results](https://raw.githubusercontent.com/whn09/deepseek-v4-sglang/main/results/RESULTS_decode.md)
- [SGLang benchmark results CSV](https://huggingface.co/datasets/crmsndu/sglang-test-backups/blob/1f62b33e9ba8c89c70fc536fe1c66e0036f1640f/results.csv)
- [Primus Tuning](https://cdn.sessionize.com/download/jvapjeg~KwNDfJfM7fXNk88Cd1uzjz.pdf~primus_tuning_pytorchconf2026-v2.pdf)
- [Dynamo profiler prefilter proposal](https://github.com/ai-dynamo/dynamo/issues/10352)