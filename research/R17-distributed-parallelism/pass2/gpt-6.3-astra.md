Tools available: WebSearch, WebFetch, ReadFile, rg, Glob, Shell, and dynamic-tool discovery. I used read-only searches and source inspection. No experiments, repository changes, or subagents.

# R17 — Independent hostile review

**Fund C01′, conditionally.** It has a plausible unresolved attribution problem, a cheap falsification test, and a viable evaluation on the available machine. C02′ is the best alternative if the contribution is a defensible upper bound rather than another switching controller.

I would reject C06′ as a standalone systems contribution. C04′ has a particularly damaging upper bound that the candidate currently misses. C09′ has a stronger simple rival than the card acknowledges.

All margins below are research heuristics, not established standards. Bounds on throughput are not automatically bounds on SLO attainment.

## C01′ — Stranded KV capacity across replicas

**Shortest rejection.** Matching aggregate KV capacity does not isolate stranding: TP also changes batching, kernel efficiency, scheduling, and the cost of admitting another request. Unless the study separates those effects, its proposed term is a predictive feature with an ambiguous physical interpretation.

### Attacks

1. **Novelty — Survives.** [Understanding Inference Scaling](https://arxiv.org/html/2605.19775) explicitly discusses isolated replica capacity and imbalance, but its TP-versus-DP comparison changes available capacity. I did not find a matched-capacity causal decomposition in the opened sources.
2. **Adjacent work — Narrows.** [The Power of Migrations in Dynamic Bin Packing](https://doi.org/10.1145/3744970.3727319) already studies dynamic packing with restricted and costly migration. The contribution must involve growing KV demand and different service rates, not generic fragmentation.
3. **Combination — Survives.** A request consumes capacity incrementally while its placement changes the rate at which it and its neighbors release capacity. This is a genuine coupling between allocation and service.
4. **Simplicity — Open.** Compare fresh projected-KV routing, least-loaded routing, length-aware admission, and migration on pressure. [Calibrate, Then Route](https://arxiv.org/html/2609.16206v1) reports a relatively small aggregate advantage over simple routing in a different serving architecture.
5. **Scale — Open.** [A Year in LLM Serving](https://arxiv.org/pdf/2608.13573v1) documents operational routing and cache duplication, but does not establish the probability of this exact capacity event. Measure the number of long requests fitting per replica.
6. **Oracle — Open.** Compute the fraction of baseline failures recoverable when a replica could borrow otherwise idle blocks without changing its execution rate. The candidate has not demonstrated enough recoverable failures.
7. **Correctness — Narrows.** Define ownership, prefix sharing, reclaimable cached blocks, reservations, and allocation granularity. Free physical memory and immediately usable logical KV capacity are not interchangeable.
8. **Feasibility — Survives.** Four GH200s suffice for the proposed three layouts if the allocation remains available. A small dense model makes equal-capacity comparisons possible.
9. **Relevance — Survives.** [vLLM's routing fix](https://github.com/vllm-project/vllm/pull/74691) demonstrates a real KV-pressure routing failure; the production workload study independently shows the tension between locality and balancing.
10. **Scoop risk — Narrows.** The [dynamic context parallelism RFC](https://github.com/vllm-project/vllm/issues/29295) proposes coordinated block pools across replicas. Focus on attribution and the decision boundary, not a new pooling mechanism.

### Upper bound and decisive objection

Let \(C_i\) be free allocatable blocks on replica \(i\), and \(d\) the additional blocks needed for an admission. A direct packing failure under flexible placement requires

\[
\max_i C_i < d \leq \sum_i C_i.
\]

An existing request growing on its assigned replica is a different event: its local \(C_i<d\), even though another replica can satisfy \(d\). Count these separately.

For four replicas with equal capacity \(C\) and equal request footprint \(s\), the difference in admission capacity is

\[
\lfloor4C/s\rfloor-4\lfloor C/s\rfloor\leq3.
\]

If each replica fits 16 such requests, the maximum additional occupancy is \(3/64=4.69\%\). At four per replica it is \(3/16=18.75\%\). This is an illustrative bound for equal-sized requests, not a bound for heterogeneous growing requests or goodput. It demonstrates why the number fitting per replica is the relevant experimental axis.

The proposed factorial experiment is insufficient by itself. Add a **same-layout counterfactual**: keep DP's measured service behavior and relax only the individual capacity constraints. Otherwise a crossover cannot be attributed to pool separation.

### New sources

- [A Year in LLM Serving: Workload Evolution, Caching and Load-Balancing](https://arxiv.org/pdf/2608.13573v1), 2026, arXiv. “a one-year production trace containing 6.12 billion requests across 9,174 models.” Establishes an unusually useful workload source with instance identifiers, timestamps, lengths and cached-token counts. Does not provide counterfactual pool occupancy or establish the proposed effect.
- [The Power of Migrations in Dynamic Bin Packing](https://doi.org/10.1145/3744970.3727319), 2025, ACM SIGMETRICS Performance Evaluation Review. “each migration adds a delay of C time units to the item's duration”. Establishes adjacent theory for packing with costly migration. Does not model token generation, changing service rates, or latency targets.

### Queries

- `2026 TP vs DP equal KV cache capacity stranded fragmentation replica routing long requests production traces vLLM preemption`
- `site:github.com 2026 vllm issues dynamic TP DP switching KV cache capacity routing preemption load balancing replicas`
- `distributed systems resource pooling fragmented memory bin packing dynamic migration reconfiguration switching costs offline optimum cloud VM placement`

### What would change my mind

I would reject if a same-layout, optimistic pooled-capacity replay cannot improve held-out goodput by 5%, or if fresh projected-demand routing captures essentially all the improvement. I would support a full study if the residual survives at natural rather than artificially restricted capacity and changes the winning layout.

### Compute

Ideal: four GH200s, followed by a second model or an eight-GPU replication. Smaller: two GPUs comparing independent replicas against TP2, with controlled capacity and a same-layout replay. The two-GPU screen preserves the mechanism but weakens the packing effect. The proposed 10–20 GPU-hours is plausible for a screen, not a comprehensive evaluation.

**Verdict: narrow, measure-first.** At fixed DP execution behavior, how much joint-SLO goodput is lost specifically because KV allocation is partitioned, after fresh demand-aware routing? Does that residual change a held-out TP/DP choice? **No:** optimistic pooling yields less than 5%, or the measured term does not improve the selector by 5%.

---

## C02′ — Value of online layout switching

**Shortest rejection.** Online switching, its implementation, and gains over static layouts already exist. Replaying a longer trace is not a contribution unless the work produces a valid bound on the incremental value of adaptation over a strong switching policy.

### Attacks

1. **Novelty — Narrows.** [Moebius](https://arxiv.org/abs/2606.26607), [Nitsum](https://arxiv.org/html/2605.05467), and [Flying Serving](https://dl.acm.org/doi/full/10.1145/3797905.3800525) substantially cover the mechanism and its practical benefits.
2. **Adjacent work — Narrows.** [Dynamic bin packing with migration delay](https://doi.org/10.1145/3744970.3727319) already formalizes switching costs. A useful bound must account for service queues, deadlines and evolving resident state.
3. **Combination — Survives.** Switching depends on the backlog that the previous layout created. An oracle that independently maximizes goodput in each time window need not describe a realizable trajectory or even a valid upper bound.
4. **Simplicity — Open.** Compare a fixed mixed deployment, a calibrated threshold with hysteresis and a minimum residence time, and the strongest applicable published controller. The incremental gain is unknown.
5. **Scale — Open.** The [year-long workload study](https://arxiv.org/pdf/2608.13573v1) permits measuring correlated demand, but requests observed at one routed instance are not the original fleet arrival stream.
6. **Oracle — Open.** A certified upper bound is the contribution. Neither an independently selected winner per time bin nor a simulator's best policy establishes one.
7. **Correctness — Survives.** Preserve arrival times, outstanding requests, their accumulated SLO debt, KV feasibility, and work completed before each switch. [Moebius](https://arxiv.org/abs/2606.26607) explicitly preserves in-flight state.
8. **Feasibility — Open.** Local bounding is feasible. Faithful replication of Moebius's particular eight-GPU MoE deployment is not confirmed.
9. **Relevance — Survives.** [Moebius](https://arxiv.org/abs/2606.26607) uses a generated 375-second online workload with two bursts and four switches; this leaves meaningful uncertainty about contiguous production workloads.
10. **Scoop risk — Narrows.** [Nitsum](https://arxiv.org/html/2605.05467) already includes a static-versus-oracle motivation and a dynamic controller. The margin for another adaptation paper is small.

### Upper bounds

For baseline attainment \(p\), the greatest possible relative improvement, even with free serving, is

\[
(1-p)/p.
\]

Consequently:

- \(p>95.24\%\) rules out a 5% relative gain.
- \(p>90.91\%\) rules out a 10% relative gain.

Report how much traffic remains after applying those screens. Do not silently restrict the analysis to overloaded windows.

[Moebius](https://arxiv.org/abs/2606.26607) reports 215–434 ms per switch. Four switches over its 375-second workload imply nominal paused time of

\[
4(0.215\text{–}0.434)/375=0.23\text{–}0.46\%.
\]

That is not an attainment-loss bound: concentrated pauses can disproportionately affect deadlines. It does show why mean pause fraction is an inadequate explanation.

At the card's assumed 1.5 speed ratio, one switch costs 0.645–1.302 seconds of break-even phase duration; entering and leaving a phase doubles that to 1.29–2.604 seconds under equal pause costs. This is a saturated fluid calculation, not an SLO theorem.

[Nitsum's ablation](https://arxiv.org/html/2605.05467) goes from 28.0 to 33.3 good requests/s with efficient dynamic TP, a \(33.3/28-1=18.9\%\) increase. This supports importance in one setting, not the proposed incremental advantage over another effective controller.

### New sources

- [A Year in LLM Serving: Workload Evolution, Caching and Load-Balancing](https://arxiv.org/pdf/2608.13573v1), 2026, arXiv. “For each request, we record its timestamp, endpoint, model, user, and input/output token counts.” Provides a promising long-duration workload source. Does not establish that observed starts equal uncensored original arrivals or supply counterfactual schedules.
- [The Power of Migrations in Dynamic Bin Packing](https://doi.org/10.1145/3744970.3727319), 2025, ACM SIGMETRICS Performance Evaluation Review. “a blackout or set-up time is required before the item can restart its execution in the new bin.” Establishes a neighboring switching-cost model, not the joint-SLO objective.

### Queries

- `2026 LLM dynamic TP DP switching reconfiguration cost trace static mixed parallelism goodput oracle inference serving`
- `site:github.com 2026 vllm issues dynamic TP DP switching KV cache capacity routing preemption load balancing replicas`
- `distributed systems resource pooling fragmented memory bin packing dynamic migration reconfiguration switching costs offline optimum cloud VM placement`

### What would change my mind

Produce a relaxation whose feasible set provably contains every legal controller trajectory. Validate it against exact enumeration on tiny workloads. If its residual advantage is under 5% across several preregistered contiguous production intervals, the negative result is interesting. If it is loose, it is not evidence for switching.

### Compute

Ideal: eight GPUs matching the selected published controller and measured direction/occupancy-dependent switch costs. Smaller: four GPUs and a model supporting both layouts, with separately measured preparation, transition and execution costs. Laptop replay can reject weak cases, but cannot calibrate switching hardware. Approximately 10 GPU-hours may buy calibration, not controller replication.

**Verdict: narrow, measure-first.** How much additional joint-SLO attainment can any controller obtain over a calibrated hysteretic policy on contiguous, single-model traffic under measured transition costs? **No:** a certified bound is below 5%. A bound above 5% is inconclusive, not a positive result.

---

## C03′ — Predicting the best fix at an unseen TP width

**Shortest rejection.** Dependency replay, critical-path optimization guidance, and kernel-level inference prediction are existing techniques. A held-out width is a useful validation protocol, not itself a new systems mechanism.

### Attacks

1. **Novelty — Narrows.** [KernelSight-LM](https://arxiv.org/html/2606.28565v2) already combines kernel, communication, host, and serving models. The remaining contribution is ranking actual interventions before observing the target-width trace.
2. **Adjacent work — Narrows.** [Hybrid MPI/CUDA critical-path analysis](https://www.hzdr.de/publications/PublDoc-9225.pdf) already projects optimization effects by recomputing event timestamps.
3. **Combination — Survives.** A wider run can change kernel selection, dependencies, grouping and overlap. Scaling durations on an unchanged graph cannot represent all of those changes.
4. **Simplicity — Open.** Test the [vLLM physical-bound and skew procedure](https://vllm.ai/blog/2026-12-15-when-the-trace-blamed-all-reduce) with a matched information budget. A target-width diagnostic run is an additional, distinct baseline.
5. **Scale — Open.** The vLLM case demonstrates a width-dependent kernel reversal at TP4/TP8. Whether TP1/TP2→TP4 presents comparable transitions is unknown.
6. **Oracle — Open.** Measure the difference between the best and second-best implemented fix, not merely total removable time. If mistakes cost little, better ranking is worthless.
7. **Correctness — Survives.** Rank arrival dependencies, host gaps, graph replay, and collective overlap are not separable additive costs. Check output equivalence and actual selected kernel paths.
8. **Feasibility — Open.** Four GPUs permit a falsification screen. Eight switched GPUs remain a blocker for the strongest proposed test.
9. **Relevance — Survives.** The [vLLM investigation](https://vllm.ai/blog/2026-12-15-when-the-trace-blamed-all-reduce) documents an actual misdiagnosis and a 460-fold reduction in rank stagger after changing a kernel path.
10. **Scoop risk — Narrows.** [AIConfigurator's communication calibration work](https://github.com/ai-dynamo/aiconfigurator/pull/1593) directly attacks extrapolation errors. Avoid positioning this as a generic simulator.

### Upper bounds and baseline fairness

The [vLLM example](https://vllm.ai/blog/2026-12-15-when-the-trace-blamed-all-reduce) reports 4,363 µs versus 4,466 µs for the MoE block at TP4 and TP8:

\[
4466/4363-1=2.36\%.
\]

Eliminating just that regression saves at most \(103/4466=2.31\%\) of the TP8 block, less for the full step. A dramatic trace symptom is not necessarily a valuable intervention.

The same investigation reports that a plain strided layout won 23 of 28 TP4/TP8 configurations. Always selecting it would achieve \(23/28=82.1\%\) accuracy on that particular binary choice. A predictor must beat that kind of prior in **intervention regret**, not simply identify the majority winner.

A separate issue: TP1 contains no multi-GPU all-reduce, leaving only one observed collective width in TP1/TP2 fitting. Extrapolating a collective regime transition from that is underdetermined without an additional model or independent microbenchmark.

### New sources

- [KernelSight-LM: A Kernel-Level LLM Inference Simulator](https://arxiv.org/html/2606.28565v2), 2026, arXiv. “a communication model, and a host-overhead model, composed through a discrete-event scheduler”. Establishes a strong composed inference-model baseline; does not demonstrate ranking and applying unseen-width fixes.
- [Scalable critical-path analysis and optimization guidance for hybrid MPI CUDA applications](https://www.hzdr.de/publications/PublDoc-9225.pdf), originally published 2016; International Journal of High Performance Computing Applications, 2017 issue. “assess the effect of local perturbations on the global program execution.” Establishes prior optimization projection on heterogeneous traces; not TP-width inference extrapolation.
- [feat: multi-node comm data (world 8/16, gb200) + data-driven beyond-node custom-AR fan-out](https://github.com/ai-dynamo/aiconfigurator/pull/1593), 2026, GitHub PR. “how vllm serving avoids that cost is an open question”. Shows that measured collective kernels can disagree with the effective serving path. This is a contributor report, not an independent multi-engine evaluation.

### Queries

- `2026 inference critical path trace replay predict fixes tensor parallelism unseen GPU counts kernel scaling what if simulator LLM`
- `HPC trace replay what if optimization critical path extrapolation process count straggler load balancing MPI performance prediction`
- `site:github.com 2026 AIConfigurator issues TP kernel profiling quantization multi node planner measured validation Pareto inference simulation`

### What would change my mind

Demonstrate multiple independently occurring ranking reversals, measurable decision regret, and predictions frozen before target-width measurement. Include an additive model, a physical-bound/skew rule, and a target-width diagnostic run priced separately. Show why a changing execution graph is necessary.

### Compute

Ideal: eight switched GPUs, multiple model shapes, at least three real interventions plus combinations. Smaller: one four-GPU node with TP1/TP2→TP4, holding the model and workload fixed. The proposed 15–30 GPU-hours leaves little room for failed interventions or replication.

**Verdict: narrow, measure-first.** Can a model that predicts kernel-path and dependency changes reduce actual intervention regret at an unseen width relative to a matched-information simple model? **No:** the simple choice incurs less than five percentage points of avoidable step-time loss, or prediction errors do not improve materially.

---

## C04′ — A mildly slow rank in wide EP

**Shortest rejection.** In the card's own idealized scaling model, even perfect costless load shifting cannot beat immediate ejection by 5% at EP32. The surviving research question concerns finite fault duration, switching costs and SLO cliffs, not steady-state placement.

### Attacks

1. **Novelty — Narrows.** [ViBE](https://arxiv.org/abs/2606.00735) already jointly models hardware variability and expert skew. [vLLM's fault-tolerant EP RFC](https://github.com/vllm-project/vllm/issues/27774) already proposes detection, avoidance, rebalancing and restart.
2. **Adjacent work — Narrows.** [MPI/CUDA critical-path guidance](https://www.hzdr.de/publications/PublDoc-9225.pdf) and ordinary heterogeneous load assignment cover the basic straggler primitive. Duration-sensitive recovery is the unresolved coupling.
3. **Combination — Survives.** Ejection changes membership and expert coverage; shifting experts cannot necessarily remove attention or communication delays. The policy must decide under uncertain remaining degradation time.
4. **Simplicity — Open.** Compare periodic speed-aware expert placement and fewer requests on the slow DP-attention rank, not just an intentionally passive baseline.
5. **Scale — Narrows.** Each rank represents a diminishing capacity share. At EP32 the card's target is structurally difficult under its linear model.
6. **Oracle — Narrows.** The steady-state throughput target fails at EP32 under the stated idealized model. The nonlinear SLO case remains open.
7. **Correctness — Survives.** [EEP](https://arxiv.org/html/2605.10670) reports failed in-flight requests requiring client retry. Planned removal of a healthy-but-slow rank should also be compared with graceful draining.
8. **Feasibility — Open.** No confirmed EP16/EP32 access. EP4 can test detection and migration implementation but does not reproduce the ejection economics.
9. **Relevance — Open.** [ViBE](https://arxiv.org/abs/2606.00735) reports up to 7% kernel-time variation, while [ReviveMoE](https://arxiv.org/html/2602.21140) explicitly leaves subtle slowdowns unresolved. Neither establishes persistent mid-service 5–15% incidents at the proposed frequency.
10. **Scoop risk — Narrows.** [EPIC](https://doi.org/10.1145/3789240.3829201) already implements periodic global shuffle plus instant local adjustment in production. Generic dynamic placement is a weak claim.

### Upper bound

Define slowdown \(s\) as additional execution time, so the degraded GPU has relative service capacity \(1/(1+s)\). Under perfectly divisible work, no communication cost and linear throughput scaling:

- Ejection capacity: \(W-1\).
- Perfect shifting capacity: \(W-1+1/(1+s)\).
- Ignoring the slowdown: \(W/(1+s)\).

The gain over ejection is at most

\[
\frac{1}{(W-1)(1+s)}.
\]

| Width | 5% slowdown | 15% slowdown |
|---|---:|---:|
| EP16 | 6.35% | 5.80% |
| EP32 | 3.07% | 2.81% |

At EP16 with a 5% slowdown, ignoring beats ejection. Perfect shifting's advantage over ignoring is only

\[
s(W-1)/W=0.05(15/16)=4.69\%.
\]

Thus even at EP16 the target has little headroom. Unshiftable work and migration costs generally shrink it further. Conversely, ejection downtime, lost requests, communication nonlinearity and SLO thresholds can invalidate this simple steady-state comparison.

[EEP](https://arxiv.org/html/2605.10670) reports an 11-second recovery pause and an 8-second reintegration pause. For an illustrative EP32 model with a 10% slowdown and a total unavailable interval of 19 seconds, ideal shifting versus ejection over duration \(T\) gives

\[
\frac{31+1/1.1}{31(1-19/T)}-1.
\]

It exceeds 5% for approximately \(T<966\) seconds. This is illustrative only: those pauses were measured for failures, not planned slow-rank removal. The key independent variable is fault duration.

### New source

- [Balancing and Beyond: Communication-Centric Optimizations in Expert Parallelism](https://doi.org/10.1145/3789240.3829201), 2026, ACM SIGCOMM. “a periodic global shuffle based on historical statistics, and an instant node-local adjustment based on real-time routing results.” Establishes an implemented, production-scale rival that accounts for communication and adaptation cost. Does not compare gray-fault ejection with retained degraded ranks.

### Queries

- `2026 MoE inference slow GPU straggler partial failure expert parallelism load balance eject degraded rank production`
- `site:github.com vllm 2026 RFC slow degraded ranks latency EPLB expert migration fault aware elastic EP`
- `HPC trace replay what if optimization critical path extrapolation process count straggler load balancing MPI performance prediction`

### What would change my mind

Show real incident-duration distributions, a material pause or retry cost for **planned** ejection, and a realistic joint-SLO region where ordinary speed-aware placement is insufficient. Distinguish hardware degradation from transient token skew.

### Compute

Ideal: EP16 and EP32 with a reproducible slowdown mechanism and actual repair/reintegration. Smaller: four GPUs for implementation and measured component costs, followed by trace-driven extrapolation. The latter cannot validate the wide-group decision. A 36 GPU-hour balance would buy at most 2.25 hours at EP16 or 1.125 hours at EP32, excluding setup.

**Verdict: narrow, resource-blocked.** When should a serving system drain, retain, or rebalance a temporarily degraded EP rank given uncertain fault duration and measured recovery costs? **No:** a simple duration threshold plus ordinary speed-aware placement stays within 5% of the best policy. Reject the general steady-state EP32 throughput claim.

---

## C06′ — Quantized shard timing for width selection

**Shortest rejection.** Profiling quantized matrix shapes and collective latencies to choose a serving configuration is already implemented. With three candidate widths, measuring them directly is an exact empirical selector and eliminates the stated prediction problem.

### Attacks

1. **Novelty — Kills.** [AIConfigurator](https://arxiv.org/html/2601.06288) already profiles matrix dimensions across FP16, FP8, INT8 and INT4, collects communication primitives and searches serving configurations. The proposed mechanism has the same purpose.
2. **Adjacent work — Kills.** [Open MPI collective autotuning](https://doi.org/10.1109/ipdpsw63119.2024.00141) demonstrates offline, size-dependent tuning. A three-width lookup is an easier instance of this navigation problem.
3. **Combination — Kills.** In the stated card, quantization changes the timing table's shape and precision keys. No additional constraint requiring a new algorithm is identified.
4. **Simplicity — Kills.** With three widths, the exhaustive baseline has the measured optimum on the tested cells, subject to measurement error. The card gives no limit preventing it from running.
5. **Scale — Narrows.** The problem is potentially meaningful over many unseen models, engines and devices, not one model with three widths.
6. **Oracle — Narrows.** A factor-of-two width difference is the minimum adjacent change in a powers-of-two grid. It does not establish a frequent or economically material error.
7. **Correctness — Narrows.** Quantized model quality, actual loaded weight formats, kernel eligibility and KV feasibility can dominate. [AIConfigurator issue 1396](https://github.com/ai-dynamo/aiconfigurator/issues/1396) identifies precisely those confounds.
8. **Feasibility — Survives.** A four-GPU node can test supported formats. The proposed FP4 direction cannot be assumed on GH200.
9. **Relevance — Survives.** The [vLLM investigation](https://vllm.ai/blog/2026-12-15-when-the-trace-blamed-all-reduce) reports kernel-path reversals at smaller shards. The phenomenon is real; the research contribution is weak.
10. **Scoop risk — Narrows.** [KernelSight-LM](https://arxiv.org/html/2606.28565v2) already provides shape-dependent measured and transfer-based prediction tiers.

### Upper bound and decision flaw

Assume the bandwidth estimate is a physical lower bound, with correctly measured additive collectives and no overlap. If the lower bound exceeds the target at width \(w\), the actual execution cannot meet it either. Therefore a selector based on that lower bound normally chooses **too few** GPUs, not too many.

To predict too many GPUs, the baseline must instead be pessimistic: for example, use conservative bandwidth, double-count communication that overlaps, or extrapolate the wrong kernel efficiency. State that mechanism explicitly. Otherwise the claimed direction contradicts the baseline model.

Even ignoring that problem, the table has three precisions and three widths: nine engine configurations before workload variations. A single sweep at each can supply all the batch-size cells. The cost of the proposed profiling method must be compared with those nine sweeps, including setup and validation.

### New sources

- [KernelSight-LM: A Kernel-Level LLM Inference Simulator](https://arxiv.org/html/2606.28565v2), 2026, arXiv. “a single characterization pass yields two products” in its target-measured description, including measured peaks and kernel efficiencies. Establishes an existing shape-aware correction strategy, not the exact proposed GPU-count score.
- [AIConfigurator's prediction fidelity is far from actual GPU benchmarking on Kimi-K2.5-NVFP4](https://github.com/ai-dynamo/aiconfigurator/issues/1396), 2026, GitHub issue. “the error that mattered was the memory/admission one”. Demonstrates that apparent timing-model failures can be feasibility errors. Not a controlled dense-model width sweep.
- [Application-Agnostic Auto-Tuning of Open MPI Collectives Using Bayesian Optimization](https://doi.org/10.1109/ipdpsw63119.2024.00141), 2024, IEEE International Symposium on Parallel & Distributed Processing Workshops. “closely aligning with the tuning achieved through exhaustive sampling.” Demonstrates the established adjacent search primitive, not quantized serving.

### Queries

- `2026 quantization tensor parallel degree selection LLM inference kernel profiling shard shape bandwidth prediction FP8 INT4 planner`
- `site:github.com 2026 AIConfigurator issues TP kernel profiling quantization multi node planner measured validation Pareto inference simulation`
- `HPC MPI autotuning collective algorithm selection microbenchmark shape Bayesian optimization few samples topology GPU clusters`

### What would change my mind

A materially different problem: a strict profiling budget smaller than one end-to-end sweep, transfer to genuinely unseen shapes or engines, and evidence of repeated dispatch discontinuities that established profiling databases cannot represent. That would require a new card.

### Compute

Ideal: multiple architectures including native low-precision support, engines and models. Smaller: four GH200s, supported formats only; 8–15 GPU-hours might establish a useful engineering result. Hardware is not the rejection reason.

**Verdict: kill.** Retain as a diagnostic subexperiment for C03′ or C11′, not a standalone thesis.

---

## C09′ — Residual contention after chunking and priorities

**Shortest rejection.** The strongest production evidence found actively avoids cross-host real-time expert movement, while existing RDMA systems already implement pacing and priority isolation. A synthetic third traffic class can manufacture a problem that a sensible deployment avoids.

### Attacks

1. **Novelty — Narrows.** [TENT](https://arxiv.org/html/2604.00368v2) implements slice-level scheduling and cross-process priority governance. The remaining contribution is the measured residual under a strong, correctly configured baseline.
2. **Adjacent work — Narrows.** [Justitia](https://www.usenix.org/system/files/nsdi22-paper-zhang_yiwen.pdf) already addresses shared RNIC resources and pacing. The novel information must be inference deadlines or collective readiness.
3. **Combination — Open.** Demonstrate that weight migration actually overlaps EP exchange and KV transfer on one NIC in a defensible deployment. [EPIC](https://doi.org/10.1145/3789240.3829201) deliberately restricts real-time migration to the host.
4. **Simplicity — Open.** Correct priority mapping, bounded outstanding bytes, queue-depth caps and separate submission are mandatory. [TokenSpeed's closed pacing PR](https://github.com/lightseekorg/tokenspeed/pull/3996) documents a case where correcting network configuration eliminated the apparent problem.
5. **Scale — Open.** Two endpoints do not reproduce multi-sender incast, receiver-side contention, collective fan-out or competing rails. Vary senders and destination concentration.
6. **Oracle — Open.** Measure how much isolated step time is exposed communication, and the residual excess after static controls. Require equal useful progress for background work.
7. **Correctness — Narrows.** A pacer can trivially protect decode by starving KV and weights. Enforce deadlines, stability of pending bytes, completed transfers and valid expert ownership.
8. **Feasibility — Open.** Shared network cards and controllable, verified traffic classes are essential. Slingshot access alone does not establish those facilities.
9. **Relevance — Narrows.** [Mooncake's service-level PR](https://github.com/kvcache-ai/Mooncake/pull/2525) supplies concrete EP/KV sharing motivation; [EPIC](https://doi.org/10.1145/3789240.3829201) weakens the third-flow assumption.
10. **Scoop risk — Narrows.** [Mooncake's traffic-class RFC](https://github.com/kvcache-ai/Mooncake/issues/2568) explicitly distinguishes scheduling order from hardware channel assignment. Both are moving implementation targets.

### Upper bounds and missing controls

At 400 Gb/s, a 4 MiB chunk has ideal serialization time

\[
4(2^{20})8/(400\times10^9)=83.9\ \mu s.
\]

At 200 Gb/s it is 167.8 µs. At 400 Gb/s, 64 KiB takes 1.31 µs. These are wire-time calculations, not bounds on queueing, completion, GPU stalls or p99.

One 4 MiB blocker contributes less than 5% of a 10 ms step at 400 Gb/s, but six serialized blockers consume approximately \(6(83.9)=503.4\) µs. The outstanding bytes and number of exposed synchronization points matter more than the configured chunk size.

[EPIC](https://doi.org/10.1145/3789240.3829201) reports roughly 42 MB per example expert and 0.8–1.7 ms over RDMA versus 92–210 µs over NVLink. Its decision to avoid real-time inter-host movement is therefore a stronger rival than merely improving the scheduler.

[TENT §5.2.3](https://arxiv.org/html/2604.00368v2) uses 64 KB metadata and 64 MB migration traffic on four 400 Gb/s RoCE links. It reports a 15.1% reduction in mice-flow median latency with stable p99. This is important additional evidence for existing L502, which the ledger had screened without reading the data-plane results. It is not a decode-step or three-flow result.

### New sources

- [Balancing and Beyond: Communication-Centric Optimizations in Expert Parallelism](https://doi.org/10.1145/3789240.3829201), 2026, ACM SIGCOMM. “we restrict real-time rebalance to intra-host transfers.” Establishes a deployment-motivated way to remove one proposed source of interference. Does not exclude periodic inter-host transfers.
- [perf(pd): add opt-in multi-sender RoCE incast pacing for full KV transfers](https://github.com/lightseekorg/tokenspeed/pull/3996), 2026, GitHub PR. “eliminated all spikes with zero code changes and outperformed application-level pacing across the board”. Establishes a concrete adverse result for pacing after fixing priority configuration. This is a contributor-reported KV incast case, not simultaneous expert exchange.
- [[RFC]: Traffic class hint API for TransferEngine — bridging upper-layer semantics (KV / EP / CTRL) to lower-layer SL/TC](https://github.com/kvcache-ai/Mooncake/issues/2568), 2026, GitHub RFC. “priority decides *when* a transfer is sent (queue order); it does **not** decide *which NIC channel* it uses.” Establishes a critical distinction for baseline construction; does not establish deployed performance.
- [Justitia: Software Multi-Tenancy in Hardware Kernel-Bypass Networks](https://www.usenix.org/system/files/nsdi22-paper-zhang_yiwen.pdf), 2022, USENIX NSDI. “tenants/applications compete for multiple RNIC resources”. Establishes the networking precedent and the need to distinguish bandwidth from operation-rate contention. Not inference-aware scheduling.

### Queries

- `2026 RDMA expert parallelism KV transfer expert migration interference priority chunk scheduling pacing p99 MoE production`
- `site:github.com 2026 RDMA KV transfer pacing interference MoE all to all priority issue Mooncake TokenSpeed`
- `RDMA interference isolation priority large small messages pacing NIC queues networking Justitia traffic shaping`

### What would change my mind

Obtain a trace or implementation showing actual simultaneous traffic. Verify per-class NIC counters, queue mapping and sender limits. Demonstrate the residual with equivalent completed background work, then establish that collective deadlines—not merely rate limiting—remove it.

### Compute

Ideal: at least four nodes on configurable InfiniBand or RoCE, with operator access to traffic-class configuration and counters. Smaller: two nodes with a shared NIC and multiple senders, preserving contention but excluding realistic multi-node fan-in. A single NVLink node does not preserve the central mechanism.

**Verdict: narrow, resource-blocked.** Does collective-deadline information improve decode p99 beyond correctly configured network isolation and outstanding-byte limits, at equal background-transfer progress, for observed EP/KV traffic? Include weight transfer only if justified. **No:** static controls remain within 5% of isolation, or deadline pacing cannot improve on a static rate cap without delaying useful work.

---

## C11′ — Five-minute calibration versus planners

**Shortest rejection.** The proposed negative result is internally inconsistent under the natural definition of regret. A five-minute calibration that is already within 5% of the optimum cannot be beaten by more than five percentage points of normalized goodput by a feasible planner.

### Attacks

1. **Novelty — Narrows.** [AIConfigurator](https://arxiv.org/html/2601.06288) and [KernelSight-LM](https://arxiv.org/html/2606.28565v2) provide existing configuration and calibration machinery. The remaining question is decision quality under a fixed measurement budget and topology shift.
2. **Adjacent work — Narrows.** [Open MPI Bayesian tuning](https://doi.org/10.1109/ipdpsw63119.2024.00141) already compares sparse measurements with exhaustive tuning. A generic short-budget search is not new.
3. **Combination — Survives.** The best configuration can change when collective implementation or inter-node placement changes. A topology error can therefore invalidate feasibility, not merely perturb a prediction.
4. **Simplicity — Open.** Require a planner shortlist plus direct validation, random search, nearest measured configuration, cheapest feasible layout and Bayesian search under exactly the same wall-clock budget.
5. **Scale — Open.** Fifty cells can contain almost no independent topology decisions if most differ only in batch size. Count independently launched layouts, not just settings.
6. **Oracle — Narrows.** Fix the contradictory criterion and measure actual margin between feasible configurations before studying regret.
7. **Correctness — Survives.** Failed launches, OOM, unsupported engine paths and missed latency targets are outcomes, not observations to discard. [AIConfigurator issue 1396](https://github.com/ai-dynamo/aiconfigurator/issues/1396) illustrates the problem.
8. **Feasibility — Open.** The required independent ground truth likely exceeds the available allocation once warmup, replicates and failed runs are included.
9. **Relevance — Survives.** [AIConfigurator's multi-node calibration PR](https://github.com/ai-dynamo/aiconfigurator/pull/1593) reports a large engine-dependent estimation error on an actual multi-node path.
10. **Scoop risk — Narrows.** That PR already supplies a direct rival: profile the actual cross-node collective implementation and reuse the measured table. Evaluate transfer beyond the calibration topology.

### Upper bound and protocol correction

Define feasible goodput optimum \(G^*>0\), calibration result \(G_c\), and planner result \(G_p\). With normalized regret \(r_c=1-G_c/G^*\):

\[
r_c\leq0.05\Rightarrow (G_p-G_c)/G^*\leq0.05.
\]

The card's proposed negative criterion cannot simultaneously hold on this metric. If “over 5%” instead means relative to calibration, the absolute maximum is \(1/0.95-1=5.26\%\), leaving a vanishingly narrow discriminator.

Use two separate outcomes:

- Absolute: does calibration achieve at most 5% regret?
- Comparative: does it reduce paired regret compared with the strongest equally budgeted alternative?

Five minutes divided by 50 settings is **six seconds per setting** if exhaustive. That is not enough evidence by itself that calibration is impossible; it establishes that the method must explicitly say what it measures and how it transfers that measurement.

For ground truth, 50 configurations × 5 minutes × 8 GPUs / 60 = **33.3 GPU-hours** for one pass. Three repeats require 100 GPU-hours before launch or warmup. This is a conditional budget calculation, not a measured runtime.

[AIConfigurator's multi-node PR](https://github.com/ai-dynamo/aiconfigurator/pull/1593) reports a model estimate of approximately 2.7 µs against 48.8 µs for a measured 16-rank collective, with approximately 185 such operations per step. Naively multiplying the difference gives \(185(48.8-2.7)=8.53\) ms per step. Its own vLLM counterexample warns against interpreting that as additive exposed time.

### New sources

- [feat: multi-node comm data (world 8/16, gb200) + data-driven beyond-node custom-AR fan-out](https://github.com/ai-dynamo/aiconfigurator/pull/1593), 2026, GitHub PR. “the rows measure the pynccl fallback — the exact serving lane.” Establishes a concrete topology-specific calibration approach and a large before/after accuracy difference. Does not establish end-to-end ranking regret or cross-fabric generalization.
- [AIConfigurator's prediction fidelity is far from actual GPU benchmarking on Kimi-K2.5-NVFP4](https://github.com/ai-dynamo/aiconfigurator/issues/1396), 2026, GitHub issue. “Compared at matched operating points the latency model holds up”. Shows why configuration feasibility and workload matching must precede error attribution. Not a controlled planner comparison.
- [Application-Agnostic Auto-Tuning of Open MPI Collectives Using Bayesian Optimization](https://doi.org/10.1109/ipdpsw63119.2024.00141), 2024, IEEE International Symposium on Parallel & Distributed Processing Workshops. “reduces the tuning time by 95% in contrast to the exhaustive search”. Establishes a neighboring sparse-search approach. Its six-hour search does not validate a five-minute inference calibration.
- [KernelSight-LM: A Kernel-Level LLM Inference Simulator](https://arxiv.org/html/2606.28565v2), 2026, arXiv. “one model-agnostic kernel-microbenchmark sweep on the target GPU”. Provides a published calibration alternative, not a fixed-five-minute non-flat-topology regret guarantee.

### Queries

- `2026 multi node LLM serving planner regret calibration Bayesian optimization topology real GPU configurations goodput benchmark`
- `site:github.com 2026 AIConfigurator issues TP kernel profiling quantization multi node planner measured validation Pareto inference simulation`
- `HPC MPI autotuning collective algorithm selection microbenchmark shape Bayesian optimization few samples topology GPU clusters`

### What would change my mind

A public sweep containing the full decision set, including failures and separate repetitions, would substantially improve feasibility. Show that topology actually changes the optimal choice and that the strongest planner plus one validation run cannot recover it.

### Compute

Ideal: at least two independently characterized multi-node topologies and eight or more GPUs per deployment. Smaller: two nodes with two GPUs each preserve the intra/inter-node distinction, but not the stated eight-GPU claim. An existing measured sweep can support retrospective selection, provided calibration observations and evaluation labels are separated.

**Verdict: narrow, resource-blocked.** Under equal five-minute measurement budgets, does topology-specific calibration reduce paired feasible-goodput regret against published planners plus direct validation on unseen placements? **No:** a simple shortlist-and-validate method also reaches 5% regret, or calibration has no material paired advantage.

---

## Cross-candidate assessment

The most consequential evidence omitted from the cards is:

- **C01′/C02′:** [A Year in LLM Serving](https://arxiv.org/pdf/2608.13573v1) offers a promising production workload source, but the semantics of timestamps, acceptance and routing must be verified before treating it as offered traffic.
- **C03′/C06′/C11′:** [AIConfigurator's multi-node measurements](https://github.com/ai-dynamo/aiconfigurator/pull/1593) show that a microbenchmark matching the advertised collective may still fail to explain serving behavior.
- **C04′/C09′:** [EPIC](https://doi.org/10.1145/3789240.3829201) is a substantial production rival that explicitly prices migration and avoids real-time cross-host expert moves.
- **C09′:** [TokenSpeed's closed pacing proposal](https://github.com/lightseekorg/tokenspeed/pull/3996) is unusually useful disconfirming engineering evidence. Network configuration must be verified before attributing residual interference to a missing scheduling algorithm.

I would not treat any of the seven as ready for a full implementation commitment. The strongest candidates have unresolved oracle or simplicity attacks.

## Final ranking

| Rank | Candidate | Decision | Principal reason |
|---:|---|---|---|
| 1 | C01′ | Narrow, measure-first | Real causal question, inexpensive falsification, accessible hardware |
| 2 | C02′ | Narrow, measure-first | A rigorous residual-value bound could be useful even if negative |
| 3 | C03′ | Narrow, measure-first | Intervention regret is meaningful, but the methods are established |
| 4 | C11′ | Narrow, blocked | Practical decision-quality question; criterion and ground-truth budget need repair |
| 5 | C09′ | Narrow, blocked | Interesting residual, but baseline configuration and deployment realism are unresolved |
| 6 | C04′ | Narrow, blocked | Steady-state headroom largely disappears at the proposed widths |
| 7 | C06′ | Kill | Existing mechanism, trivial exhaustive rival, questionable error direction |

**The one I would fund: C01′.** Release the first allocation only for a same-layout optimistic pooling screen and a fresh demand-aware routing baseline. If the residual cannot change a layout decision at natural capacity, stop. Pivot to C02′'s bounded replay rather than spending the remaining allocation on a more elaborate routing implementation.