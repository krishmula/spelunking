# R13 · Candidate inventory

Provisional questions, no run or GO. All comparisons use delivered, correct completions per second at fixed offered load and simultaneous service targets. A persistent growing queue fails. Preserve the same work and model. Numeric gates are screening heuristics. [Proposals](proposals.md) specify controls and resources. [Ledger](ledger.tsv) uses L numbers, [keys](frontier/keys.tsv) resolves specialist IDs.

## C1 · Do larger safe chunks exist beyond a slower one?

L-04,05,13,16. SLOWeave profiles a table, then enforces a cumulative maximum before searching for a chunk that fits the next deadline [L6] §6.4. Sarathi-Serve already profiles tile effects [L3] §4.3. A jump from 256 to 257 alone is consistent with monotonicity. A **decrease** in the tail time at a larger legal size is necessary. Reports on older MLX kernels describe one [L50], but the current code has another split path [L52]. A graph or quantization dispatch change can leave matrix units idle, yet a scheduler treating every larger chunk as unsafe may additionally leave ready work waiting. The latter is the question.

Can measured disconnected sets of safe chunk sizes recover at least 5% goodput versus a tuned aligned grid, padding, best direct dispatch and a monotone tail table with the same inputs and profiling budget, without harming decode gaps, fairness or correctness? Hypothesis only near persistent implementation transitions under mixed load. First exhaust legal sizes in a few recorded states, with simultaneous confidence bands and independent repeats. Compare against exact lookup and eliminate dominated choices. If tuning removes the reversal, stop. Enumeration itself is trivial. A publishable result requires transfer or an explanation of when the simplification is safe. Mac M5 can screen successive prompt and decode work [L54]. Fused execution needs CUDA. Batching may average away the effect.

## C2 · Can a healthy receiver hold back other receivers?

L-02,04,05,06,07,10,12,13,14,15. vLLM grants leases to keep source KV valid through a decode queue. Heartbeats distinguish a slow peer from a dead one [L37][L46]. Logical seats and bounded prefill permits already exist [L47]. A source with many blocks awaiting one slow but live receiver might be unable to admit work destined for a free receiver. That would strand prefill compute and downstream decode slots. A wedged read [L41] is **not** evidence of that healthy-queue effect.

Can estimating unique source bytes still pinned per destination raise goodput by 5% over tuned per-peer permit counts, decode token credits, byte watermarks, routing and adaptive phase assignment [L806] under transient healthy skew with no additional stale reads or starvation? Hypothesis requires variable transfer sizes and concentrated residual hold times. Measure overlap of exclusive pins with blocked eligible work. Remove only the capacity constraint in a replay before designing a controller. Stop if immediate relief cannot change completions or if simple credits suffice. The strongest threat is that the router or transport already bounds the relevant lifetime. Two destinations must progress independently. Local replay needs event logs, decisive test requires real transfers.

## C3 · Can faster experts make another rank wait longer?

L-04,08,09,10,11,13,16,17. Alcor diverts hot expert branches to the CPU and measures distributed gains [L31]. Apto adapts to competing CPU work [L32]. CPU shortages already delay multi-GPU serving [L30]. Under expert parallelism, an earlier expert finish may still delay the next collective if that host also submits critical GPU work. GPU ranks then wait for a late launch. This is a hypothesis about the **cause of a rank change**, distinct from the cost of executing an expert.

Can per-rank launch slack predict when to disable assistance better than static pinned cores, a fixed expert cap, GPU-only expert balancing [L407] and progress-based assignment, yielding 5% more compliant completions under shifting skew at fixed CPU and power budgets? First compare static isolation and assistance off under matched branch traces. Stop if launch delay never becomes critical, or isolation suffices. Risk grows with coordinated arrivals but could vanish with dedicated hosts or graph replay. Need a host-assisted implementation and synchronized multi-rank observations. Local work cannot establish the effect.

## Pass 1 · Lead review

Each column is an independent way to reject the question. Search strings and supporting records are in [coverage](coverage.md). Open tests remain obligations.

|Attack|C1|C2|C3|
|---|---|---|---|
|Novelty|Open. [L6][L7] provide adaptive control. Check empirical grid search for a decision-loss study.|Open. Trace the release of [L47] permits relative to [L37].|Open. [L31][L32] cover adaptation. Check launch-aware alternatives.|
|Adjacent|Survives as measurement only. Bucket tuning [L58] provides the primitive.|Open. Test per-peer flow control [L810] plus network-aware routing [L804].|Open. Compare work stealing [L32] and transfer-aware balancing [L235].|
|Combination|Survives if a non-prefix feasible set changes an actual decision [L6].|Survives only if receiver load fails to identify the source opportunity cost [L47].|Survives only if the slow rank changes despite a faster assisted branch [L30][L31].|
|Simplicity|Open. Profile exact aligned choices and tune dispatch [L52].|Open. Sweep static permits and byte caps [L47].|Open. Pin cores first [L30].|
|Scale|Open. Test long context and multiple active decodes [L7].|Open. Add alternative routes and elastic pools [L806].|Open. Compare two ranks to cross-node barriers [L31].|
|Oracle|Open. Enumerate feasible chunks and replay [L6].|Open. Relax pin capacity only [L37].|Open. Remove only launch stalls [L30].|
|Correctness|Open. Require sequence-level equivalence [L55].|Survives as admission only. No unsafe block reuse [L39].|Open. Check exactly-once routing and reduction [L407].|
|Feasibility|Open for CUDA. Local successive work available [L54].|Open. Need event instrumentation and transfer hardware [L37].|Open. Need an auditable implementation of [L31].|
|Relevance|Open. Hardware reports [L50] need deployment frequency.|Open. [L41] is a failure case. Collect healthy traffic.|Open. Load probes [L30] differ from [L31] workloads.|
|Scoop|Open. Recheck [L51][L57] before profiling.|Open. Monitor [L44][L48].|Open. Compare recent [L31][L235][L236].|

Independent check concurs on the need for a fixed expert replay, physical core and NUMA isolation, and per-peer byte limits. C1 is exclusively a measurement question. Sort aligned choices by measured tail time and retain the largest progress so far. This already gives exact lookup for a fixed state. C2 must outperform predictive rejection and credit control [L602]. C3 must persist after isolating physical cores.

## Additional candidates screened out in pass 1

The precise claim in each row fails the novelty gate. These are decisions about those claims, not whole topics. For every row the comparative hypothesis is that the named use of otherwise idle capacity beats the indicated immediate control on delivered goodput. The cheapest test is the source comparison shown. No compute or second review is warranted for these versions.

|ID and lenses|Idle resource, trigger, why now and proposed test|Counterevidence and scope of KILL|
|---|---|---|
|C4 04,13|Matrix capacity between decodes. Adapt chunks to deadline slack instead of a fixed budget under bursty prompts.|[L6][L7][L701] already adapt. C1 independently tests the representation of time.|
|C5 06,10,16|Idle decode pool under fluctuating agent loads. Deflect prefill versus a static ratio.|[L239][L806][L811] target this. [L419] supplies reverse-direction work.|
|C6 05,07,13|Prefix loss makes GPUs redo old work after a burst. Reserve for open agent sessions versus greedy admission.|[L801] directly studies this. Long admission waits remain a cost.|
|C7 08,10,16|Stages wait on uneven speculative work. Jointly tune layer split, chunk and draft versus fixed pipeline.|[L201] directly evaluates this. Fixed splits can hurt.|
|C8 01,03,14,15|Idle healthy ranks during recovery. Serve through partial restoration versus full restart.|[L205][L214] cover phased recovery. New claims would need a different state invariant.|
|C9 05,11,17|Unused bandwidth under SM partitioning. Throttle background traffic against foreground deadlines versus compute-only control.|[L141] implements the feedback loop. Tight allowances can make it lose.|
|C10 05,06,09|Prefill storage path saturated while decode NIC is idle. Borrow its ingress versus direct load.|[L28] directly does this. Real tool delays could remove headroom.|
|C11 07,10,17|Local hot spots strand rack power. Route and cap jointly versus fixed distribution.|[L301][L302] target these constraints. Do not generalize simulated expansion to physical capacity.|
|C12 04,05,16|Host preparation leaves device waiting. Move tokenization onto the GPU versus CPU preparation.|[L138][L139][L24] and tuned host alternatives undermine the generic claim.|

For each rejected idea, the existing mechanism is enough to reject novelty even if the practical upside, scale, oracle, correctness or access remains uncertain. An unevaluated transfer to another architecture is not a survivor. [Independent first-pass review](frontier/attack.md) expands C1–C3.

## Pass 2 · Rulings after fresh searches

[Brief](pass2/brief.md) and raw reviews from [GPT](pass2/c.md), [Gemini](pass2/g.md), [Cursor](pass2/x.md) and [Claude](pass2/a.md) include searches and attack details. Treat their claims as leads. [Reopened sources](frontier/review.tsv) and the rulings here take precedence.

|Card|Independent objections and ruling|Disposition|
|---|---|---|
|C1|All four identify trivial exact lookup or upstream dispatch tuning. Gemini argues work-centric decomposition removes the concern. [L915] attacks tile imbalance, without guaranteeing monotone request times. Claude identifies a second explicit assumption [L910]. GPT identifies the mixed attention control [L904]. Cursor points to [L902]. [L911] is closed, so do not assume that proposal shipped. The exact lookup is a baseline. Only the decision-loss measurement passes conditionally.|MEASURE-FIRST, low. Neither prevalence nor materiality established.|
|C2|GPT found coupled source capacity [L905]. Gemini points to Mooncake and controller alternatives [L705]. Claude found selectable reservation [L908][L909]. Cursor found the decisive [L901]. It reproduces one live slow receiver blocking a fast one and proposes a per-decoder physical pin budget with fencing. An artificially small pool and slow decoder limit prevalence claims. A more elaborate estimate has no demonstrated advantage over this direct baseline.|KILL. Do not claim the budget is deployed or that the measured loss is typical.|
|C3|All four dispute the assumed launch dependency. [L31] preserves graph replay. GPT and Cursor add [L906][L903]. Gemini cites [L917], whose scope does not establish graph coverage for all experts. Claude emphasizes pinning. A boundary between steps can still stall, but that is ordinary host provisioning [L30] unless independent evidence identifies a new last-rank effect.|KILL as framed. No distinct mechanism demonstrated after the graph control.|

Pass 2 supersedes the tentative high priority of C2 in pass 1. The new primary evidence was decisive even though only one reviewer located it. No narrower C2 or C3 is promoted on conjecture.

A final terminology sweep added Reservoir [L919]. The paper uses binary search even when packing multiple requests. Its reported comparison changes deadline accounting and reserves. Hold those fixed. This does not upgrade C1's confidence.

## Ratings after gates

Ratings are judgments about the stated claim. Supporting evidence refers to its specific missing link. No aggregate score. A high scoop risk is adverse.

|Candidate|Gap confidence|Evidence|Impact if real|Depth|Feasibility and reproduction|Thesis fit|Scoop risk|Upside and test cost|
|---|---|---|---|---|---|---|---|---|
|C1|Low, repeated assumption but no loss established [L6][L910][L919]|Low, [L50] is one historical path|Medium, could guide calibration and simplify policy|Medium for causal measurement, low for lookup|High for local screening, medium for reproducible service tests on pinned CUDA versions|Medium conditional on transferable result|High, paths actively changing [L902]|Unknown. Cheap shape screen, device time needed for the decision test.|
|C2|Low, direct RFC [L901]|High for controlled failure, low for residual benefit|High under fan-out|Low incremental over the proposed control|Medium with real transfers, medium reproduction of artificial pressure|Low|Very high, RFC names mechanism|Controlled upside substantial only versus unbounded baseline. Costly to test beyond it.|
|C3|Low, graph control [L31]|Low for launch mechanism|High if it delayed an entire replica|Low as framed|Low, both parity and device type uncertain|Low|High [L906]|No demonstrated removable launch. Multiple ranks needed.|

C1's unanswered gate is provisional. Falsification and a strong baseline are specified. One-year feasibility depends on compute. Meaningful upside is an untested possibility, not a passed empirical gate. The other two fail before resource ranking.
