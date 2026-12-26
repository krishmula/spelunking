# R11 | Can a serving team predict when speculation will cost more energy?

25 December 2026 · T-01 KV cache optimization and T-02 speculative decoding optimization · MEASURE-FIRST · Low confidence in a distinct public gap

**The best first study is a test of energy predictions under changing demand.** A cheaper batch can make a more expensive service. Finishing early changes the next batch, which changes memory traffic, idle time and wake costs. The strongest challenge is that a calibrated lookup table may already predict the right decision. Test that before building a controller.

There is **no validated thesis winner**. C2 ranks first for a measurement pilot. C1 is the stronger direct KV and speculation interaction and the better local screen. No proposed experiment ran.

## Reading guide

|Question|Artifact|
|---|---|
|How does the field fit together?|[Landscape](landscape.md), [KV](cache/map.md), [algorithms](algorithm/map.md), [serving](serving/map.md)|
|Which works were inspected?|[Catalog](literature.tsv), [matrix](matrix.tsv), [limitations and future work](limitations.tsv), [source ledger](ledger.tsv)|
|Where do findings disagree?|[Synthesis](synthesis.md), [independent comparison](cache/composition.md), [runtime audit](frontier/runtime.md)|
|What was rejected and why?|[23 cards and both reviews](candidates.md), [queries](pass2/queries.tsv), [decisions](decisions.tsv)|
|What could become a study?|[Two proposals with stopping rules](proposals.md), [learning notes](learning.md)|
|What might be missing?|[Coverage](coverage.md), [constraints and lenses](constraints.md), [prior R and E records](prior.md)|

## Ranking and recommendations

|Rank and status|Surviving question|Already answered and strongest threat|Missing evidence and resource readiness|
|---|---|---|---|
|1 C2 MEASURE-FIRST, low gap confidence|Can a forecast beat an idle-adjusted lookup at choosing the lower-energy feasible configuration under bursts?|Batch crossover [L3], effective population [L309], service energy [L350], wake costs [L351], latency rankings robust to bursts [L441].|Unknown oracle regret. Need one exclusive GPU with energy counters. Check existing allocation before seeking lab time.|
|2 C1 MEASURE-FIRST, low gap confidence|Which misses remain worth drafting through after preventing agent history rewrites?|Callo [L1] and stabilization [L2] already exist. Visibility masks [L470] may remove the need.|Missing residual exposure and quality-controlled acceptance. Local history screen possible, raw trajectories and dual-GPU access unconfirmed.|
|C3 KILL|Does free draft memory become useful admission capacity?|Capacity-matched negative and positive cases [L484], hybrid return [L459] and stress adaptation [L450].|Repeated crossings alone do not justify a new system.|

- **Overall:** withhold a thesis commitment. If only one pilot is funded and counters are available, choose C2.
- **Current hardware:** C1's history reconstruction and small-model screen. [L457] supplies a starting point, with miss selection bias. A Mac cannot establish overlapped serving benefit.
- **Measurement:** C2. A result that a simple predictor reliably suffices can be useful if replicated across engines.
- **Larger hardware:** C1 with real prefill and decode devices, then measured network contention. A one-node result should stay a one-node claim.
- **High risk and reward:** C1 if residual opportunities persist. A general account of when preventing work removes the benefit of hiding it could transfer to other stateful services. Evidence does not yet justify an independent third bet.

### Independent assessments

|Axis|C2|C1|
|---|---|---|
|Novelty confidence|Low. Several near-complete component predictors.|Low. Concurrent stale drafting and prevention.|
|Evidence for phenomenon|High for fixed-batch reversals, low for residual regret.|Medium for edited workload cost, low for post-prevention prevalence.|
|Potential impact|High if an avoidable energy loss persists across stacks.|High for long coding sessions, narrow if append-only dominates.|
|Technical depth|Medium to high. Queue feedback and identifiable energy attribution.|High. Conditional selection, exact verification, overlap and task semantics.|
|Feasibility|Medium. One metered device can reject the premise.|Medium for screening, lower for powered live tasks and scale.|
|Reproducibility|Medium. Public clocks and models, driver-dependent idle behavior.|Medium to low. Agent trajectories, tool effects and unreleased components.|
|Thesis fit|Medium. Early negative possible, separable modeling question.|Medium if a trace and exact streaming baseline are obtainable.|
|Scoop risk|High given [L350] [L441].|High given [L1] [L2] [L470].|
|Demonstrated upside|Unknown. Do not substitute peak reported savings for decision regret.|Unknown. Miss-only savings can vanish in the aggregate.|

## C2 research question and gap

Can a model of queue occupancy, verification shape and idle transitions select a lower-energy configuration than a calibrated batch, length and duty-cycle baseline on unseen bursts, while preserving outputs, completion and latency targets? The practical answer is no if feasible oracle savings are below 5% or the simple baseline stays within 5% of that oracle. These are decision heuristics.

Ordinary decoding advances each active request once. Speculation spends more work per round to commit several tokens. [L3] §9 reports the same DSpark-7 setup saving energy on H100 and losing on H200 at batch 64 for Qwen3-4B. [L352] independently reports a large-batch penalty. [L353] reports faster configurations consuming more energy. A service does not get to choose its future batch sizes directly.

The new question is *advance selection*. A fit using observed time [L354] or realized batch is valuable for attribution but can leak the outcome into a forecast. [L309] fits the stable region and explicitly proposes bursty arrivals. [L350] §6.1 excludes speculation. [L441] §6.2 gives a credible null result for burst-induced latency reordering. I did not establish that a more complex model improves energy decisions beyond their combined controls.

## Validation, compute and timeline

Start with one exclusive metered GPU, a supported Qwen3-4B pair, ordinary service and one fixed speculative configuration. Replay matched smooth and bursty arrivals below and near capacity, randomize order and account for idle, wake and drain. Compare the best simple predictor with an independent feasible oracle *before* developing a model. Do not convert a fixed-batch energy result into a fleet claim. See [the full protocol](proposals.md) for counters, controls, trace pairing, hardware, access, budgets, confidence intervals and failure criteria.

|Period|Decision|
|---|---|
|Weeks 1–4|Verify counters and exposed workload. Stop if no feasible decision margin. If metering is unavailable prioritize C1 local reconstruction.|
|Months 2–3|Reproduce strongest controls and pin runtime dispatch. Stop if simple calibration closes the gap.|
|Months 4–6|Freeze predictor and held-out tests. Require accuracy without future information and material energy gain.|
|Months 7–9|Repeat across model, engine or hardware. Narrow claims where transfer fails.|
|Months 10–12|Release replay manifests, calibration, uncertainty analysis and negative cases. Recheck concurrent work before submission.|

No prior E record directly measures either surviving question. E07 motivates separate kernel controls and E06 motivates a locked holdout. No new E identifier assigned.

## References

All bracketed IDs resolve in the [ledger](ledger.tsv). Join on evidence_ids in the [catalog](literature.tsv) for authors, source date and venue. Read [limitations](limitations.tsv) with its locators in the [matrix](matrix.tsv). Publication status is conservative where only arXiv was checked. Index-only entries are never evidence.
