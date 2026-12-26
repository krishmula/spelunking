# What comparisons actually establish

The independent [cross-paper comparison](frontier/cross.md) covers mechanism interactions, attribution, negative results and alternate explanations. Below are the decisions after comparing full texts, code and reviews. Numbers are authors' reports. They have no common denominator.

|Apparent disagreement|Why both observations can hold|Decision|
|---|---|---|
|Split versus mix. DistServe [L4] improves goodput, Yang et al. [L8] favor replication for short chat.|DistServe searches placements and parallelism. Yang fixes four A100s, a model fitting one GPU, disables graphs and custom all-reduce and fixes the split. The opportunity cost is three more independent replicas.|Match device budget, transport, graph settings and tuning effort. Include the best integer phase ratio and replicas before spatial sharing.|
|DuetServe [L307] App B Table 3, Azure-Conv at 24 requests/s|Against Dynamo, 74.6% to 93.5% reported GPU use and 5.69 to 8.02 requests/s coincide with a rise in mean gap from 23.1 to 104.7 ms. Both fall short of offered load.|Neither steady-state capacity nor joint attainment follows. A stronger contract can reverse the apparent winner.|
|FlowPrefill [L5] versus simpler chunking [L3]|Short urgent requests benefit from extra interruption points. With a single target Fig 14 reports matched throughput. Interruptibility depends on the longest operation.|Select by urgency distribution and available preemption boundaries, not maximum throughput ratio.|
|Faster storage versus higher cache reuse [L9]|A late read that gets discarded and a timely read evicted before use both hurt hit metrics. Only one is directly cured by stopping slow reads.|Reconstruct the lifetime. More writes and worse streaming tails can accompany TTFT gains.|
|Admission helps even when hardware is busy [L10][L801]|Growing live KV destabilizes homogeneous service. Bursts can also evict reusable session state. Mixing can desynchronize the first mechanism while active-session admission protects the second.|Track state growth, prefix reuse and external waiting separately. Remedies are not interchangeable.|
|Graph replay helps [L128], but host work still matters [L30][L31]|A replay avoids submissions inside the graph. Token preparation and coordination across replays remain. A missing host launch inside an intact graph cannot explain a stall.|Establish the dependency before attributing any time to the CPU.|
|Split-K and work partitioning [L915][L50][L902]|A more balanced tile schedule can still lose to a different instruction path. A change in utilization at a shape boundary need not reduce elapsed time.|Keep path identity, exact shapes, traffic and time. Separate a local defect from a scheduling loss.|
|More overlap versus slower decode [L241][L27][L906]|Smaller pieces can harm matrix efficiency. Reducing earlier can expose host writes. A lower median can coincide with a longer tail.|Measure rank arrival skew and critical completion. Charge changed communication and donor slowdown.|
|Consolidation versus isolation [L303][L314][L141]|Capacity can be lent even when bandwidth cannot. Edro Fig 11 reports background throughput at 0.62 times its compute-only comparator under a 5% foreground slowdown allowance and 2.41 times at 10% in one mixed setting.|The value of control depends on allowed interference and its sensing cost. Test both sides of a threshold.|

## Independent gap searches A through M

|Question|Finding and disposition|
|---|---|
|A Author gaps|[Limitations](limitations.tsv) separates named future work from extrapolation. Sarathi's dynamic budget is addressed by SLOWeave and VelServe. DistServe fault propagation now faces LUMEN and Tarragon. Neither implies transparent universal recovery.|
|B Scale|A shared source serving one receiver cannot exhibit cross-receiver blocking. Adding a second changes the dependency graph. The RFC already does this [L901]. In contrast, more identical replicas without a shared bottleneck change little.|
|C Hidden assumptions|SPEAR assumes a monotone estimate [L910]. SLOWeave suggests imposing it [L6]. Accurate prediction, conservatism and correct ranking are separate properties. C1.|
|D Interactions|Stacking effects [L142] already show draft width changing low-bit economics. A continuous batching check weakens the effect. A new pair of techniques without a new constraint has low merit.|
|E Contradictions|See matching controls above. Differences in objectives can dominate apparent hardware disagreements.|
|F Generalization|Replay using only token counts can change expert routing [L521]. Reasoning length changes the relationship between goodput and task success [L516].|
|G Production|[Engine evidence](frontier/prod.md) distinguishes code, RFC and incident. Actual examples include accuracy regression [L244], missed overlap [L243] and separately retained graph memory [L338]. These explain possible costs. They do not prove why a vendor declined a technique.|
|H Measurement|[L518] reports a large apparent difference removed by matching defaults. [L417] revised busy time after accounting for replay. Check the generator and request denominator before building a scheduler.|
|I Technology|New split paths [L52] invalidate historical kernel assumptions. Faster GPU execution can move work onto a host critical path, but graphs also remove those edges.|
|J Adjacent fields|Breakwater credits [L602], Eddies [L613], Caladan [L606] and Homa [L614] provide admission, flexible ordering, isolation and receiver coordination. Token order, shared prefix ownership and non-preemptible work limit transfer.|
|K Limits|The ideal device bound and fixed-dependency bound in the linked analyses answer different questions. The former cannot determine idle duration, the latter cannot predict rebatching.|
|L Negative regimes|Single-target preemption, one-destination pinning, short sparse kernels, tight bandwidth policing and saturated queues all have explicit negative controls above or in [cross-paper comparison](frontier/cross.md).|
|M Revival|See [landscape](landscape.md). A new memory mapping primitive or CPU instruction path is evidence to revisit an assumption. A publication lull alone is weak evidence.|

## What kind of gap remains?

**Evidence.** In these studies, packet timing, physical ownership, admission decisions and client-visible deadlines usually live in different records. One cannot reconstruct all four from a trace of calls. **Understanding.** We lack a transferable estimate of when conservative timing tables change completed work. **Capability.** Selectable reservation timing exists [L908]. That does not establish universal safe revocation in an arbitrary transport. **Mechanism.** Exact table lookup, phase switching and per-peer pin limits already have direct alternatives. **Measurement.** Cost the decisions lost by smoothing before changing control. **Hardware and software co-design.** New split and synchronization paths need comparisons at unchanged workload, co-runner interference and power. The sampled literature offers many scheduling variants and fewer matched cross-engine comparisons with physical ownership events. The latter is an observation about this sample.

Repeated evaluation boundaries include replayed lengths with synthetic arrivals [L2][L3][L4], single-platform controls [L7][L8], simulator-dependent scale conclusions [L301][L206], and short windows or forced lengths [L8][L9]. Full configurations and independent concerns are indexed in the [matrix](matrix.tsv). No inference of missing experiments was made from a missing abstract field.
