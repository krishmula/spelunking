# R11 candidate inventory and pass 1

Three questions advanced to independent attack. All are measurement questions. No demonstrated improvement. Numeric cutoffs are proposed decision margins.

## C1 | Does avoiding edits erase the value of drafting through them?

L-05 L-06 L-08 L-12 L-13. Agent history trimming breaks prefix reuse. Callo [L1] can draft from old state during exact refill. History stabilization [L2] batches edits and bounds growth. Penelope [L7] treats eviction. Can an edit-aware eligibility rule predict when Callo adds at least 5% all-request latency reduction over stabilized, residency-managed serving with streaming transfer at equal task quality and capacity? Stabilization may concentrate the remaining edits into rare large rewrites. Extra context can itself crowd out old KV. Hypothesis: residual edits are more expensive but less draftable, erasing average gains even where miss speedups survive. Screen paired histories and bound hideable time before implementing anything.

Pass 1. Novelty and adjacency narrow to the changed joint distribution after prevention [L1] [L2] [L16]. Combination requires showing selection changes acceptance and free decode time together. Simplicity: just stabilize or adjust retention. Scale: saturated decode removes slack. Oracle: even hiding all residual refill might fail. Correctness: identical target conditioning within each edit policy only. Feasibility: local replay, then two H200 NVL 141 GB on one NVLink host with 512 GB RAM, shared lab unconfirmed. One GPU tests acceptance only. Relevance: coding sessions [L1], deployment mix uncertain [L6]. Scoop risk high from both groups. Hours unknown pending trace access.

## C2 | Does a batch energy crossover predict service energy?

L-04 L-08 L-13 L-16 L-17. [L3] measures board joules per accepted output at fixed batch. [L4] changes speculation with demand. Can a predictor using actual scheduler occupancy, verification shape and idle intervals predict the sign of energy change better than fixed-batch lookup under bursty arrivals at matched completed work and latency targets? Hypothesis: occupancy changes endogenously with speculation, so even an arrival-weighted baseline misranks configurations. Cheap test: compare static versus realized occupancy reconstruction and an idle-power control. Kill if a simple duty-cycle adjustment predicts the same decisions within 5%.

Pass 1. Novelty threat [L3] explicitly studies batch and energy. Adjacent goodput control [L4] [L315]. Combination must show endogenous occupancy changes the decision. Simplicity: static batch table plus idle accounting. Scale: saturated and continuously idle cases may be trivial. Oracle: bound configuration regret. Correctness: same outputs and completed arrivals. Feasibility: one metered H100 80 GB host, 256 GB RAM, second H200 for transferability, no network. Colab counter availability unknown, Mac for analysis only. Relevance: variable demand, unknown real savings. Scoop high. Hours unknown until pilot.

## C3 | Do released draft blocks actually admit work?

L-03 L-04 L-05 L-07 L-08. Dynamic speculation can stop drafting yet keep memory. [L336] already proposes release and recovery. Can an allocator-aware counterfactual predict additional on-time completions better than free-byte counts when requests cycle across the disable threshold with shared prefixes? Hypothesis: grouped pools, reuse and rebuild costs make nominal reclaimed space largely unusable. Cheapest test: replay actual allocation requests against ideal instantaneous release, then charge rebuild. Kill if less than 5% goodput headroom or existing counters predict it.

Pass 1. Novelty threat is the issue itself, including negative results. Adjacent scheduling [L316] and eviction [L5]. Combination needs a measurable error from allocation constraints. Simplicity: hysteresis or fixed cap. Scale: sustained off or ample space defeats premise. Oracle: additional admissible requests only matter with waiting work. Correctness: rebuild before use. Feasibility: Mac trace replay, single CUDA host with 80 GB H100 and 256 GB RAM for final claim, smaller Colab GPU for pressure only, no network. Trace and hardware unconfirmed, cost unknown. Relevance: reversals must occur naturally. Scoop extreme [L338].

## Other candidates screened in pass 1

These cards record the claim tested, including ideas generated in the specialist maps. KILL rejects the stated contribution. Parked leads lack evidence of exposure or of a useful upper bound and did not enter pass 2. For each, a negative test would mean the simpler control suffices in the stated regime. Compute codes follow the table.

|ID and lenses|Existing behavior, changed condition and proposed question|Strongest attack and decision|Smallest disproof and scale risk|
|---|---|---|---|
|C4 05/08|Could drafting against invalidated KV hide agent edits without changing committed state?|KILL [L1] already verifies against exact KV. C1 tests what remains after prevention.|A. Compare streaming alone. Busy decode can erase slack.|
|C5 04/08/13|Can workload-specific draft depth restore throughput as continuous batch grows?|KILL [L4] [L441] [L121] and R04. Existing profiles and feedback address this.|B. Best fixed versus table. Graph buckets can dominate.|
|C6 05/08/16|Can a small active draft cache retain exact generation by checking full history?|KILL [L202] [L206] [L208] [L209].|B. Fixed window [L477] versus adaptive. Full backing and reload remain.|
|C7 06/08/10|Can shared draft capacity absorb demand fluctuations across replicas?|KILL [L313] already evaluates pooling. [L308] reuses existing services.|D. Zero transfer bound versus local. Many-to-many contention dilutes gains.|
|C8 05/08/12|Can replay avoid materializing every hybrid recurrent state?|KILL [L51] [L340] and R04. Restored checkpoint effects belong to R10.|B. Compare compact input replay against saved state. Memory multiplies by batch.|
|C9 08/12|Can processor-aware tests detect sampling errors despite similar quality?|KILL [L120]. [L406] adds a numerical confound.|A. Tiny exact finite-support example. Finite tests do not certify every batch shape.|
|C10 04/08/11|Would per-request minimum draft budgets improve fairness?|KILL as a proposal alone. [L315] explicitly suggests this and [L344] targets request budgets.|B. Compare equal minima and deadline policy. Long jobs may distort token fairness.|
|C11 04/08/13|Could scheduling by remaining tool steps improve job time over request-only scheduling?|KILL [L157] combines switching and scheduling. Small residual oracle margin in one setting.|B. Remaining-step oracle before predictor work. Branching breaks fixed paths.|
|C12 05/08|Can a code corpus plus a neural drafter improve edits?|KILL [L151] [L155]. Reuse across trust domains also changes R05 assumptions.|A. Session-only suffix matching. Host index footprint grows across users.|
|C13 08/17|Can board energy flip sign despite token speedups?|KILL [L3] [L352] [L353]. C2 concerns *advance decisions*.|B. Matched output sweep. Idle periods change the answer.|
|C14 03/05/07|Can releasing idle speculative memory admit work?|KILL [L459] [L484] [L450]. C3 tested whether accounting errors remain.|B. Capacity-matched no-draft control. Gains vanish at different loads.|
|C15 04/05/11|Can a better frequency policy beat recency on all agent traces?|KILL universal claim [L5]. Equal hit counts obscure different miss costs.|A. Compare recency and depth-weighted replay. Steady sessions favor recency.|
|C16 05/08/13|Does delayed replanning during cold-prefix churn amplify deadline misses in sparse offload?|Park. [L209] adapts, [L244] studies load steps. Joint incidence unknown.|D. Time-align misses and plan age. Kill if no overlap or fixed cap dominates.|
|C17 04/08/16|Can effective expert overlap predict when extra verification becomes cheap?|Park. [L303] [L310] already price experts. Need evidence beyond activated weights.|D. Bound savings using identical expert sets. Network skew may dominate.|
|C18 08/13|Does token delivery shape reverse the ranking under reader deadlines?|Park. [L50], R06 and output buffering make a metric-only claim weak.|A. Re-score timestamps with equal buffering. Non-streaming agents see no stalls.|
|C19 01/02/12/14|Can migrating active draft state beat moving committed target state and restarting drafts?|Park. [L313] and R04. No frequency or recovery budget established.|D. Charge zero-copy transfer against replay. Infrequent migration caps impact.|
|C20 09/10/15|Can work stealing preserve suffix-locality benefits while rebalancing?|Park. [L14] [L313], R05 and R09. Locality versus skew already recognized.|D. Perfect placement bound before stealing. Stale routing may dominate.|
|C21 05/08/12|Can quality-preserving approximate verification replace exact checking for reasoning?|KILL generic claim [L158] [L207]. Exact sampling is a separate requirement.|B. Match task score and solution budget. Small errors compound on long traces.|
|C22 04/05/08|Does maintaining a session retrieval index cause costly prefix evictions for agents?|Park. [L151] uses host memory. Distinct resource pools can invalidate the premise.|A. Inventory shared bytes before benchmarking. Dedicated host capacity breaks coupling.|
|C23 04/05/07|Can accounting for hybrid state bytes reverse CORE-DRAFT routing choices?|Park. [L121] explicitly asks for state accounting. [L459] changes the cost.|B. Rank choices under ideal memory reclamation versus static caps. Need online admission exposure.|

Compute for rejected or parked ideas is hypothetical. A means local CPU/M5 for symbolic tests, timestamps or small model screening, limited by trace access. B means one CUDA host, ideally H100 80 GB [L448], 256 GB host memory, smaller Colab model for screening only. D means at least two devices, ideally two hosts each with two H200 141 GB [L437] and 512 GB RAM, NVLink within and measured 400 Gb/s between hosts. Smaller single-host replay cannot establish network tails. No confirmed lab reservation, no estimates beyond unknown runtime for unselected tests. Obtain a trace or shared allocation only after a fresh review. Hardware did not determine a rejection.

## Pass 2 | Independent rejections and rulings

The reviewers received identical C1–C3 cards, constraints, the then-current ledger and the ten attacks. All three supplied fresh searches. [Searches](pass2/queries.tsv) and [reopened sources](pass2/new.tsv) supplement the specialist files. A was Codex gpt-6.3-astra medium, B Gemini 4 Neon medium. C was Cursor, requested Grok 4.7 medium, execution model unconfirmed. The Claude Opus 5.5 seat was interrupted before provider start and had no quota per the user. No fourth vote. No substitute model.

|Card|A|B|C|Judgment|
|---|---|---|---|---|
|C1|Callo already gates by slack and expected acceptance. Preventing edits can remove the benefit.|PORTAL and AKV preserve cache across history changes.|Residual edits may be rare outside selected coding policies. Concurrent stale-draft work threatens priority.|Keep the conditional measurement only. [L470] §4.1.3 and [L471] undermine equivalence to exact pruning. They are strong quality-matched alternatives. [L457] selects misses. [L404] demonstrates a real masked-history cost. The share after stabilization remains open.|
|C2|Realized occupancy leaks the answer. Existing service energy predictors are serious controls.|Effective batch modeling plus batch energy may suffice.|TableTune found stable latency ordering under bursts. Static lookup plus idle power may win.|Keep advance prediction only. [L350] §6.1 excludes speculation. [L309] explicitly leaves bursts and excludes unstable preemption. [L441] §6.2 is real negative evidence. [L351] [L354] require stronger controls. No evidence yet that the complicated predictor is necessary.|
|C3|The December issue update already demonstrates a capacity-matched win and reversal.|Windowed MTP removes much of the memory cost. Groups share a physical pool.|A hybrid release PR already admits waiting work. Nightjar implements adaptive recovery.|KILL as a standalone thesis. [L484] [L459] [L450] Table 14 and [L477] Appendix Tables 14–15 jointly undercut the premise. Repeated threshold crossings with shared prefixes may differ, but there is no independent evidence of material remaining loss after those controls.|

All three challenge simple baselines and the value of the combination. Two independently point to shipping pressure on C3. No vote establishes novelty. [L1] related work itself names StaleSpec. OpenReview returned a browser challenge and the secondary mirror was inaccessible, so no claim about its evaluation or acceptance status is used. A public implementation [L457] provides a local starting point. The evidence does not establish workload prevalence.

|Attack after narrowing|C1|C2|C3|
|---|---|---|---|
|Exact prior work|Original drafting solved [L1]. Conditional residual open.|Fixed-batch crossover solved [L3]. Advance policy regret open.|Direct capacity study [L484].|
|Adjacent|Visibility and output reuse [L470] [L456].|Cluster and frequency control [L473] [L474].|Window and dedicated pool [L477] [L412].|
|Combination|Require effect on eligibility calibration beyond smaller miss count.|Require decision change beyond a combined lookup [L309] [L351].|No demonstrated coupling beyond ordinary allocation.|
|Simplicity|One bounded rewrite rule may win.|Duty cycle plus wake model may win.|Existing cap, window or threshold control.|
|Scale|No decode slack under saturation.|Saturated configurations may converge.|Existing stress tests cover adaptation.|
|Oracle|Residual hideable share unknown.|Feasible regret unknown.|Reported controls explain example.|
|Correctness|Compare exact conditioning within policy. Live task gate across policies.|Hold sampler, implementation and work fixed.|No independent correctness contribution.|
|Feasibility|Trace reconstruction and dual-GPU validation uncertain.|Metered access uncertain.|Feasible but weak merit.|
|Relevance|Only edited agents, prevalence unknown.|Variable load established [L56], energy effect unknown.|Exposure after fixes unknown.|
|Scoop|High [L1] [L470].|High [L3] [L441].|Very high [L411] [L459].|

C1 and C2 remain MEASURE-FIRST, low public-gap confidence. The prediction targets in the original cards survive. A new scheduler, energy law, release algorithm or priority claim does not. See [proposals](proposals.md) for gates and [dossier](dossier.md) for ranking.
