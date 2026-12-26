# R14 candidate inventory and first review

Discovery searched “LLM scheduling trace replay causal endogenous arrivals agent workflow counterfactual ranking”, “LLM single lone prefill arrival short requests dynamic chunking residual blocking FlowPrefill”, “LLM scheduler asynchronous stale scheduling decisions scheduling lag GPU queue host”, production issues and the three frontier streams. Evidence is public, effect sizes below are decision heuristics. No experiment run.

## C1 • Can a redacted trace pick a scheduler?

L-04/05/11/13, endogenous arrivals and identifiability. A completed call can release more work. Removing parent edges can make parallel siblings look like a sequence. [L205] already infers dependencies and compares captured with live loads. [L201] [L235] [L236] make different fields observable. Does masking parent and tool timing change the sign of the paired p95 application completion difference between eager and controlled release [L232], at fixed roots, work and tenant slowdown? Hypothesis: plausible graphs consistent with the same log can reverse a ≥5% advantage under contention. Contribution would be a tested minimum disclosure rule for making a recommendation, with abstention if the sign is ambiguous. Cheap test: mask a known graph and compare serial, observed and earliest-legal schedules. Local CPU feasible if ground truth exists, GPU validation blocked. MEASURE-FIRST, low.

1. Novelty open. Test graph uncertainty against [L205] appendix and fresh replay studies.
2. Adjacent open. Search partial-order replay and sensitivity bounds.
3. Combination survives provisionally. [L232] changes descendants' readiness under the counterfactual policy, unlike comparing token volumes [L205].
4. Simplicity open. Try timestamp and message matching before computing bounds.
5. Scale open. [L203] weakens sibling prevalence. Weight by sessions and traffic separately.
6. Oracle open. Restore all edges and tool delays before adding any estimator.
7. Correctness open. Validate graph against actual spans. Preserve joins and session isolation.
8. Feasibility open. Check field license and complete joins [L236].
9. Relevance open. Test independent traces, including nearly serial traffic [L203].
10. Scoop high. [L205] already validates replay, [L232] already delays release.

## C2 • How much urgent work arrives after the next batch is committed?

L-03/04/06/13/16, control delay. A lone long prompt can use the full budget [L1] [L6]. Queued work can hide an arrival for a second batch [L5]. Does measuring already committed GPU time improve prediction of short TTFT misses over queue size and current chunk duration, across asynchronous depths and TP configurations at matched throughput? Hypothesis: separating input delay, residual executing work and irrevocable queued work predicts when a simple always-on cap wins. Cheap test: paired async on/off, cap on/off, sweep arrival phase. A paper needs transferable policy boundaries beyond the known bug. GPU blocked. MEASURE-FIRST, low.

1. Novelty narrows scope to attribution across deployments. The bug and obvious fix are known [L5].
2. Adjacent open. Search GPU submission queues and blocking analyses.
3. Combination survives provisionally. [L10] uses active deadlines. A request absent at commitment cannot be protected by its own deadline.
4. Simplicity open. Always cap, reduce budget or disable queueing [L6].
5. Scale open. Many eligible requests remove the lone exemption [L1]. Measure conditional and unconditional rates.
6. Oracle open. Count misses recoverable by instantaneous cancellation of unstarted work only.
7. Correctness open. Instrument only. Never cancel a live KV transfer [L3] [L8].
8. Feasibility open. One CUDA device needed, TP requires more.
9. Relevance open. Long prompts reported [L7], frequency of exposed arrivals unknown.
10. Scoop high. Check fixes to [L5], compare finer preemption [L114].

## Early eliminations

These are scoped claims. KILL concerns the proposed contribution. A diagnostic suggested here is a reason to reopen only if the premise changes. All six are blocked for deployment evidence on CUDA, with no allocation confirmed. No hardware request is warranted for a duplicate. Local checks are analytical only. Resource estimates for rejected ideas are unknown because the novelty gate failed.

|Card and lens|Comparative question and proposed mechanism|Why it seemed plausible, test and scale risk|Killing evidence and remaining boundary|
|---|---|---|---|
|C3 L-04/11/13|Can a prompt-specific risk score beat expected-length SJF on variable reasoning jobs at the same tail target?|Long outputs raise the cost of underestimation. Compare top-tail errors against learned rank and aging on one GPU, then burst shifts across replicas.|[L102] already develops distribution-sensitive ordering. [L101] challenges even perfect-length ordering on p99. A new predictor alone is inadequate.|
|C4 L-03/05/07|Can waiting for a sibling or a near completion avert KV admission failures compared with greedy FCFS?|Preserve memory for reuse. First count imminent releases and bypass opportunities in a trace. Under fleet routing siblings can land apart.|[L106] anticipates releases and [L409] waits for shared state. E06 weakens an analogous compression case. Distinct triggers must be isolated.|
|C5 L-04/06/16|Can assigning prefill and decode to different devices increase joint goodput over tuned mixing?|Remove interference on long prompts. First charge transfer bytes and receiver wait. At scale, links and pool imbalance can dominate.|[L303] [L310] [L314] [L341] already cover splitting, counterexamples and adaptive append placement. R08 already asks for improved tuning.|
|C6 L-03/05/14|Can bounding readmission time plus host snapshots prevent repeated reasoning stalls compared with recomputation?|Long remaining service could repay transfers. Count recoverable pauses and compare with admission limits. Host bandwidth can saturate.|[L11] implements the joint mechanism including protected progress. A generic swap revival duplicates it.|
|C7 L-04/08/13|Can restricting released turns reduce p95 workflow duration versus eager release without leaving the engine idle?|Control downstream queue size at joins. Compare fixed caps and risk-aware release at low and high loads. Sparse workloads lose the opportunity.|[L232] attacks this question directly. [L40] tests legal release under deadlines. Keep as controls only.|
|C8 L-06/10/17|Can joint queue shaping and power control reduce energy at matched SLO versus static caps?|Separated stages have different slack. Compare fixed frequency and queue-only control before scaling to multiple power domains.|[L335] includes the coupling and ablation. [L339] adds placement. A cluster power claim would require a different constraint.|

### Pass 1 attack log for C3–C8

Columns follow the skill's attack order. K means Kills, N means Narrows, O means Open. The source in each card supports the kill. Other judgments are conditional screens. None of the open checks was counted as positive evidence.

|ID|Novelty|Adjacent|Combination|Simple|Scale|Oracle|Correctness|Feasible|Relevant|Scoop|
|---|---|---|---|---|---|---|---|---|---|---|
|C3|K [L102]|N [L461]|K score already tested|O age control|O correlated errors|N [L101]|O censoring|O training corpus|O tenant mix|N [L404]|
|C4|K [L409]|N [L106]|K reuse wait exists|O capped wait|O cross-router split|N E06|O abandoned producer|O trace fields|O sibling rate|N [L408]|
|C5|K [L303]|N [L19]|K phases co-planned|N [L310]|O shared link|N [L314]|O ownership|O network|O traffic mix|N [L341]|
|C6|K [L11]|N [L113]|K already bundled|O load cap|O bus pressure|O true pauses|O restore precision|O host pool|N short jobs|N [L11]|
|C7|K [L232]|N [L37]|K release control exists|O fixed cap|O branching|O critical path|O join legality|O spans|N [L203]|N [L40]|
|C8|K [L335]|N [L338]|K ablated jointly|N [L335]|O cap domain|O energy ceiling|O quality|O metering|O shifting demand|N [L339]|

## Pass 2 and ranking

[Panel record](pass2/panel.md) gives each rejection, queries, evidence and reversal conditions. C3–C8 failed pass 1. The panel independently examined C1 and C2.

1. **C1 MEASURE-FIRST, low confidence, blocked on data.** Three reviewers reject a paper today and recommend dropping the idea. One keeps the screen. I retain only the original decision under redaction, because [L32] documents real information loss and [L40] shows deadline sensitivity to ordering. The simple bracket may still settle it. Open checks are real paired data, frequency, superiority over abstention and material upside. Full specification and compute in [dossier](dossier.md).
2. **C2 KILL as a scheduler contribution.** [L24] guards the exact exemption and [L33] charges outstanding work. [L471] also changes interruption boundaries. A cross-engine residual is possible, but no evidence here justifies assigning a thesis to it. C2 remains a diagnostic control, outside the shortlist.

For a reopening only, record planned dispatch, actual send, server receipt, scheduler visibility, irreversible submission and completion [L473]. Compare guard, always cap, async off, PREFLOW accounting and SGLang overlap. A single H100 80GB with 128 GiB host memory and an 8B model preserves submission timing. Four H100 SXM on one NVLink host with 512 GiB RAM test TP1/2/4 [L34]. A hypothetical 4 settings × 5 phases × 3 repeats × 2 models × 5 min is 10 GPU-hours at TP1, 70 across all three sizes before setup. No local equivalent. Institutional CUDA access unconfirmed. Reopen only with evidence that, after controls, committed waiting explains at least 10% of short misses across two implementations at matched throughput. This heuristic is not an experiment recommendation.
