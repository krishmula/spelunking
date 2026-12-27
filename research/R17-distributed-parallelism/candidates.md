# R17 candidate cards

The file has five parts: the final cards (Part 0), the cards sent to the confirmation review (Part 0b), the narrowed cards that went to it (Part 1), the first review's outcomes (Part 2), and the 18 original cards (Part 3). Original cards are kept as written, including claims the review showed to be wrong.

# Part 0. Final cards

Three questions survive two reviews and a confirmation review. All three are MEASURE-FIRST: designed, not run. Thresholds are heuristics set before any run. What changed and why is in [pass2/confirmation.md](pass2/confirmation.md). Full plans are in [proposals.md](proposals.md).

## C02'''. How much could any layout-switching policy win on hours of real traffic?

- **Lens:** L-15, L-10, L-04.
- **Question:** On contiguous public traffic and a fixed set of GPUs, can any switching policy raise the share of requests that meet both TTFT and TPOT targets by at least 5 percentage points over the best simple rival, after paying for its pauses?
- **"No" means:** For a given fleet size, a proven upper bound is less than 5 points above the best rival in every cell of a grid fixed in advance.
- **"Yes" means:** A real schedule, even one found with hindsight, is at least 5 points above the best rival in some cell. A bound above 5 points proves nothing alone.
- **Rivals:** Best fixed mix of layouts. The same mix with routing by prompt length and stage, as in ATP [L627]. A tuned threshold policy with a cooldown [L3].
- **Closest work:** [L380] and [L723] (minutes of traffic), [L680] (a bound without latency targets), [L627] (names the full-knowledge problem, does not bound attainment), [L722] (simulated, about 15%, no targets).
- **Hypothesis:** Above 5 points for one to a few groups of GPUs near the load where layouts cross. Below it for large fleets.
- **First test:** Laptop. For each fixed layout, compare the bound with an exact answer on small cases and a replay on one hour. Continue at 2 points of slack or less. Stop at 3 or more after tightening.
- **Status:** MEASURE-FIRST. The first test needs no GPU.

## C01'''. How much do separate KV pools cost, and how much does moving requests recover?

- **Lens:** L-23, L-05, L-10.
- **Question:** On four GPUs with a dense model and long outputs, at equal KV room and with routing that sees free KV, how much goodput do separate replicas lose because their KV pools are separate, and how much of it does request migration recover?
- **"No" means:** Removing the walls between pools, at measured replica speeds, adds less than 5% goodput at every output length and load below overload in a fixed grid.
- **Reference:** TP4 at natural and at capped KV room, reported with its sign. The remaining gap to TP is reported, not explained.
- **Closest work:** [L710] turns migration off and reports tail latency at natural KV room. [L7] measured 7.9% of memory stranded, 0.7% with migration. [L88] credits TP's lead to KV room without a control. [L684] adds KV room without TP.
- **Limit on size:** For a 32B model on 96 GB GPUs, stranded room is at most 2.2% with 2k-token requests, 8.8% at 8k and 17.7% at 16k (calc, `tools/bounds.py`).
- **First test:** Laptop replay on the trace used for C02'''. Stop if the gain is under 5% everywhere.
- **Hidden cost:** vLLM does not offer live migration between separate engines [L711]. The cheap stand-in rebuilds KV on the target, at 0.1 to 0.25 s per move in one report [L720].
- **Status:** MEASURE-FIRST. The laptop test needs no GPU. The real test needs one four-GPU node.

## C11'''. What does one cross-node measurement add to choosing a layout?

- **Lens:** L-16, L-18.
- **Question:** When TP or expert parallelism spans nodes, (a) does calibration on one node pick a layout within 5% of the best measured goodput, and (b) does adding one calibrated cross-node measurement lose less goodput than a planner shortlist given the same GPU-hours?
- **"No" means:** For (a), the pick is more than 5% below the best in over a fifth of the held-out choices. For (b), the shortlist does as well or better. The two are reported separately.
- **Scope:** Only choices whose best and worst layouts differ by more than 5%, plus the share of all choices where that is true.
- **Closest work:** [L686] ranks inside one node and for two-node pipelines. [L717] picked the best training setting in three sweeps from one-node projections. [L727] shows calibration rescuing a planner on one node.
- **Evidence for errors, not wrong picks:** 2.7 against 48 to 50 microseconds per collective [L698]. A buffer setting explains 2.0 of 9.3 ms of one cross-node penalty [L716].
- **First test:** Laptop check on public rows [L725]. They are not a clean sweep: 799 of 820 multi-node rows also separate prefill from decode, and vendors chose the layouts.
- **Status:** MEASURE-FIRST, blocked on compute.

# Part 0b. Cards as sent to the confirmation review

Kept as written. The status line and thresholds here are superseded by Part 0.


Why the other cards ended is in [pass2/synthesis.md](pass2/synthesis.md).

## C01''. What is left of tensor parallelism's lead once replicas can move requests?

- **Lens:** L-23, L-05, L-10.
- **Problem:** With equal GPUs, TP often serves more requests in time than separate replicas. Three causes are mixed together: fewer weight copies leave more KV room, one pool strands less KV room, and each step is faster. The remedies differ. Extra room can come from smaller or shared weights [L684]. Stranded room can come back by moving requests [L7]. Only the third needs collectives on every step.
- **Existing work:** [L88] credits KV room without a control. [L7] measured stranded room between replicas, 7.9% of memory with load-aware dispatch and 0.7% with migration, with no TP comparison. [L684] adds room without TP, offline only. [L87] and [L231] choose layouts from memory. [L688] separates resource effects of weight precision, not of layout.
- **Exact gap:** In our searches, no real-GPU study splits TP's goodput lead into these three parts, or tests whether migration removes the lead at equal KV room.
- **Research question:** Can replicas with fresh KV-aware routing and request migration stay within 5% of the best TP layout's goodput, under joint TTFT and TPOT targets, at equal GPUs and equal KV room, for a dense model with several KV heads? "Yes" means TP's remaining lead is only KV room. "No" means at least 5% remains at some load below overload, so speed or pooling matters.
- **Hypothesis:** Migration closes the pooling part. What remains appears only when TPOT targets are tight, and it is step time.
- **Method:** Four layouts: 4xTP1, 2xTP2, TP4, and 4xTP1 with migration. Independent engines, not the engine's own data-parallel mode. Two KV settings: natural room, and capped to equal logical room. Plus a replay that keeps measured replica speeds and removes only the walls between pools.
- **First test:** Laptop. From the public one-year trace [L695][L683], estimate how often one server of a model is near full while another could take the next request. Then a queue replay for the upper bound on what removing walls can win. Stop if the bound is under 5% whenever fresh routing is on.
- **Scale risk:** Stranding shrinks as more requests fit per replica. For equal-sized requests on four replicas it adds at most 3 slots, so 19% at 4 per replica and 5% at 16.
- **Compute:** Laptop, then one four-GPU node for about 18 GPU-hours (3 KV conditions x 3 layouts x 3 loads x 2 repeats x 5 minutes on four GPUs), give or take half.

## C02''. How much could any layout-switching policy win on hours of real traffic?

- **Lens:** L-15, L-10, L-04.
- **Problem:** At least six 2026 systems switch a model's layout while serving. They show gains on short or synthetic traffic. Nobody deciding whether to deploy one can see the most it could ever win over simpler choices.
- **Existing work:** [L380]: perfect switching beats fixed layouts by 23 to 29%, over ten minutes. [L3]: calibrated threshold policy, 0.2 to 0.4 s pauses, 375 s synthetic trace. [L381]: synthetic bursts. [L680]: a provable bound for switching policies, without latency targets or resident KV. [L625]: hindsight for placing whole models, for cost.
- **Exact gap:** In our searches, no source gives an upper bound on joint TTFT and TPOT attainment for switching one model's layout over contiguous hours of public traffic, with pauses charged.
- **Research question:** Can any switching policy raise the share of requests meeting joint TTFT and TPOT targets by at least 5% over the better of the best fixed mix of layouts and a calibrated threshold policy, on contiguous public traffic, on a fixed set of GPUs, after measured pauses? "No" means a proven upper bound is under 5% in every cell of a grid fixed in advance. A bound above 5% proves nothing by itself, and leads to building a policy that reaches it.
- **Hypothesis:** The bound is under 5% at fleet scale and above it only for one to a few instances with load near the crossover.
- **Arithmetic:** With a 1.5 speed ratio and free switching, the most throughput switching can add over one fixed layout is 20% when work splits evenly between regimes, 11% at 30/70 and 9% at 25/75.
- **Method:** A relaxation that contains every legal policy, checked against exact search on tiny cases. Grid of rate scales, targets and pause lengths from 0.015 to 60 s, fixed before running.
- **Simple rivals:** A fixed mix such as one TP2 group with two single-GPU replicas. A threshold policy with a cooldown. Spare capacity.
- **Scale risk:** Many replicas smooth traffic, which is part of the hypothesis.
- **Compute:** Laptop for the bound. About 7 to 10 GPU-hours on one node to measure step times and pauses.

## C11''. Do single-node measurements still rank layouts once expert or tensor parallelism spans nodes?

- **Lens:** L-16, L-18.
- **Problem:** Short calibration runs rank layouts well inside one node, and for pipelines across two [L686]. Collectives across nodes take different code paths. One planner assumed about 2.7 microseconds where serving saw 48 to 50 [L698].
- **Existing work:** [L686], [L363], [L370], [L367], [L640], [L691].
- **Exact gap:** In our searches, no real-GPU study measures ranking loss when TP or expert parallelism crosses a network that is not flat.
- **Research question:** Can calibration from one node pick a layout within 5% of the best measured goodput when TP or expert parallelism may span two or more nodes, compared with a planner shortlist plus one check run on the same time budget? "No" means the shortlist does as well or better.
- **First test:** Score published multi-node sweeps on a laptop, if raw data can be found. We have not confirmed that it exists.
- **Scale risk:** Planner versions change fast, so the result must explain which modelling error flips the ranking.
- **Compute:** Blocked. 33 GPU-hours for one pass of 50 settings x 5 minutes x 8 GPUs, and at least 100 with repeats. Needs a new allocation.

# Part 1. Narrowed cards

Each is a new card. Thresholds are heuristics set before any run.

## C01'. How much of tensor parallelism's lead is KV room stranded in separate replicas?

- **Lens:** L-23, L-05, L-10.
- **Problem:** With equal GPUs and equal total KV room, replicas still split that room into separate pools. One replica can preempt requests while another has free room. A TP group has one pool. Nobody choosing a layout can see how much of TP's lead comes from this, and so cannot tell whether better routing would recover it without collectives.
- **Existing work:** [L88] credits TP's lead mostly to released KV capacity. [L87] gives a crossover rule that already picks TP2 for [L88]'s case. [L231] takes the minimum of demand and KV capacity. [L341] compares layouts with little KV pressure. [L617] fixes routing that used stale KV counts.
- **Exact gap:** In our searches, no real-GPU study holds total logical KV room equal and measures what separate pools cost.
- **Research question:** Can a measured stranding term improve held-out goodput under joint TTFT and TPOT targets by at least 5% over the better of [L87]'s rule and a balanced-demand [L231]-style selector, with four GPUs, one dense model, matched logical KV room and fresh routing? "No" means the best layout itself gains under 5%, or stranding adds less than that to the selector.
- **Hypothesis:** Stranding matters when a replica holds few long requests, and fades as more requests fit per replica.
- **Cheapest decisive test:** Four replicas, two TP2 groups and TP4 on one node. Run uncapped, then with matched logical KV slots, then with ideal routing. Repeat with the order of changes reversed and report the interaction.
- **Simple rivals:** KV-aware routing, moving a request between replicas, 8-bit KV.
- **Scale risk:** Four GPUs do not show TP8 collective cost.
- **Compute:** One four-GPU node. 10 to 20 GPU-hours to screen.

## C02'. Is online layout switching worth its pauses on hours of public traffic?

- **Lens:** L-15, L-10, L-04.
- **Existing work:** [L3] switches TP and DP layouts with a calibrated policy. [L1] and [L22] resize EP. [L379] and [L381] cut switch cost. [L625] compares hindsight with static placement, but for moving whole models and for cost. [L620] is a benchmark for autoscaling planners.
- **Exact gap:** In our searches, no study bounds the value of switching one model's layout on a fixed set of GPUs, over contiguous multi-hour public traffic, with pauses and preparation charged.
- **Research question:** Can online switching raise the share of requests meeting joint TTFT and TPOT targets by at least 10% over the better of the best fixed layout and [L3]'s calibrated policy, on held-out public traffic, after charging measured pauses and preparation? "No" means a certified upper bound with perfect foresight gains under 5%.
- **Break-even:** With a speed ratio of 1.5 between layouts, a phase must last three times as long as the pause.
- **Cheapest decisive test:** Laptop replay. Upper bound as a function of switch cost, on public traces.
- **Simple rivals:** One mixed static split, or adding headroom.
- **Scale risk:** A router over many replicas smooths traffic, so switching may matter only for small fleets.
- **Compute:** Bound runs locally. About 10 GPU-hours to measure step times per layout.

## C03'. Predict the best scaling fix at a GPU count you have not measured

- **Lens:** L-24, L-18, L-23.
- **Existing work:** What-if replay exists for training: [L633], [L635], [L632]. [L588] diagnoses inference by comparing collectives with their ideal transfer time and checking the gap between fastest and slowest rank. [L593] finds critical paths in production inference. [L56] shows that removing barriers inside all-reduce raises TP8 throughput by 18.6%.
- **Exact gap:** In our searches, no inference study ranks fixes at a held-out TP width and then applies the fixes to check.
- **Research question:** Can dependency replay with per-kernel and collective scaling models predict the best fix and its step-time gain at a held-out TP width better than [L588]'s simple method, on identical outputs? "No" means the simple method picks the same fix, or its error is within 5 percentage points.
- **Hypothesis:** The methods disagree when shards get small enough to change kernels, or when waits come from the host.
- **Cheapest decisive test:** Fit on TP1 and TP2, predict TP4, apply three fixes alone and together.
- **Simple rivals:** [L588]'s method plus a repeat run.
- **Scale risk:** High. The known surprises appear at TP8.
- **Compute:** Screen on one four-GPU node, 15 to 30 GPU-hours. Decisive test needs an eight-GPU switched node.

## C04'. A slightly slow GPU in a wide expert-parallel group: shift load, eject, or ignore?

- **Lens:** L-14, L-10, L-15.
- **Existing work:** [L351] and [L227] place experts by measured GPU speed. [L22] and [L163] remove failed ranks. [L646] removes the communication barrier. [L652] locates faults. [L656] detects slow nodes in training.
- **Exact gap:** In our searches, no study gives a tested rule for choosing among the three when a GPU slows mid-service by 5 to 15%.
- **Break-even:** Ejecting one of W ranks costs about W/(W-1). It beats ignoring only when the slowdown exceeds 1/(W-1), which is 6.7% at 16 ranks and 3.2% at 32.
- **Research question:** Can shifting expert load away from the slow rank keep at least 5% more goodput than the better of watchdog-plus-eject and doing nothing, at EP16 or EP32, with one GPU slowed by 5 to 15%? "No" means the better simple choice is within 5%.
- **Cheapest decisive test:** Model from published step breakdowns. Attention on the slow rank cannot be shifted by moving experts, which caps the gain.
- **Simple rivals:** Send fewer requests to the slow rank. Speed-aware placement run periodically.
- **Scale risk:** High. The claim is about 16 or more ranks.
- **Compute:** Model runs locally. Decisive test needs 16 or more GPUs. No access path yet.

## C06'. When does a simple bandwidth model pick too many GPUs for quantized weights?

- **Lens:** L-23, L-21.
- **Existing work:** Precision and width sweeps exist: [L341], [L621]. [L588] shows a mixture-of-experts model where small shards made TP8 slower than TP4. [L622] changes kernel tiling for small FP4 batches.
- **Exact gap:** In our searches, no study tests whether timing the shard-sized kernel corrects the GPU count chosen for a step-time target.
- **Research question:** Can shard-specific kernel timing halve the GPU count chosen for a held-out step-time target, compared with a selector using memory bandwidth plus measured collectives, without missing the target? "No" means both selectors choose the same width in at least 90% of cells.
- **Cheapest decisive test:** Three precisions, TP1, TP2 and TP4, batch 1 to 64, with kernel names checked at each width.
- **Simple rivals:** Just measure every width. There are only three or four.
- **Scale risk:** Low, but the simple rival is very strong.
- **Compute:** One four-GPU node, 8 to 15 GPU-hours. GH200 has no FP4 kernels.

## C09'. What is left of link contention after small chunks and network priorities?

- **Lens:** L-19, L-16, L-13.
- **Existing work:** [L431] paces transfers inside NVLink domains and shows 256 MiB fixed chunks are not enough. [L665] simulates congestion control for expert exchange plus KV on 512 GPUs. [L129] uses separate networks. [L669] addresses network card queues.
- **Exact gap:** In our searches, no real multi-node measurement runs expert exchange, KV transfer and expert weight moves on the same network cards with small chunks, priorities and a separate submission thread.
- **Research question:** Can deadline-aware pacing keep p99 decode step time within 5% of isolated runs where chunks up to 4 MiB, strict network priorities and off-thread submission cannot? "No" means those three already stay within 5%.
- **Cheapest decisive test:** Two nodes, an expert-exchange loop and background copies at several chunk sizes, with and without priorities.
- **Simple rivals:** Dedicated network cards for expert exchange.
- **Scale risk:** Results depend on the network. Users may not control Slingshot traffic classes.
- **Compute:** Two nodes with shared network cards. Access unconfirmed.

## C11'. Does five minutes of measurement beat a layout planner across nodes?

- **Lens:** L-16, L-18.
- **Existing work:** [L363] tests four planners on one flat node. [L370] checks its top picks on one node. [L367] models networks and reports accuracy on 16 GPUs. [L233] shows in simulation that the best layout can flip with topology. [L640] calibrates on a small deployment and predicts a larger one.
- **Exact gap:** In our searches, no shared test on real GPUs measures the regret of several planners against a short calibration on a network that is not flat.
- **Research question:** On eight or more GPUs over two or more nodes and at least 50 layout and serving settings, can a five-minute calibration reach at most 5% regret on its top pick, compared with published planners, at equal latency targets? "No" means a planner also reaches 5% regret and beats the calibration by over 5 percentage points in goodput or in meeting targets.
- **Cheapest decisive test:** Retrospective scoring on published sweeps, then two nodes.
- **Simple rivals:** Bayesian search over real runs.
- **Scale risk:** Planner versions change quickly.
- **Compute:** Likely above the DeltaAI balance. Needs an allocation.

# Part 2. First review outcomes

Attack order: 1 novelty, 2 adjacent work, 3 combination, 4 simplicity, 5 scale, 6 oracle, 7 correctness, 8 feasibility, 9 relevance, 10 scoop risk. Full evidence is in [pass1/](pass1/), with the lead's corrections in [lead-checks.md](pass1/lead-checks.md).

| Card | Verdict | What decided it |
|---|---|---|
| C01 | Narrowed to C01' | [L87]'s rule already picks the right layout in the best known case |
| C02 | Narrowed to C02' | [L625] and [L620] cover neighboring questions |
| C03 | Narrowed to C03' | What-if replay exists for training, and [L588] is a stronger simple rival |
| C04 | Narrowed to C04' | [L351] and [L646] cover steady speed differences and barriers |
| C05 | Rejected | [L109] does this for hybrid models, up to 1.78 times cheaper |
| C06 | Narrowed to C06' | Sweeps exist in [L341] and [L621] |
| C07 | Rejected | An idle rank holds experts its peers need [L636]. Partial idling costs at most 1.45% at two requests per rank |
| C08 | Narrowed, not advanced | An engine already gates by predicted gain [L648]. Only a 3% gain on drifting multi-node traffic is left |
| C09 | Narrowed to C09' | [L431] answers it for NVLink |
| C10 | Rejected | Perfect route knowledge saves at most about 5% of busiest-rank expert reads, and under 3% end to end |
| C11 | Narrowed to C11' | Four GPUs allow too few layouts |
| C12 | Narrowed, not advanced | [L647] and [L392] both use two holders. Only groups wider than 16 are left |
| C13 | Rejected | [L341] already compares these on the repaired engine. [L641], [L642] and [L643] fixed speculation |
| C14 | Rejected | Restarts cost under 0.01% at published failure rates, so width follows throughput |
| C15 | Narrowed, not advanced | Fixed 8-bit KV matches TP2's KV room. Worth reopening only if C01' finds a gap |
| C16 | Rejected as posed | [L664] answers it with a model, up to 1.82 times. No physical test against tuned wide EP, and no path to the hardware |
| C17 | Narrowed, not advanced | [L627] already schedules mixed widths. A third width needs seven or more GPUs |
| C18 | Rejected | Weight pulls match token exchange only above 12,288 tokens per GPU per step. [L220] shows the same limit |

# Part 3. Original cards

18 cards drawn from 71 open gaps in `gaps/`. Every gap's outcome, including the ones that did not become cards, is in [inventory.md](inventory.md). No card has been tested. Thresholds are heuristics set before any run.

Shared compute facts, not repeated in each card:

- **Available, balance unconfirmed:** NCSA DeltaAI. One node has four GH200 superchips, each with 96 GB of HBM3 and six NVLinks to every other GPU, with no switch [L616]. About 36 GPU-hours remained on 2026-12-07, which is 9 node-hours. Next step: check the balance.
- **Local:** Apple M5, 16 GiB. Good for trace replay and simulation. It says nothing about CUDA kernels or links.
- **Not confirmed:** any 8-GPU switched NVLink node, any multi-node RDMA cluster, any NVL72 rack.

## C01. Is tensor parallelism winning on memory or on speed?

- **Lens:** L-23, L-21, L-05. From gaps H2, C1 (class C), D2.
- **Existing mechanism:** At equal GPU count, a team runs independent replicas or splits one model across the GPUs.
- **Problem:** Splitting changes three things at once. It stops storing extra copies of the weights, so the total KV room grows. It merges several small KV pools into one, so less room is stranded. It also changes step time. Papers credit one of these without holding the others fixed.
- **Why now:** Long reasoning outputs fill the KV cache, and FP8 and FP4 weights shrink the first effect.
- **Existing work:** [L88] reports 857 s for eight replicas, 686 s for TP8 and 484 s for four TP2 groups (32B, eight H200s) and says the benefit "arises primarily from released KV capacity", inferred from where the curve bends. [L87] gives a rule for the crossover. [L341] compares on two desktop machines with no KV pressure. [L75] is a simulator.
- **Exact gap:** We found no real-GPU study that caps KV room to separate extra room, pooling and step time.
- **Research question:** Can a three-way split of the TP advantage (extra room, pooling, step time) predict the winning layout under a given memory pressure better than the published crossover rule, at equal GPUs and the same latency target? "No" means the rule already picks the same layouts, or the three parts do not add up to the measured gap within noise.
- **Hypothesis:** With total KV tokens equalized, most of the TP lead disappears at high memory pressure, and the remainder is mostly pooling, not step time.
- **Cheapest decisive test:** One four-GPU node, a model that fits one GPU. Compare four replicas, two TP2 groups and TP4, first uncapped, then with total KV blocks capped to the replica total, then with ideal routing across replicas. Log preemptions.
- **Biggest novelty threat:** [L88], [L87], or an engine blog that already ran the cap.
- **Scale risk:** Four GPUs may not show the TP8 collective cost.
- **Compute:** Runnable on DeltaAI if the balance holds. Ideal: one eight-GPU H200 node. Estimate: 10 to 20 GPU-hours to screen (assumes about 30 runs of 5 minutes on four GPUs).

## C02. Does switching layouts at run time ever beat the best fixed layout on real traffic?

- **Lens:** L-15, L-10, L-04. From gaps L5, A6, B3, J4.
- **Existing mechanism:** Engines can now change TP, EP or replica layout while serving.
- **Problem:** Each change costs a pause and preparation time. FastEEP has zero-output windows of 4.2 and 7.3 s [L1]. Moebius says 13 to 20 s rebuilds would make naive switching a net loss on its 375 s synthetic trace [L3]. How long real traffic phases last is not compared with these costs.
- **Why now:** Published switch costs now range from about zero [L379] through 0.2 to 0.4 s [L3] to seconds [L1].
- **Existing work:** [L3], [L1], [L379], [L381], [L14] use hand-set thresholds or fixed epochs.
- **Exact gap:** We found no hindsight bound on public traces that charges measured pause plus preparation time.
- **Research question:** Can online layout switching raise the share of requests meeting their latency target by at least 10% over the best fixed layout on public multi-hour traces, after charging measured switch costs? "No" means perfect hindsight itself gains under 5%.
- **Hypothesis:** Hindsight gain is real for switches under a second and gone for switches over about five seconds.
- **Cheapest decisive test:** Trace replay on a laptop: compute the hindsight bound as a function of switch cost, using published step times.
- **Biggest novelty threat:** Autoscaling or reconfiguration papers with a dwell-time analysis.
- **Scale risk:** Fleet averaging may flatten bursts, so one instance shows more variation than a cluster.
- **Compute:** Bound runnable now on the laptop. Validation: one four-GPU node to measure step times per layout, about 10 GPU-hours. Limit: published step times come from different systems.

## C03. Can a breakdown predict which fix recovers the most scaling loss?

- **Lens:** L-24, L-18, L-23. From gaps H1, G3, C7 (class C).
- **Existing mechanism:** Profilers show time per operation and rank.
- **Problem:** Traces mislead. In [L588] all-reduce looked like the bottleneck while GPUs were waiting for a late rank.
- **Why now:** Several 2026 systems remove one cause each, so fixes exist to test predictions against.
- **Existing work:** [L588] diagnoses many causes on one node, not additively. [L56] bypasses all-reduce. [L87] removes host work. [L520] reports a ratio, not a share. [L593] resolves dependencies across processes.
- **Exact gap:** We found no breakdown checked by whether it predicts the gain from a fix at an unmeasured GPU count.
- **Research question:** Can a cross-rank dependency breakdown predict the best of several fixes at a held-out TP width more accurately than a simple collective timer plus kernel times, on the same outputs? "No" means the simple method picks the same fix with the same error.
- **Hypothesis:** The simple method ranks fixes wrongly when waits are caused by the host or by a late rank.
- **Cheapest decisive test:** TP1, TP2, TP4 on one node with three fixes (pinned host threads, a faster collective path, retuned kernels), applied alone and together.
- **Biggest novelty threat:** [L588], [L593], what-if profilers such as Coz and Daydream.
- **Scale risk:** Four GPUs have few late-rank effects.
- **Compute:** Runnable on DeltaAI for TP1 to TP4. Ideal: eight-GPU switched node. Estimate: 15 to 30 GPU-hours, mostly profiling reruns.

## C04. One slow GPU in a wide expert-parallel group

- **Lens:** L-14, L-10, L-15. From gaps A1, C3 (class C), G2.
- **Existing mechanism:** Elastic EP removes ranks that crash.
- **Problem:** A slowed GPU does not crash, and every other rank waits for it at each layer. [L22] puts such slowdowns out of scope.
- **Why now:** Production EP groups have grown to tens of ranks.
- **Existing work:** [L22], [L24], [L1] handle crashes. [L58] measures waiting for the slowest rank, in fine-tuning only.
- **Exact gap:** We found no measurement of a partial slowdown in EP decode, or a rule for when to eject, shift load away or tolerate.
- **Research question:** Can shifting expert load away from a slow rank recover more goodput than ejecting it or doing nothing, at the same latency target? "No" means a step-time watchdog plus ejection is within 5% in every case.
- **Hypothesis:** Load shifting wins for mild slowdowns, ejection wins for severe ones, and the crossover depends on group width.
- **Cheapest decisive test:** Cap one GPU's power in a small EP group and measure step time against slowdown.
- **Biggest novelty threat:** Straggler work in training and per-GPU speed-aware expert placement [L227].
- **Scale risk:** A four-rank group overstates the capacity lost by ejection.
- **Compute:** Blocked for wide EP. Screening on four GPUs if power or clock caps are allowed, which is unconfirmed on a shared cluster.

## C05. Different layouts for different layer types in hybrid models

- **Lens:** L-21, L-16. From gaps F1, I2, M6.
- **Existing mechanism:** One TP or context-parallel layout for the whole model.
- **Problem:** Hybrid models mix layers with a fixed-size recurrent state and layers with a growing KV cache. The best split may differ by layer type.
- **Why now:** Several 2026 open models use such mixes.
- **Existing work:** [L401] changes attention layout but keeps one degree across layer types. [L195] shards packed state-space parameters. [L487] uses equal TP4 on both sides.
- **Exact gap:** We found no multi-GPU comparison of per-layer-type layouts with one uniform layout.
- **Research question:** Can per-layer-type layouts improve throughput by at least 15% on a hybrid model over the best uniform layout, at equal GPUs and latency target? "No" means uniform is within 5% at every context length.
- **Hypothesis:** Gains appear only at long context, where attention layers want sharded KV and recurrent layers do not.
- **Cheapest decisive test:** Per-layer-type step budget at TP1, TP2, TP4, then a computed upper bound with free layout changes.
- **Biggest novelty threat:** [L401], per-layer auto-parallel planners.
- **Scale risk:** Layout changes between layers add communication.
- **Compute:** Profiling runnable on DeltaAI with a model that fits. Ideal: eight-GPU node.

## C06. Do smaller weights lower the best TP width?

- **Lens:** L-23, L-21. From gaps F2, I3.
- **Existing mechanism:** TP width chosen per model.
- **Problem:** Moving from BF16 to FP8 to FP4 shrinks weight reads, but all-reduce stays 16-bit, so communication takes a larger share.
- **Existing work:** [L166] shows int4 8B fastest at TP2 on H800. [L56] shows all-reduce at 30% of TPOT at TP8 for FP8 8B. [L53] shows compressed all-reduce can hurt on NVLink.
- **Why now:** FP4 checkpoints are common.
- **Exact gap:** We found no sweep of precision and TP width with model, GPU and engine fixed.
- **Research question:** Does lower weight precision move the best TP width down by a full step at equal latency target, compared with predicting it from weight bytes alone? "No" means the simple prediction already gets every width right.
- **Hypothesis:** The width moves, and byte counting predicts it except where small shards use kernels poorly.
- **Cheapest decisive test:** 3 precisions, TP1, TP2, TP4, batch 1 to 64.
- **Biggest novelty threat:** It may be plain arithmetic. Vendor sweeps.
- **Scale risk:** Low.
- **Compute:** Runnable on DeltaAI. Estimate: 8 to 15 GPU-hours. FP4 kernels need Blackwell, so int4 stands in on GH200.

## C07. What idle ranks cost under real arrivals

- **Lens:** L-13, L-18. From gaps G2, C7 (class C).
- **Existing mechanism:** With data-parallel attention and expert parallelism, a rank with no requests still runs a dummy forward pass so the others can finish.
- **Problem:** [L285] reports 27.8 ms for the slowest rank against 2.7 ms idle, plus hangs.
- **Existing work:** Engine issues only. [L220] removes the sync for prefill on NVL72.
- **Why now:** This layout is a common default for large MoE models.
- **Exact gap:** We found no measurement of the GPU time lost to dummy passes under bursty arrivals.
- **Research question:** Can letting idle ranks skip expert exchange recover at least 5% of GPU time under public arrival traces, compared with keeping groups small and routing evenly? "No" means dummy passes take under 2%.
- **Hypothesis:** The loss is large only at low load, where GPUs are idle anyway.
- **Cheapest decisive test:** Replay a trace through a simple queue model and count steps with at least one idle rank.
- **Biggest novelty threat:** Engine fixes in progress.
- **Scale risk:** The waste sits where capacity is spare, so it may not matter.
- **Compute:** Count runnable now. Validation needs a four-GPU EP group.

## C08. When to turn expert balancing off

- **Lens:** L-10, L-22. From gaps L1, B1, C5 (class C), E1.
- **Existing mechanism:** Periodic or per-step expert load balancing.
- **Problem:** Balancing can hurt: 10% lower throughput in [L218], 4.61% in [L216], and on two nodes in [L228], losses of 3 to 6% when placement is slightly stale and 4 to 7% when it is very stale. Fresh placement ties.
- **Existing work:** [L228] models the single-node crossover. [L562] finds only 1.1 to 2.3% from removing co-activation skew.
- **Why now:** Balancing is on by default in several deployments.
- **Exact gap:** We found no online rule tested across nodes that decides when balancing pays.
- **Research question:** Can an online gate beat always-off balancing by at least 3% on drifting traffic without ever losing more than 1%, at equal GPUs? "No" means static placement is within 2% of hindsight.
- **Hypothesis:** The gate avoids losses but adds little over static placement.
- **Cheapest decisive test:** Hindsight bound from published route traces.
- **Biggest novelty threat:** [L228], [L216], [L562], [L211]. Very crowded.
- **Scale risk:** High. The multi-node regime is the claim.
- **Compute:** Blocked: 16 or more GPUs across nodes.

## C09. Expert exchange sharing links with KV and weight transfers

- **Lens:** L-19, L-16, L-13. From gaps C2 (class C), J2.
- **Existing mechanism:** KV transfers and expert moves share links with collectives.
- **Problem:** [L431] measures 2.3 to 4.1 times higher p99 all-reduce time under fixed large chunks.
- **Existing work:** [L431] adds deadline-aware chunking for TP on NVLink. [L129] uses separate networks.
- **Why now:** Disaggregated MoE serving runs all three at once.
- **Exact gap:** We found no measurement for expert exchange across nodes with both transfer types running.
- **Research question:** Can deadline-aware pacing keep p99 decode step time within 5% of isolated runs, compared with small fixed chunks plus network priorities? "No" means small chunks and priorities already do it.
- **Hypothesis:** Small chunks fix links but not copy-engine queues.
- **Cheapest decisive test:** Two GPUs, a collective loop, and a background copy at several chunk sizes.
- **Biggest novelty threat:** [L431]. Earlier record R08 found KV contention mostly answered.
- **Scale risk:** Behavior depends on the network.
- **Compute:** NVLink screening on DeltaAI. The decisive test needs two nodes.

## C10. Choose draft branches by the slowest expert rank

- **Lens:** L-08, L-10. From gaps D1, L6, B5.
- **Existing mechanism:** MoE speculation prunes branches that touch many new experts.
- **Problem:** With experts spread over GPUs, cost follows the busiest rank, not the expert count.
- **Existing work:** [L570] leaves multi-GPU serving to future work. EcoSpec charges added experts. [L171] shows sparse MoE speculation works at batch 1.
- **Why now:** MoE models ship with built-in draft heads.
- **Exact gap:** We found no branch choice that uses which GPU holds each expert.
- **Research question:** Can rank-aware branch choice raise accepted tokens per second by at least 10% over expert-count pruning at equal output distribution? "No" means swapping expert placement does not change the best branch set.
- **Hypothesis:** Gains exist at batch 1 to 4 and average out at larger batches.
- **Cheapest decisive test:** Offline replay of recorded expert routes under two placements.
- **Biggest novelty threat:** [L570] or EcoSpec follow-ups. Next-token routes must be predicted.
- **Scale risk:** Batching may smooth ranks.
- **Compute:** Route recording on one GPU, replay on the laptop, validation on an EP4 group.

## C11. Do layout planners pick the right layout off flat networks?

- **Lens:** L-16, L-18. From gaps A4, B6, L4, J5.
- **Existing mechanism:** Planners predict performance per layout.
- **Problem:** Papers report average error. A team needs the right ranking. [L363] error rises from 2.5% at TP1 to 15.5% at TP2 and it does not model topology.
- **Existing work:** [L370], [L363], [L291], [L367].
- **Why now:** Several planners were released in 2026 and one vendor planner is maintenance-only [L291].
- **Exact gap:** We found no shared ranking test across planners on a non-flat network.
- **Research question:** Can current planners choose a layout within 5% of the best measured one on two network types, compared with a five-minute microbenchmark fit? "No" for the gap means the planners already do.
- **Hypothesis:** The simple fit matches or beats the planners.
- **Cheapest decisive test:** All layouts of four GPUs on one node, then across two nodes.
- **Biggest novelty threat:** [L370] and any planner benchmark.
- **Scale risk:** Few layouts exist at four GPUs, so ranking is easy.
- **Compute:** DeltaAI for one and two nodes. Estimate: 20 to 40 GPU-hours, which may exceed the balance.

## C12. How many ranks should hold a hot prefix?

- **Lens:** L-05, L-10. From gaps L3, G5, B7, E3.
- **Existing mechanism:** Prefix-aware routing.
- **Problem:** With ranks coupled by expert exchange, sending a hot prefix to one rank stalls all. [L392] saw p99 TTFT rise from 24.7 to 41.1 s.
- **Existing work:** [L392] caps each prefix at two ranks and adds a capacity check.
- **Why now:** Agent traffic reuses long prefixes.
- **Exact gap:** We found no model of how the best cap changes with group width, skew and memory pressure.
- **Research question:** Can a model-chosen cap cut p99 TTFT by at least 10% over the fixed cap of two? "No" means two is within 5% everywhere.
- **Hypothesis:** Two is close to best up to 16 ranks and too low beyond.
- **Cheapest decisive test:** Queue simulation with a barrier.
- **Biggest novelty threat:** [L392], and earlier record R09-C5 on routing.
- **Scale risk:** The effect is claimed at widths we cannot run.
- **Compute:** Simulation now. Validation blocked: 16 or more GPUs.

## C13. Has repaired pipeline parallelism changed the TP default?

- **Lens:** L-21, L-19. From gaps I6, L6.
- **Existing mechanism:** TP inside a node, pipeline parallelism across nodes.
- **Problem:** Old comparisons used pipeline engines with host stalls. [L261] reports 1.24 to 3.17 times from fixing them. Draft-token acceptance falls from 45.6% under TP to 8% under pipelines in [L277].
- **Existing work:** [L261], [L250], [L249], [L258].
- **Why now:** The fixes merged recently.
- **Exact gap:** We found no comparison of repaired pipelines with TP across load, network and speculation.
- **Research question:** Can repaired pipeline parallelism beat TP on goodput per GPU at a common latency target on a slow link, with the same engine version? "No" means TP or replicas win at every point.
- **Hypothesis:** Pipelines win across nodes at high load only.
- **Cheapest decisive test:** Same engine, PP2, TP2 and two replicas over NVLink and over the network.
- **Biggest novelty threat:** [L258] and the vLLM pull request itself.
- **Scale risk:** Results age with engine versions.
- **Compute:** DeltaAI, two nodes at most. Estimate: 10 to 20 GPU-hours.

## C14. One wide expert-parallel group or several small ones, counting failures

- **Lens:** L-14, L-20, L-21. From gaps B1, L4, G2.
- **Existing mechanism:** Wide EP for throughput, small groups for safety.
- **Problem:** Wider groups gain efficiency and lose more when a rank fails. [L141] sees throughput peak at EP16 to EP32 on NVL72.
- **Existing work:** [L141], [L22], [L1], [L140].
- **Why now:** Elastic recovery has cut downtime from minutes to seconds.
- **Exact gap:** We found no width choice that counts failure rate and recovery time.
- **Research question:** Does counting failures change the best EP width at a common latency target, compared with choosing on throughput alone? "No" means the same width wins at every published failure rate.
- **Hypothesis:** Failures change the choice only with full restarts, not with elastic recovery.
- **Cheapest decisive test:** Arithmetic with published throughput, failure and recovery numbers.
- **Biggest novelty threat:** It may be a one-line availability formula.
- **Scale risk:** High.
- **Compute:** Arithmetic now. Measurement needs a rack.

## C15. Compress KV only during bursts, and drop TP

- **Lens:** L-05, L-23. From gap D2. Depends on C01.
- **Existing mechanism:** Lower KV precision under pressure [L569].
- **Problem:** If TP wins on memory, compressing the KV cache during bursts might let replicas win without collectives.
- **Existing work:** [L569] on one H200 with an 8B model. [L75] in simulation.
- **Why now:** Live precision changes were published this month.
- **Exact gap:** We found no layout comparison with adaptive KV precision.
- **Research question:** Can replicas with burst-time KV compression match TP2 goodput at equal GPUs, latency target and task accuracy? "No" means fixed precision or TP2 wins throughout.
- **Hypothesis:** Replicas win when bursts are short.
- **Cheapest decisive test:** C01's setup plus fixed 8-bit KV as the simple baseline.
- **Biggest novelty threat:** Fixed low precision may be enough. A plus B.
- **Scale risk:** Low.
- **Compute:** DeltaAI. The adaptive kernel would need porting.

## C16. Splitting attention and experts across different chips

- **Lens:** L-06, L-16, L-20. From gap M1.
- **Existing mechanism:** Attention on some devices, experts on others.
- **Problem:** On identical NVL72 GPUs the gain is at most 1.17 times [L141]. Different chips could change that.
- **Existing work:** [L133] reports a cost gain with mixed GPUs. [L141] models an ideal mixed case.
- **Why now:** Vendors are pairing GPUs with SRAM-heavy chips.
- **Exact gap:** We found no measured cost per token for mixed hardware against tuned wide EP.
- **Research question:** Can a mixed-chip split lower cost per token by at least 1.3 times against tuned wide EP at equal latency target? "No" means the advantage falls below that once link time and idle chips are charged.
- **Hypothesis:** It wins only at strict latency targets.
- **Cheapest decisive test:** Extend the published model with two memory systems.
- **Biggest novelty threat:** Vendor results and [L133].
- **Scale risk:** High.
- **Compute:** Model now. Hardware not accessible.

## C17. A fleet with mixed TP widths

- **Lens:** L-04, L-21, L-20. From gap J1.
- **Existing mechanism:** Every replica uses the same TP width.
- **Problem:** Extra GPUs per request give shrinking returns, and requests vary in length and urgency.
- **Existing work:** [L41] proves unequal shares win for such jobs. SmartFill generalizes the curve. Neither models KV memory or discrete widths.
- **Why now:** Reasoning outputs are heavy-tailed.
- **Exact gap:** We found no test of scheduling theory's unequal shares on LLM serving with KV limits.
- **Research question:** Can mixed-width allocation cut mean slowdown by at least 15% over a tuned two-pool split at equal GPUs, with output length unknown? "No" means two pools are within 5%.
- **Hypothesis:** Two pools capture most of it.
- **Cheapest decisive test:** Simulation with measured TP curves and a perfect-length oracle.
- **Biggest novelty threat:** Mixed-pool serving papers.
- **Scale risk:** Low.
- **Compute:** Simulation now, then DeltaAI for TP1 to TP4 curves.

## C18. Fetch expert weights instead of exchanging tokens during decode

- **Lens:** L-22, L-19. From gaps I5, F3.
- **Existing mechanism:** For prefill on NVL72, GPUs pull remote expert weights and skip the expert exchange [L220].
- **Problem:** Decode batches are small, so moving weights may cost more than moving tokens.
- **Existing work:** [L220] tests prefill only.
- **Why now:** Rack-scale links make remote reads fast.
- **Exact gap:** We found no decode measurement.
- **Research question:** Can remote weight pulls lower decode step time against tuned expert exchange at any realistic batch? "No" means bytes moved per step already rule it out.
- **Hypothesis:** It loses for decode except at very large batches.
- **Cheapest decisive test:** Byte arithmetic.
- **Biggest novelty threat:** The arithmetic may settle it.
- **Scale risk:** Only NVL72 matters.
- **Compute:** Arithmetic now. Hardware not accessible.
