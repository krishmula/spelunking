# Conditional proposal and rejected alternatives

All margins are research design heuristics. No measurements were made for R10. A positive screening result only unlocks validation. It cannot establish novelty.

## R10-C5 · Can we predict when storing fewer bytes makes a server serve fewer people on time?

**Research question.** Given model state geometry, a trace of prefix matches and short isolated timing measurements, can a predictor choose attention KV precision before loaded deployment with lower held-out goodput regret than a calibrated capacity planner, rounded-hit replay or equal-cost direct trials, at unchanged recurrent precision, quality and latency targets?

**Why this could matter.** In [L607], Qwen3.8-27B on H100 with 4,000-token prompts at 1.41 requests/s had the following reported p99 TTFT. This is a single engineering study, not an independent reproduction.

|Shared tokens|BF16 hits|FP8 hits|BF16 p99 TTFT|FP8 p99 TTFT|
|---:|---:|---:|---:|---:|
|0|0%|0%|935 ms|893 ms|
|1,468|18.3%|0%|729 ms|905 ms|
|1,668|36.6%|36.6%|585 ms|605 ms|

Even the last pair differs despite identical hit rates. At 1,468 the gap is 176 ms. An illustrative 800 ms TTFT target separates those two configurations. These observations do not reveal maximum sustainable arrival rates, quality parity or a representative frequency. [L14] models capacity offline. [L23] implements alignment and an exception for packed layouts. [L19] documents alternatives. [L703] already bypasses coarse grids via replay. [L704] jointly manages layer types. [L616] plans for future returns. [L615] calibrates a general predictor. The remaining test is whether **choosing before load testing** saves enough profiling or serving cost once those alternatives are available.

### Claim and mechanism to try to falsify

Hypothesis. Under tight memory and mixtures of returning sessions and new requests, the extra prefill caused by lost restore boundaries can offset increased admissions. Modeling both predicts which configuration wins on unseen sessions with materially less regret than simpler choices. Expect little effect with long aligned continuations, separated pools, dense checkpoints, low demand or few returns. A faster FP8 kernel could dominate either way.

1. Derive physical page sizes from actual backend configuration, including packed paths, padding, speculative layers and minimum alignment. Verify against the allocated tensor sizes. Startup metrics can be stale [L16].
2. Trace each request's longest token match, deepest retained compatible checkpoint, actual restore position and newly computed length. Simulate saves, checkpoint eviction, sharing, active reservations and session returns jointly. For a 512-token hash trace [L405], branch positions are intervals, not points. Propagate all feasible endpoints through candidate block thresholds. Correlated requests must obey one prefix tree. If uncertainty changes the choice, abstain. Never evaluate content quality from hashes.
3. Price the exposed suffix by length, prefix length, batch mix and chunk boundaries using short profiles. Include active-state, page churn and kernel costs. Predict sustainable task completion at the latency targets. Output a choice or abstention with a predicted interval. Charge abstention the cost of direct trials. Test transfer to another engine without fitting on its test traces.
4. Decompose loss by crossing fixed versus adaptive allocation and fixed versus actual restore boundaries. Replay identical kernels where possible. A precision change also changes paths. For identification force the shorter hit on both formats, then force equal capacity, then uncap each. Reject comparisons whose backend cannot implement the intervention. Compare like-for-like quality separately.

### Minimum screen and decisive design

|Stage|Inputs and controls|Decision|
|---|---|---|
|Local screen, first month|Read model geometry and saved boundaries from pinned engine versions. Evaluate exact token traces of at least two independent agent workloads plus append-only chat. Start with matched forks just below and above one checkpoint, at least three returns to expose write policy. Synthetic only checks logic. Use Mooncake hashes as bounds only. Compare lost reusable tokens with perfect retention, coarse rounding, and independent pools.|Stop if even perfect capacity relief cannot change the preferred configuration under credible timing ranges, or fewer than 5% of natural returns can cross an additional boundary in every trace. If hashes alone are inconclusive, seek exact traces.|
|One device falsifier|One FP8-capable H100 80 GB, vLLM pinned revision [L23], supported GDN model with confirmed block change. Hold weights, sampling, backend, recurrent state, prompt lengths, order and offered demand fixed. Compare BF16 and FP8 at both sides of boundaries, a dense control and forced same-hit path. Measure raw and actual allocated bytes, restore lengths, prefill work, step budget and goodput. Reproduce or explain [L607] first.|Stop causal claim if matching boundaries does not remove at least half of excess prefill work or if a current corrected configuration removes the effect. Log unsupported paths rather than counting failures as slow runs.|
|Held-out study|Qwen GDN and Falcon-H1 or Nemotron-H plus dense control. vLLM and SGLang. Compare default and tuned pools, spacing, exact replay, direct short trials, best static choice, capacity-only, rounded replay, calibrated planner and exhaustive oracle. Use implementation or validated equivalent. Omit no strong feasible baseline silently. Separate service classes and shifts.|Require improvement against best viable simple comparison, with uncertainty and quality gates below.|

Use open-loop scaled arrivals from Weka and TraceLab where legally accessible [L10], timed tool returns and burst-preserving time windows. Separately run closed-loop tool tasks. Train or calibrate by earlier sessions and test by later tenant or workload, never split sibling requests across partitions. Cover 1k, 4k, 16k and 32k prompts, short and long outputs, low to saturated demand, tight and ample pools, checkpoint levels 2 and 3 where available. Observe actual batch sizes. Randomize paired trial order and isolate cache state. Repeat across at least five independent arrival windows per family, expand until session-block bootstrap intervals resolve the decision or budget ends.

Goodput is correctly completed original tasks per second meeting both deadlines, at fixed resources. Use p99 TTFT and TPOT limits fixed by service class before seeing comparisons. For a reference sensitivity analysis use 800 ms and 50 ms respectively with half and double limits. Record rejection, retry, cold-start, peak bytes, page occupancy, throughput and energy per correct task where metered. Require per-class task success within one percentage point of BF16 with a paired noninferiority interval. Report per-tenant tails, tool-decision disagreement and total profiling GPU-hours. Fixed-token replay can estimate latency only.

Regret is (oracle goodput minus selected goodput) divided by oracle goodput for positive oracle cells. Report infeasible cells separately. Compare equal profiling budgets, including the cost of calibration and abstention.

- **GO threshold for subsequent research.** Two distinct real workload families show at least 10% goodput penalty from a wrong precision choice. Mean held-out regret at most 5%, at least 5 percentage points better than the strongest equal-budget simple baseline with paired 95% lower bound above zero, quality gate passed. Require independent novelty recheck before commitment.
- **PIVOT.** If only a single version fails, document a regression. If the sign is predictable by rounding alone, publish a reproducible configuration note only if useful. If synthetic boundaries dominate, keep a counterexample and abandon the deployment claim.
- **KILL.** Oracle headroom below 5% across natural workloads, direct trials within 2 points of predictor, or all apparent gains depend on degraded quality. Intermediate results remain inconclusive. Stop at the preset budget and report uncertainty.
- **Publishable outcome.** A reproducible map of sign changes across current implementations with held-out predictive value and causal controls, or a strong negative result showing where a cheap rule matches exhaustive tuning. A single threshold plot repeats [L607].

### Compute and access

Local M5 with 16 GiB can bound geometry and inspect traces. It cannot validate CUDA paths. Smaller meaningful test uses one H100 80 GB and one host with at least 128 GiB RAM. Ideal two H100 80 GB on one NVLink host with 256 GiB RAM to include TP2 and independent replications [L2] [L503] [L631]. No network claim. Request lab or academic cloud access after screening, unconfirmed. Estimate 2–6 GPU-hours for screening assuming 24 short cells of 5–15 minutes. A reduced study of 240 cells × five windows × five minutes costs about 100 device-hours at TP1 before calibration, warmup and replications. TP2 doubles that portion. These are planning assumptions. Precision targets may demand more data. No reservation made.

## Rejected studies, retained to prevent rediscovery

### C4 · Does a saved state change which action wins?

[L18] reports score shifts, [L13] uncontrolled variability. [L12] Table 5, [L603] Table 1, [L601] and [L701] together remove the methodological claim. The useful diagnostic would freeze identical prefix tokens, attention bytes, convolution history, position and kernel path. Fork one categorical action list [L604]. Compare resident versus byte-copied state, recomputed versus copied, and compressed versus copied. Cross prefill splits [L602] separately. Hold all suffix shapes constant, then vary batch size. Measure paired changes in action order, task loss and per-action score margins on real tool sessions. An exact copy mismatch requires debugging first. A new claim would need at least one percentage point excess **wrong actions missed by aggregate agreement**, paired interval excluding zero on two models, and a practical prevention method beating exact checkpoints and bounded suffix refresh. Otherwise stop. Local trace inspection only. One H100 80 GB with instrumented 9B model and 128 GiB host for a screen. Ideal one H200 plus a second backend for replication. Access and runtime unknown. No reason to start this as a standalone thesis.

### C6 · Can one stalled peer consume everyone else's cache?

[L21] supplies a failure case. [L622] already budgets receiver bytes. [L619] addresses the opposite end. [L234] covers separate replay storage. Weighted credits plus first-timeout avoidance is the baseline. A nominal cap alone cannot reclaim bytes. For reconsideration require incident traces with peer, outstanding bytes, arrivals and release timestamps. Compare clustered and scattered delay at equal affected bytes and durations. Calculate oracle healthy goodput recovery after rerouting cost. Stop below 5% headroom or if ordinary credits and circuit breaking come within 2 percentage points of oracle. Require at least 10% healthy goodput recovery with under 2% healthy-path penalty and no unsafe reuse under the documented completion contract. A failed safety check ends the design regardless of speed. Compare staged copies, isolated queues, drain, replica restart and fresh prefill. A negative result would locate the needed fix in transport progress or operational recovery.

Local replay cannot prove device lifetime. Minimum two independent peers and one receiver on real RDMA, three hosts with one H100 80 GB and 128 GiB RAM each. Ideal four hosts with two H100 per host, 256 GiB RAM each, switched 400 Gb/s fabric and shared links. Design targets only [L631]. Incident access, completion guarantees and lab access unconfirmed. Runtime unknown until event rates are known. No fault injection proposed for a live deployment.

### Closest predictor comparisons to require for C5

- [L319] p8 explicitly restricts estimation to full attention and suggests reserving other memory. Implement this approximation before a new model. [L801] provides replay and two trace leads. Block hashes cannot identify arbitrary shorter forks.
- [L320] §5.1 and §7 already simulate multiple serving choices and report recovering an optimum. Its hybrid computation backend combines timing methods. That phrase alone is no evidence about recurrent checkpoints. Check release and checkpoint-event support before proposing new code. If equivalent prediction is supported, end the novelty claim.
- [L615] gives a calibrated alternative. Evaluate under a fixed profile budget. [L703] and [L704] could remove much of the effect by changing the cache itself. If these are unavailable, label the result engine-specific.
