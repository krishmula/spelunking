# R16 candidate inventory

Two questions entered independent review. The associated experiments have not run. Each threshold is a research decision heuristic. Numbers in hypotheses are proposed margins, not findings.

## C1 · Does the scheduler select the answer?

**Lenses** L-03, L-04, L-08, L-10, L-11, L-13, L-16, marginal answer value. Async-FFS takes the first completed sample [L1028] and short-m takes the first m [L1027]. These already define speed-sensitive selection. Pacing [L1043] and speculative search [L1049] change when branches advance. If two identical engines queue branches differently, or a draft accepts more tokens on one path, elapsed order can differ from length order even when every generated sample is fixed. Does this change aggregate correctness enough to alter which serving configuration to choose? An order swap alone has little value.

**Question.** Can the gap between the mth and next finish in token counts, combined with measured variation in per-branch progress, flag operating points where wall-clock first-m loses at least two accuracy points against token-order first-m on the same bank, more reliably than a single load cutoff at matched warning rate? Preserve the reducer, generation law and prompt set. Compare with synchronized starts, progress barriers, random m, full vote and exact vote lock [L1099]. Hypothesis: correlated progress under shared load can change which answers win, especially at narrow margins. Exchangeable speed noise can also matter if correctness depends on length. Per-prompt churn may cancel in aggregate.

**First test.** On labelled banks [L1047], compare simultaneous equal-rate and perturbed release with identical seeds and a fixed tie rule. Bound possible signed loss by prompts whose selected correctness can change within an empirically supported delay envelope. Stop if even the bound is <2 points, or gang admission removes loss with negligible service cost. No claims about deployed speeds from fabricated jitter. Blocked on timing data for calibrated screen. M5 can inspect banks and derive break-even skew locally. Lower setup one H100 80 GB with 1.5B model, two queues and background requests. Ideal two nodes with two H100 80 GB each, 256 GiB host each, NVLink within and 200 Gb/s network across, vLLM and SGLang, dense and MoE. Hours unknown until paired trial. Seek shared lab time, no allocation assumed. Scale may synchronize co-batched branches or decorrelate noise.

**Pass 1**. Queries included “first finish asynchronous selection speed bias FFS shortest trace heterogeneous scheduling”, “short-m wall clock parallel reasoning scheduling serving heterogeneous decode speeds selection bias fastest samples” and “completion order self-consistency LLM reasoning early termination shortest majority latency bias”.
- Novelty · Survives provisionally. First finisher and short vote are established [L1027] [L1028]. The held-out risk comparison is narrower.
- Adjacent · Survives provisionally. Hedging assumes substitutable replicas [L5006]. Here outputs differ.
- Combination · Survives. PACE's compulsory branches [L1043] and a first-m vote interact through which ballots enter.
- Simplicity · Open. Match timed gang launches, fixed delay rule and vote lock [L1099].
- Scale · Open. Compare co-batched and split replicas, including no contention [L1043].
- Oracle · Open. Bound recoverable signed loss before learning any predictor [L1047].
- Correctness · Open. Pin actual EOS vs reasoning end and test live sample drift [L6].
- Feasibility · Open. Check attempt-bank fields, then secure GPU access [L1047].
- Relevance · Open. Show observed cross-replica placement frequency or scope to a reproducible deployment [L1028].
- Scoop · Open. Recheck adaptive votes and pruning before implementation [L1035] [L1050].

## C2 · When does replay choose the wrong serving configuration?

**Lenses** L-03, L-04, L-06, L-07, L-11, L-13, L-14, causal replay and outcome accounting. Fixed-work replay gives excellent controls [L6] [L7] [L10]. Live traffic can lose tasks to timeouts [L9] [L2008]. A faster GPU can release a burst into a finite pool of tool slots. A timeout can issue a retry that consumes capacity even after the parent has given up [L4031]. This breaks the assumption that each tool delay can simply be played back. The task and every dependency can be known, unlike R14.

**Question.** Can adding only a finite tool queue and measured timeout/retry rules to token replay reduce held-out regret in choosing an admission cap for correct on-time tasks/hour by ≥5% of oracle goodput over conditional delay replay at equal resources and error limits? Hypothesis: a change in dispatch clustering crosses timeout thresholds, amplifying delay. Compare measured per-tool delay by load and class, simple queue with no retry, fixed replay, native sweep and small live canary. Limit to read-only tools and machine-checkable outcomes. A simple queue may suffice.

**First test.** Paired native and replay runs at low and near-saturation load with a bounded code-test pool, observed timeouts and one retry, logging late work. Stop when ranking is robust or a short live sweep dominates. M5 can check timing feasibility with local tools, public metadata [L17] alone lacks outcomes. Lower setup one H100 80 GB plus two CPU slots. Ideal two nodes each four H100 80 GB, 512 GiB host, NVLink within, 200 Gb/s network, separate 32-core tool host, both coding and retrieval. Hours unknown pending pilot. Seek university cluster and licensed executable benchmark fixtures. Scale can erase queues through independent autoscaling or amplify them via shared hosts.

**Pass 1**. Queries included “agentic serving replay counterfactual benchmarking timeouts tool latency closed loop failures”, “agentic serving LLM simulator trace-driven counterfactual timeouts SLA endogenous tool contention” and “benchmark agentic replay delay timeouts retries tools sandbox execution scheduling AIPerf TensorRT inference”.
- Novelty · Survives provisionally. The comparison is held-out cap selection against conditional replay, beyond already measured live ranking changes [L9] and fixed-work interventions [L10].
- Adjacent · Open. Compare SEDA stage queues [L5004] and dependency-changing replay [L5013].
- Combination · Survives. Deadline-dependent re-entry changes offered load, whereas fixed input matching alone controls a realized workload [L6].
- Simplicity · Open. Test empirical delay tables by load and live canaries [L8].
- Scale · Open. Check if realistic tool capacity or staggering erases pressure [L3006].
- Oracle · Open. Compute maximum attainable reduction in decision regret across real cap choices [L9].
- Correctness · Open. Retry only isolated reads. Re-execute changed continuations and check late effects [L20] [L3014].
- Feasibility · Open. Need paired live outcomes, tool timestamps, reproducible cap controls [L11].
- Relevance · Survives for timeout pathway [L2008], prevalence of retry amplification still needs measurement.
- Scoop · Open. Recheck host replay extensions [L7], MAServeBench and MAS-Sys [L10] [L9].

## Earlier hypotheses eliminated during screening

These are contribution claims, not declarations that the areas are solved. Each fails on prior art before experimental design. Compute and access are inapplicable to those rejections. Search terms below name the mechanism families examined in the frontier.

|ID and lenses|Proposed advantage and simplest test|Decisive objection|
|---|---|---|
|C3 L-05/07/13|Use tool progress to improve resume TTFT over recency when tool durations vary. Replay equal-capacity callbacks.|KILL. Progress reporting, even misleading reporters, already evaluated [L2023]. Arguments, live output and program information are also in play [L2036] [L2040].|
|C4 L-04/09/10|Carry attained work across model invocations to reduce repeated queuing vs independent calls. Compare mixed serial and parallel jobs.|KILL. Autellix already does this [L3001]. Workflow placement and stealing also exist [L3002].|
|C5 L-05/08/16|Use a branch tree to reduce memory by sharing and repairing compressed state. Compare peak bytes and restored accuracy against full copies.|KILL. Direct branch and recurrent-state precedents [L2012] [L2038]. Device count alone adds no new question.|
|C6 L-08/11/12|Overlap tools with generation by isolating writes and rolling back wrong branches. Compare committed files with serial execution.|KILL for private workspaces [L3012] [L3015]. Opaque remote effects require cooperation [L20] [L5009]. No credible general rollback contract.|
|C7 L-03/08/17|Stop a losing vote once no remaining answer can win. Compare all tie outcomes with full plurality.|KILL. Tie-aware locking is implemented [L1099]. Confidence-based pruning solves a different, approximate problem [L7005].|
|C8 L-13/17|Charge failed attempts to successful goals and compare model rankings with per-call energy. Recompute totals across retries.|KILL. Direct accounting and marginal retry precedents [L6001] [L6003].|
|C9 L-04/06/13|Schedule shared-host tools using predicted resource requirements. Compare admitted jobs and makespan with uncontrolled launch.|KILL. Direct mechanism [L3006], plus fidelity-aware multiplexing [L7011].|
|C10 L-01/02/12/14|Checkpoint the agent and resume after a crash without repeating tool effects. Inject failure after remote commit before acknowledgment.|KILL as a general guarantee. A local snapshot cannot distinguish a lost acknowledgment from a failed action [L20]. Cooperating logs and duplicate detection already exist [L5012] [L5009].|
|C11 L-04/10/15|Bound sessions to avoid growing prefix pressure. Compare stable completed tasks under sustained arrivals with request caps.|KILL. Root working-set limits [L3003], proactive admission [L7019] and stability analysis [L7013] [L7018] answer the broad claim.|

## Pass 2 decisions

The [panel record](pass2/panel.md) gives the objections and source checks. For C1 and C2 the original comparative questions above remain the tests. The following claims are excluded from novelty. C1 cannot claim discovery of the order mismatch [L7001] [L7002]. C2 cannot claim the decision metric [L7008], causal release [L7009], or timeout amplification [L7010]. The gates below are proposed research heuristics. No measurements have been made.

### C1 · MEASURE-FIRST, low public gap confidence

**Comparison.** Use a bank of five completed attempts per prompt and m=3, then vary width and threshold. Freeze prompt formatting, answers, extractor, EOS, cap handling, fallback and tie ordering. Compare token-order plurality with elapsed-order plurality over the identical bank. Count wrong-to-right and right-to-wrong separately. Excluding invalid answers after seeing results changes the population. Keep invalids as failed attempts under a prespecified rule. Also compare first-one, random subset, all votes, calibrated length conditioning [L7002], exact lock and synchronized progress. A full-vote lock is a cost control, not equivalent to first-three.

**Smallest informative case.** Two replicas or independently scheduled queues, overlapping branches, one disputed ballot at the cutoff and an answer checker. On M5, inspect licensed Scorio files [L1047] for linkage, length units and truncation before assuming usability. For every prompt enumerate subsets reachable under bounded finish intervals. A necessary screen for a chosen subset is that its latest lower endpoint can precede every excluded upper endpoint. Ignoring correlations overestimates possible swaps. Sum only prompts with a correct token vote and a reachable wrong vote for an upper bound on loss. A synthetic envelope shows sensitivity only. If timing or complete alternatives are missing, obtain uncancelled shadow runs on a lab engine.

**Study.** Use MATH500 for development, held-out GPQA or independently checkable competition problems for transfer. Separate seen questions from novel prompts. Begin with a small reasoning distill, then R1-Distill-Qwen-14B. Cross simultaneous, staggered and paced release with low, knee and saturated load. Log admission, preemption, accepted tokens, delivery, cancellation and wasted service. Fit a warning rule from the distribution of the token cutoff gap and measured progress skew on calibration workloads. Predict risk for a new setting before observing its outcomes. Using its completed ballots to warn the same task is leakage. Compare against load, length-only and skew-only cutoffs with identical alert budgets. Verify the result on fresh live generations as well as fixed banks [L7004].

**Decision.** GO only if a held-out configuration loses ≥2 percentage points with positive paired lower 95% bound, the warning improves recall by ≥10 points at a fixed 20% warning budget across independent settings, and avoiding the loss by synchronization costs >5% goodput. KILL if the calibrated upper bound falls below two points throughout, or a simple barrier restores quality within 5% goodput. PIVOT to a deployment-specific characterization if loss is real but predictable from load alone. Otherwise remain inconclusive. Bootstrap prompts and independent load windows, not individual votes. A single AIME set cannot resolve small differences. Estimate required sample size from paired discordance before expanding.

**Contribution and risk.** A publishable result would identify a reproducible quality boundary across serving implementations at matched sampling cost. A null establishes when token-order studies transfer. Technical depth medium, evidence strong for the mechanism and weak for net harm, potential impact medium, feasibility medium, reproducibility high for static banks and medium live, thesis fit conditional, scoop risk high. Hardware as above, lower setup assumes one host with 128 GiB RAM. One host cannot validate placement across nodes. Hours unknown until a pilot measures uncancelled branch cost.

### C2 · MEASURE-FIRST, low public gap confidence

The [dossier](dossier.md) specifies the experiment, controls and uncertainty. A publishable result would tell a benchmark designer which observations and feedback are necessary to select a cap, including when fixed replay suffices. Technical depth high if feedback alters trajectories, low for a queue alone. Evidence strong for the separate pathways and weak for incremental regret. Potential impact high, feasibility medium to low, reproducibility medium with pinned containers, thesis fit conditional on early access, scoop risk high. The smaller setup assumes 128 GiB host RAM. No allocation or E record exists.
