# Can replay tell us how many agents to admit?

R16 · T-07 · 26 December 2026 · C2 · **MEASURE-FIRST** · Low confidence in a distinct public gap. Blocked on paired live outcomes and serving hardware. No experiments run.

**The first decision is whether a benchmark needs real tools.** A fast model can send several agents to a small test pool together. Queueing pushes a test past its timeout. A retry competes with the original, and a late result may no longer be useful. Replaying yesterday's recorded waits can miss all three events. This is a hypothesis. The strongest direct comparison available here found dependency replay sufficient in a serial math setting [L7008].

## Shortlist and recommendations

|Test order|Exact question|Already established and strongest threat|Missing test and access|
|---|---|---|---|
|1 · C1 · MEASURE-FIRST · low|Do branch progress differences and the token cutoff gap predict a ≥2-point final accuracy loss better than load alone?|Staggered starts and preemption are known [L7001] [L7002]. Group admission may prevent the effect [L7101].|Screen complete banks locally. Obtain timing data and bound possible loss before using GPUs.|
|2 · C2 · MEASURE-FIRST · low|Does modeling queue, timeout and retry cut held-out cap-selection regret by ≥5 points of oracle goodput over conditional replay?|Selection regret and causal re-entry are established [L7008] [L7009]. Short live calibration may suffice.|Obtain executable tasks and a shared GPU host. Check whether caps can differ meaningfully, then compare with a budget-matched canary.|

**Overall:** no thesis commitment yet. **Current hardware:** C1 offers the cheapest falsification if a complete labelled bank is available. **Measurement:** C2 has the clearer deployment decision. **Larger hardware:** C2 across independently scaled GPU and tool pools. **High risk and reward:** C1 if a serving change silently alters the chosen answer and a simple barrier is too expensive. Test order reflects validation cost. Neither study has demonstrated a decision-changing effect.

## What changes relative to prior work

AgentReplay [L6] makes repeated workloads more stable. AgentServeSim [L7009] p4 preserves re-entry after recorded waits. AIPerf and TensorRT-LLM document agent replay [L7109] [L7103]. Dynamo advises new live capture for changed branches [L7104]. The preregistered comparison [L7008] pp4–9 finds no positive excess loss over live calibration for dependency replay in three model-engine blocks, with conditional upper bounds at most 3.7 points. Live calibration itself can err. Its worst-tie comparison is sensitive to the tie rule.

The reason to extend that comparison is concrete. Continuum [L2008] Fig 12 connects fewer container timeouts to higher pass rate. ToolSched [L3006] Table 2 changes command scheduling on a shared host. TideSand [L7011] p4 shows contention can change reward in either direction. Engine retries can leave work behind [L7010], while production sandbox requests in [L7014] p10 rarely fail. None of these findings establishes the five-point increment. Test the normal regime before engineering a retry storm.

## Falsifiable question

At fixed model, tool capacity, workload and correctness constraints, can a finite tool queue with measured timeout and retry rules choose an active-root cap that loses at least five percentage points less correct on-time goodput than replay using conditional tool delays? Use the same calibration budget. Count accepted, queued, rejected, abandoned and unfinished submissions.

Hypothesis one is that release bursts create queue waits the conditional model misses. Hypothesis two is that retries sustain those waits. If queueing alone explains the decision, remove the second claim. If an inexpensive live sweep performs equally well, the added model has little practical value.

## Smallest decisive study

1. **Establish real support.** Use pinned, isolated coding fixtures with deterministic test commands, a fixed agent loop and a machine checker. Start with a Qwen2.5-Coder 7B class model on vLLM and two CPU tool slots. Use at least two plausible root caps, one below and one above the observed service knee. Preserve root arrival times. Record the actual timeout, backoff, cancellation and retry policy. Include a no-retry control. Do not add retries to a workload that lacks them and then claim prevalence.
2. **Instrument the full path.** Associate each arrival, model turn, tool attempt and retry with one root and parent. Log monotonic enqueue, start, timeout, finish, cancellation acknowledgment, returned observation hash and final verifier outcome. Measure GPU work, host CPU, memory, tool queue depth and KV pressure. Distinguish time in service from time spent waiting. Replaying a wait as service counts queueing twice.
3. **Screen for headroom.** On the same held-out arrivals, run every feasible cap with matched initial state and randomized order. Estimate the spread in correct on-time tasks per hour. If even the worst feasible action is within five points of the best, a selector cannot recover five points. Check whether a timeout actually changes subsequent calls. If only a stress injection changes them, report a boundary case.
4. **Compare fidelity levels.** Flat requests, fixed causal replay [L6], program replay [L7009], empirical waits by tool class, load and recent occupancy, queue-only, queue plus measured retry, then real tool execution. Compare with short live calibration and a simple admission guard [L7017]. Fit service distributions on calibration windows alone. Use deterministic test outcomes or execute from the last valid checkpoint when a tool result changes [L5013]. Charge that execution. Never splice the original continuation onto a changed observation.
5. **Confirm transfer.** Hold out repositories, arrival windows and one capacity ratio. Expand to SGLang and a read-only retrieval service with immutable corpus. Compare provisioned and constrained tools, staggered and bursty arrivals, stable and changing cache pressure, and an independently scaled tool pool. Include actual cross-node timings before making a network claim. Keep performance-sensitive tool outputs separate [L7011].

## Scoring and decisions

For each held-out window let G(c) be verified, on-time root completions per hour at cap c. Use a fixed arrival window and follow each root through its deadline. Charge late work through drain. Define regret as (best feasible G minus G at selected cap) divided by best feasible G. If all caps yield zero, label the window infeasible. Report its frequency. Predeclare a deterministic tie rule and show random and worst-tie sensitivity. Use independent confirmation runs to score choices and estimate oracle noise. Report paired differences by window with 95% intervals clustered by workload and run. Repeated prompts alone cannot measure run variability.

Also report completion and pass fractions over all submissions, false successes, subgroup service rates, p50/p95/p99 task time with censoring, tokens, failed and abandoned work, cost and joules per successful task including host and failed attempts where measured. Keep measured power distinct from estimates. Require identical verifiers, no duplicated external effects, and no more than one percentage point decline in any prespecified difficulty group's verified completion fraction relative to live calibration. Count profiling and validation costs against the benchmark budget.

The following margins are planning heuristics.

- **GO** for a larger study if regret reduction is ≥5 percentage points against the strongest conditional baseline, its paired lower 95% bound exceeds zero, it beats a cost-matched live canary, and the quality constraints hold on independent windows. Require a separate retry ablation before attributing the gain to retries.
- **PIVOT** to a simpler queue if retries are immaterial, or to characterizing replay failure if changed continuations require near-full execution. Re-review any new mechanism.
- **KILL** the proposed model if the upper bound on recoverable regret stays below five points across realistic settings, or a simpler method matches its decisions at equal or lower cost. If intervals span the decision boundary, report inconclusive and determine whether more independent windows are obtainable.

A useful negative result would identify when stored waits are enough and how to detect that cheaply. A publishable positive result needs a transferable boundary, an auditable paired workload and improved decisions on unseen workloads. A simulator with smaller mean timing error alone is insufficient.

## Resources and milestones

The local M5 with 16 GiB can audit trace completeness and run a future small control-flow screen. Public metadata [L18] cannot supply paired correctness. Minimum proposed access is one H100 with 80 GB, a host with 128 GiB RAM and two isolated CPU slots. This tests feedback on one host. The larger target is two four-GPU hosts, 80 GB per H100, 512 GiB host RAM each, NVLink within each, 200 Gb/s between hosts and a separate 32-core tool service. These are requested configurations, not confirmed resources. Runtime and GPU-hours are unknown until a pilot measures arrival rate, task duration and variance. Estimate as devices × occupied hours across caps, methods, replicates and warm-ups. Seek lab access and permitted fixtures before committing. No spending or allocation.

Weeks 1–2 check tool timing and success linkage. Stop on absent support. Month 1 bound regret and compare a canary. Months 2–4 isolate queue versus retry effects. Months 5–8 confirm on a second engine and capacity ratio only after a positive result. Reserve the remaining months for reproducibility, independent evaluation and writing. Recheck new simulator releases before each expansion.

## Other candidates and sources

[C1 and the nine rejected claims](candidates.md) include the full alternative proposal and reasons for rejection. C3–C5 duplicate progress hints, program scheduling and branch state. C6 and C10 run into remote effect semantics. C7–C9 and C11 duplicate vote locks, goal accounting, tool scheduling and session admission. See [independent objections](pass2/panel.md), [reading and unresolved doubts](reading.md), [coverage](coverage.md), [bibliography](catalog.tsv) and [source quotations](ledger.tsv). References are keyed by local L identifiers. The bibliography distinguishes the consulted version from publication status.
