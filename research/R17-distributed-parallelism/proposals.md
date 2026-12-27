# R17 proposals

Full plans for the three surviving cards. Nothing here has been run. Every threshold is a heuristic set in advance. "(calc)" marks our own arithmetic. Source ids resolve in [ledger.tsv](ledger.tsv).

| Rating | C02''' Switching bound | C01''' Separate KV pools | C11''' Cross-node measurement |
|---|---|---|---|
| Novelty confidence | Medium | Medium | Medium |
| Evidence the problem is real | Medium | Medium | Medium for errors, low for wrong picks |
| Potential impact | Medium to high | Low to medium | Medium |
| Technical depth | High | Medium | Medium |
| Feasibility | Medium to high. Starts on a laptop | Medium. Migration takes engine work | Low without new compute |
| Reproducibility | High. Public trace and a checkable proof | Medium | Low. Planners change monthly |
| Fit for a master's | High | Medium. A strong chapter, thin alone | Low to medium |
| Risk of being overtaken | Medium | Medium to high | High |

Ratings are judgments, not scores to add up. Research merit ignores who owns which hardware. Feasibility does not.

---

# C02'''. How much could any layout-switching policy win on hours of real traffic?

**In plain English.** The same GPUs can run one model as one fast group or as several separate copies. The fast group suits light load, the copies suit heavy load. At least six 2026 systems switch between the two while serving. Each shows a win on short or made-up traffic. Nobody can say what the best possible switcher would win on real traffic, so nobody knows whether to bother.

**Question.** On contiguous public traffic and a fixed set of GPUs, can any switching policy raise the share of requests that meet both TTFT and TPOT targets by at least 5 percentage points over the best simple rival, after paying for its pauses?

**Why it matters.** If the most anyone could win is small for a given fleet size, operators can skip the feature and researchers can stop building switchers for that case. If it is large, the bound becomes the target to build toward.

**Evidence the problem exists.**
- Switching costs are now low enough to matter: 0.2 to 0.4 s to change layout in place [L3].
- On 8 GPUs, switching added 18.9% goodput over the same scheduler with fixed widths [L723]. With slow switching, goodput fell to zero.
- Switching with full knowledge beat fixed layouts by 23 to 29% over ten minutes [L380].
- ATP never changes a layout, only routes among fixed ones, and beats a tuned fixed setup 1.82 times on average [L627]. So part of what switching wins may be available without it.

**Closest work and what is left.**

| Work | What it has | What it lacks |
|---|---|---|
| [L380] | A full-knowledge comparison | Hours of traffic, a proven bound |
| [L680] | A provable bound for switching policies | LLM traces, latency targets, resident KV (read in abstract only) |
| [L627] | States the full-knowledge problem with latency and KV limits, and calls it NP-hard | A bound on requests served in time. It does not switch layouts |
| [L625] | Costed hindsight placement on public traces | Layout changes within one model, per-request targets |
| [L722] | A simulator on two public traces, about 15% over the best fixed shape | Proof, latency targets, a mixed rival |

Left: a proven, pause-aware bound on requests served in time, over hours of public traffic, against strong simple rivals. We found no source that has it.

**Hypothesis.** The bound is above 5 points for one to a few groups of GPUs near the load where layouts cross, and below it once the fleet is large enough to dedicate groups to each layout.

**Contribution.** A bound with a proof that every legal schedule fits inside it, a measure of how loose it is, and a map of where switching can pay by fleet size, load, targets and pause length.

**When it should succeed or fail.** It should succeed where load is near the crossover and swings slowly compared with the pause. It fails where the bound is loose, or where the best rival already serves over 95% of requests in time, since 5 points are then impossible.

**Strongest rivals.** The best fixed mix, such as one TP2 group and two single-GPU replicas. The same mix with ATP-style routing by prompt length and stage. A tuned threshold policy with a cooldown. One spare group as extra capacity.

**Variables.** Change: arrival rate scale, TTFT and TPOT targets, pause length (0, 0.015, 0.3, 5, 60 s), fleet size (1, 4 and 16 groups of four GPUs), model step-time table. Measure: share of requests meeting both targets, bound minus best rival, slack on fixed layouts, number of switches.

**How the bound works.**
1. A request that meets its targets has its first token by arrival + TTFT target, and its last by that time + TPOT target x (output tokens - 1). Requiring only these two deadlines can admit more schedules, never fewer.
2. Each request needs its real prefill and decode work, after arrival, and holds at least its unavoidable KV.
3. Service rates come from an upper envelope of measured mixed batches, not an average.
4. Each switch costs the shortest measured pause, charged only to the GPUs that switch.
5. Any time rounding favors the schedule.
6. Report a proven optimum or a solver's proven upper bound. A good solution from a solver that ran out of time is not a bound.

The result holds for the declared engine, layouts and measured rates. It is not a law about all hardware.

**Traps to avoid.** Taking the best fixed layout in each window is not a bound. A request can finish its prefill in one layout and its decode in another when neither alone would serve it in time. The gain from a better scheduler can also be mistaken for a gain from switching, so fixed layouts get the same bound and the same full knowledge.

**Models, workloads, software, hardware.** One dense model that fits one GPU, such as Qwen3-32B in BF16. Contiguous hours from the one-year public trace [L695][L683], with a second public trace as a check. That trace records requests after routing, so its start times stand in for arrivals. A mixed-integer or linear solver, an event replay, and vLLM or SGLang for step times.

**Smallest setup that keeps the effect.** Two GPUs: TP2 against two replicas. It loses mixed fleets, so four GPUs are better.

**Cheapest test that could end it.** Laptop, about one month of work. Compute the bound for each fixed layout on one hour of traffic. Compare it with exact answers on tiny cases and with a replay of the same layout.

| Result | Condition | Action |
|---|---|---|
| Continue | Slack of 2 points or less in at least 80% of cells where the best rival serves 20 to 95% in time | Build the full map |
| Tighten | Between | At most two more weeks |
| Stop | 3 points or more in over half of those cells after tightening | Move to C01''' |
| Invalid | The bound is ever below an exact optimum | Fix the proof before anything else |

**Success and failure of the study.** "No" for a fleet size: the bound is under 5 points above the best rival in every cell. "Yes": a real schedule found with hindsight is at least 5 points above in some cell. "Undecided": the bound clears 5 points and no schedule does. Report all three.

**What a negative result teaches.** At that fleet size, a fixed mix with good routing is enough, and faster switching cannot change that.

**What would be publishable.** The map plus the proof and an open simulator. A tight "no" at fleet scale against several published switchers is the stronger paper. A lone bound above 5 points is not one.

**Compute.** Ready for the first test. Then about 7 to 10 GPU-hours on one four-GPU node for step times and pauses. DeltaAI fits, but its balance is unconfirmed.

---

# C01'''. How much do separate KV pools cost, and how much does moving requests recover?

**In plain English.** Four copies of a model have four separate pools of KV memory. One copy can be full while another has space nobody can use. One big tensor-parallel group has a single pool. Moving running requests between copies might recover the lost space without splitting the model.

**Question.** On four GPUs with a dense model and long outputs, at equal KV room and with routing that sees free KV, how much goodput do replicas lose because their pools are separate, and how much does migration recover?

**Why it matters.** The fixes are different products. If separate pools are the problem, migration fixes it. If they are not, the case for tensor parallelism rests on something else and migration is not worth the engine work.

**More memory, or more speed?** This card separates the two. TP4 at natural room has 3.76 times the KV room of four replicas for a 32B model on 96 GB GPUs (calc), because it stores the weights once. Capping it to equal room removes the memory advantage. What remains mixes speed, batching and pooling, and the replay isolates only pooling.

**Evidence the problem exists.**
- Load-aware dispatch left 7.9% of cluster memory stranded in a busy period, and migration cut that to 0.7% [L7]. That is memory, not goodput.
- At 13 requests per second on a 14B model, turning migration on cut P99 TTFT from 18.05 to 5.23 s [L710].
- Production traces show uneven load across instances [L695].
- Against it: better routing alone won only 3.9% goodput in one production replay [L392].

**Closest work and what is left.** [L710] measures migration at natural KV room, by tail latency. [L88] credits TP's lead to KV room without a control. [L684] adds room without TP. [L579] gives a formula that ties goodput to batch size and step time. We found no source that measures what separate pools cost at equal room, or how much migration recovers.

**Hypothesis.** The cost is under 5% for requests up to 8k tokens and above it near 16k, where each replica holds about four requests. Migration recovers most of it.

**Contribution.** A controlled measurement, and a rule based on requests per replica for when migration is worth having.

**When it should succeed or fail.** Stranded room is at most 2.2% with 2k-token requests, 8.8% at 8k and 17.7% at 16k (calc, equal-sized requests). So only long outputs can show it. Fresh routing may remove it. Goodput can react more or less than memory does.

**Strongest rivals.** Routing by free KV blocks. Routing by predicted finish time. One shared waiting queue. All come before migration.

**Variables.** Change: layout, KV room (natural or capped), routing, migration (none, free, real), output length, load, TPOT target. Measure: highest load with 90% of requests in time, preemptions, stranded KV, migrations and their cost.

**Method.** Four arms on real GPUs: four replicas, four replicas with migration, TP4 capped, TP4 natural. Independent engines, not the engine's own data-parallel mode. Same scheduler limits, graph sizes and preemption mode in every arm. Same arrivals in every arm, so differences are paired. A replay adds two arms no engine can run: free migration, and one shared pool at replica speeds. Free migration still cannot fit a request larger than one replica, so the two differ.

**Models, workloads, software, hardware.** Qwen3-32B in BF16, whose 8 KV heads divide by 4. Public trace lengths plus a fixed output-length sweep. One node with four 96 GB GPUs.

**Smallest setup that keeps the effect.** Two GPUs, two replicas against TP2, 7.5 GPU-hours for 3 arms (calc). Stranding is smaller with two pools, so a "no" there does not cover four.

**Cheapest test that could end it.** Laptop replay on the same hour used for C02'''.

| Result | Condition | Action |
|---|---|---|
| Continue | One shared pool adds 5% goodput or more over fresh routing in at least two neighboring cells below overload | Run the node test |
| Stop | Under 5% in every cell | Report it as a short note |
| Narrow | Only one isolated cell | Test that output length alone |

**Success and failure of the study.** Migration is worth it if it recovers at least half of a cost of 5% or more, with a confidence interval above zero. Say "within 5% of TP" only if the whole interval is within 5%. If repeats vary by more than 5%, add repeats before concluding. One study saw repeats differ by 25 to 63% at high load [L686].

**What a negative result teaches.** Fresh routing is enough, and moving running requests for goodput is not worth the complexity at these lengths.

**What would be publishable.** Alone, a workshop paper or a thesis chapter. With C02''', it explains why the simple rivals do well or badly.

**Compute.** First test ready. Node test: 4 arms x 5 loads x 3 repeats x 5 minutes x 4 GPUs = 20 GPU-hours (calc), plus setup, so plan 25 to 30. The largest unknown is engine work. vLLM has only a proposal for moving running requests [L711]. Rebuilding KV on the target is the stand-in, at 0.1 to 0.25 s per move in one report [L720], and it understates what fast KV transfer could do.

---

# C11'''. What does one cross-node measurement add to choosing a layout?

**In plain English.** Before renting a cluster, you want to know which way of splitting a model will be fastest. Short tests on one machine predict this well inside that machine. Once the split crosses machines, network code behaves differently. One extra test over the network might fix the prediction, or simply trying the planner's top choice might be as good.

**Question.** When TP or expert parallelism spans nodes, (a) does one-node calibration pick a layout within 5% of the best measured goodput, and (b) does adding one calibrated cross-node measurement lose less goodput than a planner shortlist given the same GPU-hours?

**Why it matters.** Trying every layout on many nodes is expensive, and a shortlist step was already proposed for one production planner [L718].

**Evidence the problem exists.** One planner assumed 2.7 microseconds for a collective that took 48 to 50 in serving [L698]. A buffer setting explains 2.0 of 9.3 ms of one cross-node penalty, so part of the cause can be a setting, not the network [L716]. These are prediction errors. We found no source showing they change the winning layout, and one public two-node pair differs by only 4.95% in throughput [L715].

**Closest work and what is left.** [L686] ranks layouts inside one node and for pipelines over two. [L717] chose the best training setup in three sweeps from one-node tests. [L727] shows calibration rescuing a planner on one node. We found no goodput comparison of layout choices where TP or expert parallelism itself crosses nodes.

**Hypothesis.** One-node calibration fails mainly when it assumes the wrong collective code path, and one cross-node measurement fixes most of that.

**Contribution.** How much goodput each selection method loses, and which modelling error causes the wrong picks.

**When it should succeed or fail.** Relevant on eight-GPU servers joined by InfiniBand or RoCE, and on Slingshot. Fading where 72 GPUs share one fast domain. It fails if most layouts are within 5% of each other.

**Strongest rivals.** A planner shortlist with check runs and a rule for what to do if the first pick is bad. "Avoid splitting across nodes when you can." Measuring everything when there are few choices.

**Variables.** Change: model, layout, load, prompt length, network path, calibration budget. Measure: goodput lost against the best measured layout, GPU-hours spent, share of choices where it matters. Average error and rank correlation are secondary.

**Models, workloads, software, hardware.** One dense and one MoE model. AIConfigurator and InferaSim as planners. Ideally two to four eight-GPU nodes over InfiniBand. Two DeltaAI nodes would work, but Slingshot does not support DeepEP across nodes [L231], so the expert path there is not the common production one.

**Smallest setup that keeps the effect.** Two nodes with two GPUs each: TP4 across nodes against two TP2 groups. One node cannot show it.

**Cheapest test that could end it.** Laptop check on public rows [L725], only where one-node and multi-node rows share hardware, engine and workload. Those rows mix in prefill and decode separation, so this can show that wrong picks are plausible. It cannot prove the claim.

| Result | Condition | Action |
|---|---|---|
| Continue | One-node predictions pick a layout more than 5% below the best in at least three setups | Ask for multi-node access |
| Stop | Layouts are within 5% in over 80% of setups, or the shortlist is always within 5% | Drop it |
| Unclear | Too few matched rows | Keep it blocked |

**Success and failure of the study.** Report (a) and (b) separately. (a) holds if the pick is within 5% in at least 80% of held-out choices. (b) holds if the extra measurement cuts the median loss by at least 2 points against the shortlist at equal GPU-hours.

**What a negative result teaches.** Teams can plan multi-node layouts from one node, or a shortlist is all they need.

**What would be publishable.** An open set of matched one-node and multi-node measurements would be useful by itself.

**Compute.** Blocked. 50 settings x 5 minutes x 8 GPUs = 33 GPU-hours for one pass and 100 for three (calc), before setup and calibration. A small screen is 6 GPU-hours, or 12 if whole nodes are billed. Next step: ask for more DeltaAI time only if the laptop check says continue.
