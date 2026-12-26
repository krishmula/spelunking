# From a prompt to a completed task

A request ends when the engine returns tokens. A task ends when the application commits an answer or effect, gives up, or expires. A tool might still be running. A human may return hours later. Measure both the user-visible finish and the time the system stops paying for it.

## How the design space changed

Early scheduling work gave us accounting across threads, work stealing, staged admission and groups of flows [L5002–L5004] [L5007]. Those problems usually specify a set of required outputs. Chain-of-thought and self-consistency [L1002] [L1003] made generating extra work an explicit algorithm choice. Reflection, tree expansion and graph joins [L1004–L1006] [L1009] made the next work depend on evidence gathered so far. Program serving [L3038] [L3001] recovered dependencies hidden by individual API calls. Recent work exposes intermediate uncertainty, tool progress, host contention and failure effects [L1015] [L2023] [L3006] [L7011]. This expands what a scheduler can decide and what it can inadvertently change.

The initial survey axes were search strategy [L1023–L1025], memory layout and lifetime [L2018], and queue scheduling [L1022]. Production evidence required three additions. Separate a logical dependency from a runnable operation [L4], a retained prefix from a valid continuation [L3], and a logical cancellation from physical release [L4016] [L4026].

## Map of decisions

Maturity below describes the evidence in this sample. Established means there is a concrete baseline. It says little about portability.

|Problem and cause|Choices and mechanism|Assumption, failure regime and maturity|
|---|---|---|
|Serial reasoning and reflection grow history at each decode step|Budget forcing, confidence exits, iterative feedback or re-solving [L1019] [L1005] [L1013] [L6006]|Stopping early helps when the current answer is stable and correct. A hard proof may still need revision. Established methods, fragile transfer.|
|Parallel sampling consumes memory before winners emerge|Best-of-N with a verifier, self-consistency, first finish, first repeated answer, paced launch [L1008] [L1027] [L1028] [L1051] [L1043]|Independent errors and a reliable reducer matter. More samples can amplify systematic mistakes. Many competitors.|
|A verifier costs compute and can reward the wrong feature|Outcome vs step labels, reward-guided search, joint verification, cheap probes [L1001] [L1008] [L1014] [L1039] [L7006]|Verifier throughput, access to hidden states and calibration bound value. Include rejected candidates and scoring in the budget.|
|Branching, graph merge and backtracking create partially shared histories|Tree pruning, beam speculation, prefix sharing, repair of compressed branches, versioned recurrent state [L1006] [L1009] [L1049] [L2012] [L2038]|A shared textual stem can share computation. Reconverging answers need not share hidden state. Recurrent updates require versions. Emerging across architectures.|
|Agent plans change after retrieval, execution or feedback|Separate planning from execution, track dependencies, replan after failures [L3039] [L7025] [L3004]|Known dependencies give earliest release and slack. Retrieval order changes prefix identity [L2009]. Predict only on information visible at dispatch.|
|A tool call suspends GPU work, leaving valuable state|Hold, lease, offload, prefetch, evict or recompute [L3017] [L2008] [L2023] [L2036] [L4002]|Fast return favors retention. Long human pauses, mutation and pressure favor release. Transfers compete for bandwidth. Established APIs, evolving policy.|
|Long histories exceed capacity|Compact, summarize, selectively retain or retrieve [L2022] [L2025] [L2037]|Validate future tool arguments and final success. Token similarity cannot establish semantic equivalence.|
|Session migration and failure split state across owners|Pin placement, restore a durable program checkpoint, rebuild model state, deduplicate external operations [L2011] [L2031] [L4021–L4024] [L5009]|Tool effects can survive a lost acknowledgment. Resuming from a saved prompt can repeat an action. Cross-provider recovery less well covered.|
|Long programs repeatedly compete with short ones|Carry attained service, steal ready work, cap active roots, protect return capacity, schedule by slack [L3001–L3003] [L3007] [L3009]|Fan-out can multiply a tenant's apparent share. Count queued and rejected roots. Per-task fairness competes with throughput.|
|Model and tool services bottleneck at different times|Joint routing, tool demand hints, staggered launch, sandbox reservation or rollback [L3004–L3006] [L7011]|CPU, RAM, disk and API limits can dominate even with idle GPUs. Capacity varies with the tool mix.|
|A slow dependency holds an entire multi-agent join|Schedule critical predecessors, speculate, overlap independent reads, isolate writes [L10] [L3011] [L3012] [L3015]|Only accelerate work that can move the join. A wrong prediction can delay the actual winner or leak an effect.|
|Cost and energy rise after the first attempt|Stop, retry, repair, switch models, or defer [L6001–L6003] [L6008] [L3009]|Use incremental successes, include duplicate rescue calls, and report quality floors by task difficulty. Emerging production evidence.|

## Workload observations to preserve

- **Population.** In [L4] the busiest 5% of sessions account for 56.1% of calls. Report both request-weighted and task-weighted statistics. Replaying each call independently overrepresents prolific roots and loses pauses.
- **Gaps.** In [L1] calls over a minute represent 4% of tool calls and 85% of aggregate tool duration. That duration includes parallel work. Separate user think time, tool queue, tool service and delay before the next model invocation. Look for interval censoring at the ends of a trace.
- **Growth.** In [L3003] mean final contexts span 20.9–42.1k in the reported mixes. In [L3] 4% of requests mutate previous context, touching 56% of sessions. A session ID is a poor substitute for a prefix hash.
- **Width.** Record ready, submitted, admitted and running siblings separately. Preserve branch count, join type, chosen winner, model identity and discarded descendants. Report distributions conditional on task type, turn, success and timeout. [L13] has partial archives. [L18] is metadata only. Do not manufacture these joint distributions from marginals.
- **Outcome.** [L14] attributes 85.2% of HCL cloud API spend to failures in one setting. It does not show which calls could safely have been skipped. Separate failed trajectories, redundant paths in successful ones and required checks that return negative evidence.

## Practical bounds

For a fixed graph with node service demands, elapsed time is at least the longest required dependency path and at least total work on each resource divided by its usable capacity. Take the maximum, account for actual overlap and use resource-specific units. [L7003] gives a token-based span. It cannot price a slow tool. For a first-success race use the winning path plus prerequisites, not the longest abandoned path. A change of winner invalidates the fixed-graph comparison.

If a fraction f of elapsed time is exclusively exposed model work, eliminating it can speed a fixed task by at most 1/(1−f). Releasing memory may also advance another task. Compare expected exposed rebuild time saved on a valid return against transfer cost and delay imposed on competing roots. Retain a shared block only once in that accounting. The choice changes at a deadline, where saving a millisecond can turn a failure into success.

## Retirement and transfer

Evidence supports conditional retreat from eager fan-out under pressure [L1043], length-only stopping on difficult tasks [L6006], and fixed cache lifetimes across workloads [L2034]. No verified history here establishes field-wide abandonment. Faster storage can make prefetch worth retesting if useful lead time exceeds transfer and queue delay. It cannot make an invalid prefix reusable. See [state](frontier/state.md), [runtime contracts](frontier/production.md), [adjacent systems](frontier/adjacent.md) and [economics](frontier/economics.md).
