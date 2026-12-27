# R15 candidate inventory

The original screen evaluates each claim as written. A kill concerns a proposed contribution, not the field. Questions below use the independent frontier and [prior history](prior.md). See [proposals](proposals.md) for tests. All thresholds are proposed decision rules. Nothing ran.

## Pass 1 | claims already answered

The left side states the problem, proposed advantage and minimum test. The right side names answering work. For these claims the novelty test fails even if a reproduction succeeds.

|ID and lenses|Hypothesis and first falsifier|KILL evidence|
|---|---|---|
|C1 07/12/14|Can renewable per-request leases free stranded prefill blocks earlier than a long fixed timer without cutting off live readers? Compare slow and dead readers.|[L1] [L22] already implement it. Remote permissions also have leases [L45].|
|C2 04/06/10/16/20|Can queue-aware local prefill beat a fixed split during bursts at the same GPU count? Compare a chunk sweep against hybrid routing.|[L105] [L107] [L108] [L112] [L59] [L60]. Even a planner comparing both modes exists [L72]. R08 already covers the tunable baseline.|
|C3 11/13/15/19|Can dynamic congestion signals improve cache-aware placement over load alone? Test the advantage left after static topology.|[L30] already tests the signals, R08-C3′ records the small residual. [L31] [L38] add path resilience and joint prediction.|
|C4 05/06/08|Can partial remote KV loading plus recomputation beat all-load or all-compute on long prefixes? Vary residual bandwidth.|[L305] [L306] [L314] and R10-C16. [L35] also front-loads selected state.|
|C5 01/02/03/14|Can checkpoint placement and routing reduce recovery time vs restart without redoing every prefix? Compare equal spare capacity.|[L32] [L33]. Expert membership repair is already a separate line [L39] [L78].|
|C9 08/09/10|Can pooled drafting absorb demand variation better than fixed pairs? Count served requests at matched verification capacity.|[L205] and R11-C7. State readiness is R12-C3.|
|C10 06/16/17|Can an independently sized encoder help image-heavy traffic vs a fixed colocated plan? Vary media and arrival mix.|[L207] [L208] [L212] [L214] include crossover or partial separation.|
|C11 02/09/10/15|Can shifting the pipeline boundary or stealing prefill suffixes reduce bubbles under drift? Charge the drain and compare best static.|[L206] [L216] [L108]. Trigger selection alone lacks a demonstrated gain.|
|C12 05/13/17|Can session-aware KV admission avert post-burst prefix collapse? Compare same burst with no reuse.|[L34] directly attacks R01's theme. No claim about all workloads.|
|C13 16/17/20|Can provisioning across independent phase power settings reduce cost at equal SLO? Compare idle-inclusive plans.|[L101] [L106] [L116]. Different accounting is a necessary control.|
|C14 06/18/19|Can a benchmark expose stalls by timing the second token or mixing KV and expert traffic? Check existing definitions.|[L35] [L58] [L67] already supply the primitives. Transport chunks and tokens can differ.|

For C1–5 and C9–14, compute is not a blocker to these decisions. Local test is a source comparison, GPU estimates and allocation paths are inapplicable. No reproduction would restore novelty. The smaller questions below have different outcomes and controls.

## C6 | Can recovery overload a healthy decoder?

L-01/03/04/07/12/13/14. A prefiller holds KV until read, release or expiry. Decoder load failures can cause local prefill [L1] [L7] [L66]. A slower decode loop might delay more handoffs, creating extra work even after connectivity returns. That causal chain is a hypothesis. A live lease may prevent it entirely. Can reserving capacity for *eligible failed-load tokens* improve unique on-time completions over retry limits, static headroom and immediate local recompute after transient degradation, with identical delivery and safe release? Isolate internal fallback with external retries, reuse and scale changes initially off. Falsifier is zero excess post-repair work or full recovery under a simple cap. Smallest test uses two GPU hosts and a pinned pull connector. No permission to reuse a buffer follows from a timeout. Large pools may absorb local spikes.

## C7 | When does the reporting boundary reverse a deployment choice?

L-06/11/18/20. Successful-only transfer timings and separate error counts [L66], chunk timing [L58], and gate-induced changes in gap frequency [L37] motivate a measurement question. Can a bounded sample linking client deadlines to failed and recovered transfers select the same tuned split or colocated plan as a complete logical-request log more often than standard dashboards plus counters, at equal cost and fixed service objectives? Hypothesis is systematic ranking error near the crossover when fallback is correlated with prompt size. First test whether cheap client-only goodput already settles the decision. Direct observation of both plans is a strong baseline. If it suffices at the same sample cost, kill the extra join. Local schema and bound audit only. Two real serving hosts needed. Pooling and rare failures can erase the effect.

## C8 | Does timing KV traffic around expert barriers buy useful capacity?

L-06/13/15/16/19. A shared link carries movable KV bytes and repeated layer dispatches. The last rank can stall everyone. [L67] already mixes both, [L31] prioritizes traffic and [L318] schedules KV slack. Can predicting the next collective's critical interval improve joint request goodput over work-conserving strict expert priority, weighted queues and slack-only KV pacing under equal link and GPU budgets, without missing KV deadlines or changing expert selection? Hypothesis is that queues already inside the NIC make reactive priority too late, yet constant reservation wastes quiet intervals. If hardware priority eliminates the exposed wait or independent replicas smear out the phases, stop. Smallest faithful setup needs a shared physical egress and a real expert group. Single-host timing alone cannot validate it.

## Pass 1 | adversarial checks

|Attack|C6|C7|C8|
|---|---|---|---|
|Novelty|Survives narrowly. [L112] retries through prefill, [L34] targets evictions. Test the decode-side loop.|Open. [L58] [L66] expose most inputs. Search for joined ranking studies.|Open. [L67] mixed tests and [L318] pacing require checking EP-specific scope.|
|Adjacent|Survives. Queue credits and retry limits [L41] [L56] are mandatory controls.|Open. Compare missing-data bounds plus end-to-end receipts [L58].|Open. Compare NIC priority and direct placement [L31].|
|Combination|Survives if recomputation delays renewal of unrelated requests [L1].|Survives only for a fixed observation cost [L66].|Survives if injection precedes the collective and backlog persists [L67].|
|Simplicity|Open. Cap tokens or shed immediately [L56].|Open. Just log receipts [L58].|Open. Strict priority or isolate links [L31].|
|Scale|Open. Vary fanout and spare replicas [L32].|Open. Stratify failures by prompt and load [L47].|Open. Desynchronize groups [L201].|
|Oracle|Open. Remove only induced failures [L66].|Open. Price maximum selection regret [L72].|Open. Bound by exposed barrier wait [L202].|
|Correctness|Survives. Completion and ownership differ [L49] [L80].|Survives as a measurement issue. Audit 200 and missing completions [L17].|Survives only with exact dispatch, no changed routing [L77].|
|Feasibility|Open. Secure two RDMA hosts and reason codes [L66].|Open. Obtain linked events. Public lengths alone fail [L46] [L47].|Open. Need shared NIC and multi-rank timing [L67].|
|Relevance|Open. Real paths [L7] [L14], correlated incidence unknown.|Open. Failure-conditioned metrics exist [L66], ranking loss unknown.|Open. Traffic mix plausible [L67], phase slack unknown.|
|Scoop|Survives with high risk from [L50] [L112].|Survives with high risk from [L58] [L66].|Survives with high risk from [L318] [L213].|

Search terms included “disaggregated inference cancellation abandoned requests retry SLO fallback prefill overload cascading failures”, “RDMA lease remote memory failure reclamation”, “disaggregated prefill decode handoff gap stall SLO second token metric TPOT bypass TTFT”, “joint AFD PD KV transfer contention traffic isolation MoE inference scheduling shared NIC expert parallelism decode network preemption”, “MoE inference slow rank stragglers fail slow”, plus searches in [operations](frontier/operations.md) and the specialist records. Pass 2 must challenge all three. Resource gates are open, no GO.

## Pass 2 | final decisions

[Review and new evidence](pass2/review.md) records the ten attacks, independent objections, conflicts and source checks. [Proposals](proposals.md) gives the resource gates, baselines and stopping rules.

* **C6 MEASURE-FIRST, low confidence.** Retain only the causal test already in the card. Both reviewers require fail plus bounded retries. Queue length alone is insufficient. A read declined because a router held it outside the scheduler is a trigger, not evidence of further declines caused by local recovery [L508] [L510] [L512]. No scheduler proposal clears the upside gate.
* **C7 KILL.** Both challenge the extra join. Error-inclusive attainment is implemented [L502] and used in measurement [L540]. With complete logical receipts the ranking is observed directly. No cheaper data path for the join was established. Keep joined events for diagnosis in C6.
* **C8 KILL.** Both require hardware isolation. The working controls in [L513] [L514] leave insufficient evidence of material residual harm. [L542] already schedules by consumer progress in simulation. Tail behavior on other fabrics remains a measurement note. R17-C09′ independently reached a similar decision.

## Pass 1 | remaining checks on early exits

These checks record why testing a variant would require new evidence. The original novelty kills stand independently. For all eleven, feasibility of a reproduction and the numeric oracle remain open. Neither can undo an answered contribution. Columns cover the other attacks beyond novelty. Follow the sources in the matching card above.

|ID|Adjacent and combination|Simpler baseline|Scale and relevance|Correctness and scoop risk|
|---|---|---|---|---|
|C1|Remote permission leases already transfer [L45]|Long timer|More readers amplify retention|Expiry cannot fence writers. Already merged|
|C2|Multi-round routing already uses locality [L60]|Chunk tuning|Spare capacity disappears near saturation|Avoid two outputs. Active hybrid systems|
|C3|Fabric adaptation can hide routes [L31]|Static tiers|Path diversity may dilute hotspots|Preserve affinity. Dynamic scoring published|
|C4|Partial loading already overlaps work|Local append|Faster prefill weakens loading|Compare exact state. Mixed load published|
|C5|Pipeline and expert recovery exist|Restart plus spare|Correlated losses break single copies|Replay must preserve output. Active work|
|C9|Many-to-many scheduling already couples stages|Fixed pairs|Verification can dominate|Acceptance law fixed. Published pooling|
|C10|Partial placement already studied|Batch images|Output mix flips bottleneck|Keep resolution. Active encoder work|
|C11|Role switching and migration overlap|Tuned static|Drain can exceed burst|Single ownership. Published switch paths|
|C12|Feedback control already uses session demand|Session cap|Independent requests weaken coupling|Count deferral. Recent RampMeter|
|C13|Phase placement and clocks already coupled|Static power cap|Idle replicas alter ranking|Meet same targets. [L408] ongoing research|
|C14|Existing benchmark definitions|Client timestamps|Rare stalls need large samples|Chunk boundaries matter. Active draft|
