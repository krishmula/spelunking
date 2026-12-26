# From requests to applications

32 unique arXiv identifiers, 7 targeted full-text reviews and 25 abstract screens, plus 4 dataset documents. See [evidence](apps-matrix.tsv) and [sources](apps.tsv). Dates in the matrix are arXiv citation dates, not release dates of the latest revision. Authors use arXiv metadata order, surname first. Ledger excerpts are abstract text or repository text. Results are author reports. No artifacts executed. Empty screen fields mean unassessed. Artifact availability describes linked resources, not a successful reproduction.

## How the decision changes

A call occupies compute and memory. A program can retain memory while yielding compute, generate new arrivals in response to service, wait on an external process, fork work, or abandon it. A deadline can cover an entire chain. The time saved by accelerating one call is at most the exposed part of that call on a fixed critical path, and the path may change. Releasing every ready call can remove the ability to reorder it downstream.

|Decision and representative sources|Why it helps|Where to look for reversals|
|---|---|---|
|Expose graph via semantic variables [L208], query plans [L210], or infer attained service [L209]|Plan sharing and short program priority use information missing from call timestamps|Unpredictable loops, unrelated tenants sharing a prefix, external waits counted as work|
|Choose variants [L217], predict remaining workflow length and quality [L212], place aggregate pipelines [L213]|A smaller model can relieve a congested stage|Changing models may alter quality, output length and downstream calls. Compare correct workflows by deadline|
|Hold ready calls [L232], protect workflow locality [L214], split stages and prioritize by deadline [L215]|Reduce irrevocable work in queues, preserve state, protect jobs near deadlines|Little queueing under light load, throughput loss for atomicity, GPU starvation if too few ready calls|
|Pin after first prefill [L216], pack replicas [L202], price return readiness [L204], prefetch [L218], change tiers [L221,L223]|Repeated short appends can reuse large histories|Concurrent tool returns, compaction, unexpected large appends, slow network, high eviction probability|
|Overlap tool use with generation [L211], pool GPUs and environments [L224], cache recurring searches [L220]|Attack time outside model calls|Mutable workspaces require validation. Faster tools can move delay to GPU queues. Offline makespan weights the last finisher|
|Prioritize network transfers [L225]|Communication can block workflow joins|Weak ceiling when network delay is hidden or replicas are colocated|
|Choose modality queues [L206] or separately size encoder and offload [L222]|Avoid letting expensive video occupy capacity needed for text|A fixed stage split can go idle. A single shared queue can cause interference. Compare both under correlated bursts|
|Prune reasoning branches [L226], defer reward evaluation [L207], adapt draft and verification budgets [L227,L230], borrow draft service [L228,L229]|Verification can amortize across branches and calls, while token drafting exploits spare capacity|Sparse arrivals expose flush waits. Saturated batches pay for discarded work. Branch pruning can change quality. Protect other models and count accepted tokens|

## Apparent contradictions and useful tests

* Logical branches do not establish simultaneous ready work. [L203] Table 3 reports 0.225% of sibling pairs overlap in service. Even among launches within two seconds the fraction is 1.351%. Service overlap reflects earlier scheduling. Obtain dependency-ready timestamps before inferring either parallel slack or unavoidable serialization. Compare pair-weighted overlap with time-weighted critical-path exposure.
* [L201] finds a large aggregate tool share. [L203] reports a median execution share over half across serial length groups. One measures aggregate time in coding logs, the other typical proportions in different task groups. Both can hold if a long tail dominates total time. Separate human pauses, tool waits, GPU queues and generation. Compare total blocked seconds, medians and p99 by task.
* [L204] Appendix Table 8 makes accurate timing a weak unconditional thesis. Even when readiness changed more placement decisions with longer delays, a timing oracle barely improved runtime over history. This is a restricted oracle holding the policy fixed. [L230] beats a static oracle by changing the action over time. Neither result measures distance to an optimal online scheduler. Hold feasible actions, information timing, quality and cost constant when defining bounds.
* [L202] Fig 9 shows adding fallback to cache and TPOT admission cut p99 TPOT 11.6% while reducing request SLO attainment 1.7 percentage points. Percentile, windowed mean and threshold-crossing objectives can select different actions. Report failures and dropped work as well as completed calls. Compare [L231] load packing across SLO classes.
* [L206] reports unavailability of ModServe traces in its evaluation context. [L234] now exposes a sample with image counts, context, generation and time. This enables an arrival check, with neither original prompts nor a full video stream. Avoid treating the availability change as a failed reproduction.

## What can be replayed

|Input|Preserve|Missing or conditional|
|---|---|---|
|Azure [L233,L234]|Organic time and lengths, plus image counts for multimodal|No workflow dependency graph or token identity in listed schema|
|TraceLab [L201], GHCP [L235]|Coding steps, tool activity, cache accounting and nested call structure where present|External metadata cannot reveal GPU queue state. GHCP is non-enterprise|
|FreeInference [L236]|Gateway times, nested subagents, block hashes, model and tool metadata|No original message or tool-result text. Parentage alone does not give all joins|
|Inference Perf [L205] §4, App B,D,E|Full-content replay, inferred dependency edges, post-parent delays, live output substitution|Fallback temporal edges can serialize unrelated calls. Reused tool results cannot reproduce all feedback. Appendix E compares aggregate lengths only|
|Controlled environment replay [L224]|Actual inference and recorded environmental delays alongside live tests|Changing execution order can change contention for the environment itself|

A useful falsification exercise is to ask whether policy order changes after moving from fixed timestamps to dependency-preserving replay to live runs. Generic graph replay is already addressed by [L205]. Keep external starts fixed, release successors after actual parents plus exogenous wait, and vary inferred edges separately from output lengths. Never replay a gateway delay containing prior GPU queue time as an independent tool delay. Report rank reversals beyond uncertainty, per-task feasibility violations, cost, cache churn and timeouts. Stop if the strongest practical replay and live tests agree across pressure changes. Without live data this is sensitivity analysis only. This is a synthesis question, not a novelty finding.

## Discovery trail and boundaries

Initial searches included “agentic inference serving scheduling workflow LLM jobs critical path ATLAS”, “scheduling reasoning test time search inference serving branches”, “serving multimodal scheduling LLM GPU prefill”, “agentic serving workload traces public Azure” and “speculative scheduling batching throughput”. Follow-ups used “agentic trace production workloads tool calls AgentSched Autellix”, “speculative decoding batch scheduling goodput”, “SLO scheduling reasoning thinking serving cancellation” and “benchmarks workload inference scheduling real production traces human closed-loop replay limitations”. The latter added validation and KV residency studies. Traced TAO references to Feng et al. [L232] and checked the reverse overlap against TAO's appendix. Compared later replay analysis [L205] Appendix B with [L201], and checked dataset documentation against evaluation assumptions. Search results and citation mentions alone were excluded.

Strongest coverage is per-call versus application objectives, tool timing and replay assumptions. Architecture, networking, flash, multi-model routing and token speculation mostly received abstract screens. Full-text checks targeted methods, evaluation, limitations and relevant appendices, without a line-by-line audit of proofs or artifacts. Further discovery still produced distinct mechanisms. No saturation claim for audio, cancellation, human abandonment, non-coding agents, private deployments or negative reproductions. Read [L208,L209] for the abstraction, [L201,L203] for its empirical limits, [L232,L204,L202] for decisions, and [L205] for validation.
