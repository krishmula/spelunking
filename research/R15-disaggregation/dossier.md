# Can recovering one failed handoff cause another?

26 December 2026 · R15 · T-06 · **MEASURE-FIRST, low gap confidence. No thesis recommendation yet.**

## Record and scope

This record maps disaggregated inference from single-device scheduling to remote storage, racks and independent execution pools. All 20 initial lenses and four later catalog additions are in [constraints](constraints.md). [Prior work](prior.md) explains why the earlier routing, pacing, caching and speculation questions were not reopened. The available M5 Mac has 16 GiB. Neither incident logs nor accelerator access are confirmed. The one-year timeline is a planning assumption.

|If you want to…|Start here|
|---|---|
|Understand the field|[Landscape](landscape.md) · [Reading order](reading.md) · [Cross-paper synthesis](synthesis.md)|
|Check the evidence|[Catalog](literature.tsv) · [Matrix](matrix.tsv) · [Author limitations](limitations.tsv) · [Source index](references.md) · [Ledger](ledger.tsv)|
|Assess novelty|[Candidates and both passes](candidates.md) · [Panel](pass2/review.md) · [Decisions](decisions.tsv)|
|Plan validation|[Experimental designs](proposals.md) · [Code audit](frontier/operations.md) · [Coverage](coverage.md)|

Of 883 retained discovery records, 215 works were screened directly, including 65 targeted full-text reviews. Two of four panel members returned complete reviews. No experiments ran.

## Summary

**Choose the split by the queue it removes and the dependency it adds.** At low load two independent replicas may start prompts sooner [L106]. Under interference the split can protect active decodes [L102]. A strong colocated baseline can recover much of that benefit by changing chunks, parallelism and routing [L103] [L202] [L216]. No portable minimum GPU count emerged. Count links crossed and queues created before scaling up. On shared equipment, compare each tuned allocation at the same delivered service, including failures, spare pools and power [L116] [L401] [L502].

The most defensible next question concerns recovery. A decoder can redo a prompt after a failed read. If that work delays the messages keeping other reads valid, it could cause additional failed reads. Heartbeats typically have seconds of margin and recomputation is opt-in [L508] [L509]. First find out whether the necessary timing occurs in real logs. A scheduler would be premature.

## Research question

Can capping failed-load recomputation by remaining lease slack improve the share of original calls delivered on time after a transient disruption, compared with the best retry budget, lease length, upstream admission and fixed cap, without hurting healthy clients or changing output? The answer is no if recovery does not cause extra declines, or if a simple control closes the gap. This is R15-C6.

## Background

A prefiller retains KV while a decoder prepares to read it. The decoder starts renewing eligible leases upon scheduler admission. A router holding work earlier does not renew it [L512] [L508]. The decoder refuses a read near expiry and checks again at completion. Discarding uncertain data protects against stale reads [L510] [L515] [L516]. If the request is still waiting, default failure ends the attempt. With recompute enabled it can return to local execution [L507] [L509]. This changes the work competing with decode. A normal queue with a progressing forward loop can remain healthy indefinitely.

## What prior work already answers

* Renewal, timeout policy, explicit error counters and peer cancellation exist [L1] [L50] [L66]. The deployment guide recommends failing explicitly [L505]. A report links video processing to initial expiry [L519]. It does not demonstrate induced failures.
* Demand estimation can prevent eviction-driven collapse [L34]. Checkpoint routing can limit recovery cost [L32]. Local borrowing already rechecks resource reservations [L112]. A contribution must distinguish the renewal effect from each.
* Retry budgets and queue credits are established alternatives [L41] [L56]. Misses must be charged to original client deadlines. AIPerf includes errors in its attainment denominator [L502].

## Remaining gap and hypothesis

The unknown is the number of otherwise healthy calls whose leases become unusable **because of earlier fallback work**. The proposed causal chain requires a gap in actual renewal progress. It should vanish under timely chunking, spare capacity, early admission or failure without fallback. For a controlling 20 s extension with a 5 s safety margin, about 15 s must elapse from renewal to the guard boundary [L508] [L511]. The first delay alone proves little. Neither a long aggregate queue nor a spike in expired blocks identifies this mechanism.

## Validation plan

The [full protocol](proposals.md) separates evidence of occurrence, causal intervention and policy value. Start with a log-based upper bound, then reproduce a delayed subset alongside timely admitted controls with external retries disabled. Add bounded retries to the decisive comparison. The following thresholds are heuristics.

* **KILL** if renewals continue, if only artificially short leases induce the effect, or if the upper bound on recovery-window improvement is below 2 percentage points. Stop controller work if simple policy is within 1 point at comparable cost and tail.
* **PIVOT** to sizing guidance if all delay precedes admission, or characterization if episodes are too rare.
* **GO** only after two representative windows show causal excess failures and at least a 2-point improvement at the lower 95% bound over the best simple policy, no more than 5% healthy p99 gap regression, unchanged cost and correct output. Uncertain evidence remains open.

## Compute requirements

The source audit is complete. Paired incident logs are the first blocker. The Mac can analyze them. For physical validation seek two RDMA hosts each with one H100 80 GB [L530] and 128 GiB host memory. One node can isolate scheduling but cannot validate remote failure. Ideal pooled comparison uses four hosts with four such GPUs each, 512 GiB RAM per host, NVLink and controllable 200/400 Gb/s paths on two leaves. A small condition is estimated at 10 GPU-hours, a pruned pooled campaign at 960 before setup. See [assumptions and access path](proposals.md). No resources booked.

## Learning before implementation

Read [the two timelines](frontier/operations.md) for admission and completion, then compare [L508] with [L519]. Verify the team can identify original calls, remote requests, executed fallback tokens and renewal events separately. [Reading notes](reading.md) list unresolved doubts. No public trace in the audited set establishes all four together.

## Evaluation plan

Use Qwen3-8B then 32B, fixed precision, independent and shared prompts, 1k to 32k inputs, controlled bursts then timestamped and incident-derived workloads [L47]. Compare tuned colocation, fail-fast with retries, immediate and capped fallback, longer leases, repaired upstream routing, admission credits and spill. Report paired client attainment, p99 gaps, wrong output, fallback work, transfer and occupancy, energy and recovery time. Vary one bottleneck at a time before combining them. A publishable result should predict on unseen workloads when recovery becomes harmful and when the simple baseline suffices.

## Plan

Month one checks log availability, policy incidence and upper bounds. Stop if representative evidence cannot be secured for a thesis. Months two and three isolate causes. Months four through six test simple controls and the oracle before designing a controller. Months seven through nine test pooling and transfer to a different topology. Reserve the remainder for independent reproduction, a public event schema, sanitized replay inputs and write-up. No E record exists.

## Risks and threats

A correctly configured service may avoid local recovery entirely. Pooling can absorb short disruptions. Lease logic is actively changing [L516]. Freeze the revision, retest the current release before publication and treat an upstream fix as a stopping condition. Missing compute delays evaluation without improving the idea's merit.

## Candidates considered and recommendations

|Rank or disposition|Question and strongest threat|Missing evidence and next action|
|---|---|---|
|1 · C6 MEASURE-FIRST · low|Can local recovery induce more declines? Default fail plus budgeted retry [L509] [L56].|Blocked on paired logs, then two hosts. Check event order and the rescue ceiling.|
|C7 KILL|Can joined telemetry improve a directly observed ranking? Error-aware client receipts [L502].|Keep the join for diagnosis only.|
|C8 KILL|Can pacing protect experts? MoRI small batches and traffic classes [L513], closed pacing PR [L514], consumer-aware control [L542].|Reopen only with material residual deadline loss under verified isolation.|

The [inventory](candidates.md) records all 14 cards. C1 renewable leases, C2 selective routing, C3 topology scoring, C4 partial loading, C5 checkpoints, C9 draft pooling, C10 media placement, C11 live switching, C12 admission, C13 power and C14 benchmark primitives each lost to existing work.

|C6 rating|Reason|
|---|---|
|Novelty confidence low, evidence low for the loop|Strong evidence for each code path, no paired causal observation [L507] [L508].|
|Impact potentially medium, demonstrated upside low|Only opt-in recovery is eligible. The incident-weighted ceiling is unknown.|
|Technical depth medium to high|Separating delayed admission from missed renewal requires interleaved state and timing evidence.|
|Feasibility low today, screening cost low once logs exist|No confirmed data or cluster. A timestamp audit can stop the study early.|
|Reproducibility medium|Pinned open implementation. Production timing and topology may be private.|
|Thesis fit low until the first gate, scoop risk high|The current lease guard is recent [L516]. The effect may disappear with routine configuration.|

**Best overall:** no defensible winner. **Available hardware:** source and log audit only, with no stand-alone local thesis claim. **Measurement:** C6 has the clearest falsifier if paired data becomes available. **Ambitious:** pooled C6 is warranted only after a positive two-host result. **High-risk, high-reward:** no independent recommendation. Additional hardware would not rescue C8 without evidence against the simple controls.

## References

[Complete primary links, authors where recorded, venue and year](references.md). [Ledger](ledger.tsv) includes literal excerpts, boundaries and the secondary discovery source. [Coverage](coverage.md) explains versions and remaining uncertainty.
