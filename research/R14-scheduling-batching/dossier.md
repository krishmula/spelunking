# When can a public trace tell us which scheduler to use?

26 December 2026 · R14-C1 · MEASURE-FIRST · Low confidence in a distinct public gap · Blocked on paired real data

## Record and scope

T-06, inference scheduling and batching, from admission to cluster allocation. [Constraints](constraints.md) gives the 17 lenses, additional lenses, hardware and prior records. [Coverage](coverage.md) distinguishes discovery from review. The shortlist contains one conditional measurement study. No thesis commitment.

## Summary

Two calls finish in sequence. Did the second need the first answer, or did both wait for one GPU? A public timing log can fit both stories. If we use that log to recommend a scheduler, we might recommend delaying a call that was never free to move. A useful study would show when a small set of disclosed fields supports the same choice as a complete workflow record and when to decline to choose.

Estimate **paired decision regret** under field removal for fixed-work workflow replay. Compare the decision made with reduced fields to the one evaluated on the actual execution graph, holding the arrival process and scheduler inputs fixed.

## Research question

Can a rule based on the orderings and delays consistent with a released trace select between eager and controlled turn release with less held-out p95 application completion regret than timestamp reconstruction or a simple serial/parallel bracket, while covering at least half of eligible workload windows and preserving tenant isolation?

The answer is no if rankings are stable without the rule, a basic bracket performs as well at the same coverage, abstention dominates, or the gain needs disclosing the full graph.

## Background

A root arrives. Its model calls produce inputs to tools and later calls. Once required data and tool results exist, a policy may release the call immediately or wait to limit queued work [L232]. The serving engine determines admission, batch partners and cache hits. Completion of one call changes the next arrival [L31]. A join waits for every required parent. Execution order alone cannot distinguish a true join from serialization under load [L39]. A masked replay must preserve all known causal constraints. In particular, it may not treat a known input as available before its producer.

## What prior work already answers

|Source|Established result or design|Residual question|
|---|---|---|
|[L37] [L457] [L466]|Arrival feedback changes workloads. Logs can eliminate incompatible orderings.|Can we make a specific deployment decision without identifying every edge?|
|[L30] §4 Fig 3|Runtime graph and forced-token replay substantially reduce run variation.|What can an analyst do with a release that lacks this access?|
|[L39] Fig 15|Paired FCFS comparisons differ by under 8% in the reported example. Mixing runs can suggest 12%.|What if it is the same run and only disclosure changes?|
|[L205] and [L32]|Content and timing inference and several replay contracts already exist.|When do cheap reconstructions preserve rankings?|
|[L40] Fig 12 App C|Adding ordering edges among independent calls changes median deadline attainment from 100% to 4% at one rate.|Execution intervention differs from observing a masked trace. The effect size cannot be reused as expected regret.|
|[L31] [L232]|Causal simulation and adaptive control of ready work exist.|Both are controls. Neither algorithm is the proposed novelty.|

## The gap

I did not find a direct estimate of how often real release schemas change this particular paired choice, with a measured tradeoff between erroneous recommendations and abstention. That is a limited search result. The strongest competing answer is to record typed predecessors at source [L30] [L41]. The target audience is analysts unable to reacquire or distribute such records. If data owners can simply include the edges, publish a schema recommendation and stop.

## Why now

Public datasets expose different combinations of timings, tool batches, nested sessions and prefix information [L235] [L236]. A stripped request log with no root identifier cannot support this endpoint [L32]. The availability of controlled replay [L41] makes a paired comparison technically plausible. Access to complete organic workflows remains unconfirmed.

### Which fields can actually be withheld?

|Source|Permitted comparison in the proposed study|Invalid inference|
|---|---|---|
|Azure inference and multimodal traces [L233] [L234]|Preserve request times, lengths and available image counts as load controls.|Never score application completion from a list of requests without verified roots.|
|GitHub Copilot [L235] [L42]|Preserve session, turn, message, initiating party, status and durations. Tool batch request ID matches the generating message. Keep that edge and the batch wall time in the primary mask.|Within-prompt sequence numbers do not establish cross-call dependencies. Sum of tool durations need not equal elapsed time. Removing the known tool link is a stress test only.|
|FreeInference [L236]|Preserve step trigger, link reason, nested subagent under the spawning tool, gateway times and block IDs. Compare flattening separately. Stream raw sessions to retain nesting.|A gateway start cannot by itself establish when all prerequisites became available. Hashed blocks cannot reproduce a specific model's token routing.|
|MAServeBench [L40] [L41]|Use typed state, data and ordering edges to verify the masking and legality checks on fixtures.|A mock fork–join is no estimate of natural incidence or a replacement for private result archives.|

The key comparison holds trace identity fixed. Take one legally accessible rich event log, project it into each applicable schema, then apply the inference rules. Never compare the GHCP population directly against FreeInference and attribute differences to disclosure. If the fields needed to emulate a release cannot be derived honestly, drop that mask and report the missing information.

## Hypotheses

1. Ambiguity matters near load transitions, especially when tool completions bunch before a join. It should matter little with spare capacity or strictly serial work.
2. Typed join counts and predecessor completion offsets may suffice without prompt content. Errors should concentrate in overlapping branches and correlated tool delays.
3. Recovering graph structure may add little after a basic bracket. This would favor the simple check over a new inference method.

## Evidence against

Only 0.225% of logical sibling pairs overlap in one production sample [L203]. Observed overlap is not readiness, but rare branch exposure is the strongest scale objection. Tool duration prediction gains translate weakly to makespan in [L204]. Complete trace capture, abstention and existing simulation are serious alternatives. [Panel](pass2/panel.md) records the objections. There is no measured prevalence or oracle gain for this question.

## Experiments already run

None for R14. E04's scripted deferral result weakened on recorded arrivals in E06. That separate finding motivates holding out organic windows before claiming a gain. It supplies no estimate for C1. No E record allocated.

## Validation plan

All thresholds below are proposed decision heuristics.

1. **Data gate, week 1.** Obtain compatible trace rights and verify root IDs, true predecessor and join links, unblocked times, tool spans, cancellations, original workload order and replayable work. [L41] examples test graph semantics only. [L235] and [L236] define masks, never presume they provide ground truth. If no complete eligible cohort is accessible by week four, stop as data-blocked. Never infer success from synthetic graphs.
2. **Cheapest kill test.** Two competing roots, a fork, a join and an unrelated ready call are the smallest structural example. Smoke-check the logic on it, then sample independent actual sessions across non-overlapping windows. Mask only fields actually omitted by a target release. Compare serial and earliest-legal reconstructions with full truth. Reject impossible graphs. A pair of scenarios is a sensitivity check, not a proof of extremal latency. If even full disclosure changes fewer than 5% of meaningful decisions with a 95% upper bound below 5%, KILL for that population.
3. **Decision point.** GO to a paper study only if two independent held-out application families each exhibit material reversals in at least 10% of windows, the proposed rule reduces relative regret by at least 5 percentage points over the best simple control at matched coverage of at least 50%, the paired 95% interval excludes zero, and no tenant p95 slowdown worsens by over 5%. PIVOT to a measurement note if one inexpensive field or bracket suffices, or only one workload qualifies. KILL if the upper bound on improvement stays below 5 points in both families, the control dominates, or complete graphs are routinely disclosable. Otherwise report inconclusive at the preset sample cap. No automatic GO from a simulator alone.

## Compute requirements

Local Apple M5, 16 GiB. Stream bounded windows and enumerate small graphs on CPU. Local work can establish ambiguity and check logic, with no CUDA claim. Planning envelope of 1,000 windows × 10 alternatives × 2 policies at a hypothetical 0.1–1 CPU-second per replay is about 0.6–5.6 CPU-hours. Profile before allocating. Full enumeration can grow exponentially.

Smallest engine test is one H100 SXM 80GB [L34] and 128 GiB host RAM, Qwen3-8B BF16, vLLM, fixed output tokens. Ideal replication uses two such GPUs on one NVLink node with 256 GiB RAM for separate replicas and changing locality. Two families × three loads × two policies × three repeats × 10 minutes budget six GPU-hours per model on one GPU excluding warmup and collection. Two models on two GPUs at that duration would use 24 GPU-hours. Estimates are design arithmetic, not measurements. Obtain institutional access only after the data gate. Network generalization would require real separate nodes and measured link contention and is outside this claim.

## Learning before implementation

Read [L37], [L39] Fig 15, [L40] Appendix C and [L30] §4 together. Trace the difference between an edge needed for correctness, an order imposed by policy and an order observed by accident. [Reading notes](reading.md) list outstanding doubts.

## Evaluation plan

* Freeze offered roots, fixed outputs, tool durations and tenant weights. Keep the same observable inputs to each online policy, regardless of analyst disclosure. Never let the scheduler see future completions. Recompute cache hits and worker placement rather than freezing outcomes of the old policy. Compare eager release, fixed outstanding limit, and the risk-aware [L232] policy. Use request versus call FCFS [L39] as a second decision. Match work and retain failed and censored roots as failures.
* Independently mask parent IDs, joins, tool delays and ordering precision. Block by application and time before fitting. Cross low load, the goodput knee and overload under real root timings, then perturb burstiness separately. Include serial negative controls and a deliberately invalid timestamp replay. Exclude no-root schemas and disclose the fraction excluded.
* Compare timestamp fallback, content matching when permitted [L205], fully serial, earliest legal, simple bracket with abstention, full graph oracle and always picking the historically better policy. For small windows enumerate legal assignments satisfying known joins, data and resource constraints. For larger windows sample feasible graphs and flag unresolved cases. Sampled ranges do not certify a bound. Test coverage against known hidden graphs. Require abstention on failed calibration.
* Per window divide the full-graph p95 under the selected policy by the best feasible full-graph p95 and subtract one. Define a material reversal as opposite choices with at least 5% full-graph separation. Report ties separately. Compare risk at equal coverage, both tenant-weighted and traffic-weighted. Include TTFT, TPOT, maximum gaps, goodput, memory peaks, rejections, scheduler CPU and correct task completion in live checks. Use block bootstrap by independent day and application, preserving paired roots. Plan up to 1,000 windows with at least 200 roots per p95 window, require adequate independent blocks or leave the result inconclusive. Freeze masks, tuning and endpoints before the final holdout.
* Publishable output would be a reproducible disclosure and abstention rule validated against real traces plus an engine, including failing regimes and a privacy review. A negative result can establish that basic release fields suffice for these policies and workloads. Replay cannot establish unchanged quality under live branching.

## Plan

Month 1 gates access and upside. Months 2–3 validate reconstruction on hidden truth. Months 4–6 calibrate service and compare simple controls. Months 7–9 replicate on an independent family and engine setting. Months 10–12 package consent-compatible fixtures, uncertainty estimates and the paper. Stop at each failed gate.

## Risks and threats

Fast concurrent benchmarking work [L40], low natural overlap [L203], missing joins [L32] and hardware drift can each remove the opportunity. A model that only predicts its own simulator is insufficient. Include live replay of a held-out subset before generalizing.

## Candidates considered

C2 queued prefill is covered by guard and accounting work. C3 risk scoring, C4 waiting for KV, C5 phase separation, C6 preemption recovery, C7 turn holdback and C8 power orchestration all have direct precedents. [Cards and reviews](candidates.md) give the comparisons.

## References

[Catalog with authors, dates, venues and links](catalog.tsv) and [quoted primary evidence including code and trace sources](ledger.tsv), keyed by L number. [Evaluation matrix](matrix.tsv) distinguishes author reports and independent readings.
