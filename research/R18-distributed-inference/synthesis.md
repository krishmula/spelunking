# What changes the layout decision?

Read [matched comparisons](frontier/comparisons.md) for the per-paper tables, denominator checks, switching arithmetic and clock model. This second synthesis puts those findings beside scheduling, recovery and production evidence. Numbers are reports from the named papers unless marked derived.

|Apparent contradiction|Decisive condition|What a new study would have to establish|
|---|---|---|
|Prefill CP scales almost linearly yet decode slows [L208]. TKNP reports up to 2.06× DP throughput [L209].|CP sends partial results or queries. TKNP keeps attention request-local and moves current activations. A queue can hide worse active latency.|Separate cold TTFT, warm TTFT, isolated step time, loaded TPOT and completed requests. A 128k prompt, batch 1 is not a fleet.|
|More hits but worse service [L40][L247].|EvoDP Table 4 run 1 shows SMG at 70.9% hits and 4.85 requests/s meeting 4 s TTFT versus EvoDP at 64.2% and 5.38. The token policy actually had better p99 TTFT that run. Cache affinity can block free ranks or wait for a slow tier.|Price the lost suffix at its history depth, include preallocation and fetch time, compare full request distributions. A hit count alone cannot establish C1.|
|Fast communication microbenchmarks can pick the wrong runtime [L345]. Compression moves from 2.08× to 0.56× [L301].|Progress may be deferred until useful work exists. On fast links arithmetic and synchronization can cost more than the avoided bytes. Hardware and degree varied jointly.|Replay the actual dependent operation sequence, record algorithm and fallback at each shape [L331][L337], include accuracy and message-size distribution.|
|A new layout admits more, yet fewer requests finish on time [L103][L129].|Native admission and graph padding change demand. ReMP gains 7% throughput in one case while mean TTFT rises 73.1%.|Cap logical KV, match runnable work, then release limits separately. Charge preemption to original arrivals.|
|Migrating a plan takes seconds but reported pauses are milliseconds [L133][L101].|Preparation may overlap work. Its memory reservations and network traffic can still delay other tenants.|Measure both exposed pause and time until the next change is safe. Include canceled switches, both directions and steady-state opportunity cost.|
|EP recovery is subsecond, seconds, or tens of seconds [L60][L1][L4].|EPIC measures exposed decode stall ending at EP8. EEP measures rank repair and later rejoin. LUMEN waits for a fleet TTFT window to return. Different failures, models and timescales.|Align fault instant, residual capacity, restart path and original request IDs. Do not divide the three times to rank systems.|
|Balancing improves isolated work much more than decode [L213][L222][L239].|Head imbalance, expert skew, MTP acceptance and prefill are distinct. A forced uniform route can change the function.|Replay real routes, measure busiest rank rather than average tokens, and repeat with live end-task quality.|
|Splitting modalities helps, but the reported gains differ [L224][L238].|An extra NPU changes capacity. Equal device count still permits different TP sizes.|Match encoder, image distribution, total devices and downstream objectives.|

## What is known about loss fractions?

- [L129] includes a TP32 prefill-heavy case above 70% all-reduce time. A rank can enter early and wait inside that call. This is a region of the timeline, not the recoverable network fraction.
- [L315] Fig 15 reports exposed communication cuts of 64.4% prefill and 50.1% decode, translating into layer reductions of 38.9% and 15.2%. [L320] models 36–65% synchronization for one unreplicated case. These cannot be added to each other or to [L129].
- [L41] single-node PP shows 19.4/32.6% token-rate gains over vLLM but 4.0–14.2% over a tuned comparison. Its coordinated changes do not isolate one bubble class. [L213] Fig 11 isolates assignment, unlike the larger full-method speedup.
- **No portable four-way percentage is justified.** For each completed token, split rank intervals by input unavailability, active local work, visible transfer after peers are ready, and idle with no eligible work. Trace dependencies back to a late producer before labeling synchronization. A pipeline bubble can be caused by imbalance or a message. Keep a disjoint time partition and a separate causal analysis. Estimate interactions with counterfactual replacement in both orders. Report an unassigned interval when clocks or counters cannot separate causes.

## Evidence density and transfer

|Question type|Crowded evidence|Thinner intersection in these sources|Why the distinction matters|
|---|---|---|---|
|Published evidence|Phase separation, CP, TP planning, active request migration|Same arrival record with matched logical capacity, backend, deadline and topology over several widths|Could change whether to buy devices or adjust admission. [L129][L43] already cover parts.|
|Understanding|Mean rate, maximum admitted length, links and batches|Which apparent resource win remains after queue and kernel changes?|Without a sign change, a simpler cost model may suffice.|
|System capability|Elastic groups and hot replicas|Keeping deadlines for original requests across membership changes|Coverage repair can leave a long queue [L1][L75]. Spare capacity can eliminate the need for new placement.|
|Mechanism|Adaptive plans, rebalance, shadow experts|Source selection when repair and normal routing compete under a fixed slot budget|Only research-worthy if host-based overlapped reload remains too slow [L60].|
|Measurement|Reusable token count and cache policy|How many saved positions matter to a layout choice after minimum legal page tuning?|High hit rate can conceal expensive short residual prefill [L40][L44].|
|Co-design|Fused collectives, optical links, near-memory EP|Hardware support for small, predictable progress alongside variable sparse kernels|Worth exploring only if a residual wait remains after software fusion and routing [L302][L329][L348][L249].|

**Assumptions to test together.** A stable domain, accurate demand statistics, independent faults, preserved cache identity and adequate scratch space often appear in different parts of a plan. They can fail together during growth, membership loss or arrival bursts. [L42] explicitly reports a failed replication margin on code prompts. [L311] describes an unsafe progress ordering despite matching a finite set of outputs. [L97][L98] motivate numerical checks. A faster path that changes the generated work is a separate quality tradeoff.

## Transfer from adjacent systems

|Prior primitive|Transfer|Broken assumption and consequence|
|---|---|---|
|RAMCloud parallel recovery and Copysets [L71][L80]|Spread restore reads across independent sources.|Inference needs the next layer before its deadline and normal traffic uses the same links. Optimize exposed time after overlap, not just bytes.|
|Pegasus [L94] and TurboDB [L95]|Replicate hot objects, or localize contended work.|Experts are read-only but selected jointly per token. Treating each key independently misses co-activation. Prefixes form dependent paths.|
|Dominant resource fairness [L93] and serving fairness [L91]|Charge scarce resources rather than requests.|A shared prefix and a collective have joint cost. Marginal cost depends on neighbors. Report slowdown per tenant and starvation, not only aggregate goodput.|
|Clockwork [L89], Alpa [L87] and AlpaServe [L86]|Profile operators, search meshes and exploit statistical multiplexing.|Unknown output length, cache history and changing batches invalidate a static per-job cost. Replan only if savings persist.|
|Collective synthesis [L333][L335][L336]|Optimize cut use for known traffic.|The next destinations may depend on the current layer. Compare a fixed schedule against an oracle with actual routes, including control latency.|

## Gap search A through M

Each line records the separate question and disposition. See [cards](candidates.md) for falsifiers.

|Class|Finding and disposition|
|---|---|
|A Explicit|ReviveMoE §6 asks for node-aware redundancy [L2]. EEP and EPIC repair failures [L1][L60]. Retain only the incremental C2 question. SPLASH §4.2 calls for joint admission but a threshold already exists [L143].|
|B Scale|A new node adds another failure domain, rail contention and a possible loss of direct peer access [L322]. C2 requires multiple surviving nodes.|
|C Assumption|One logical hit unit per physical page fails for sharded groups [L69]. C1. Monotonic peer progress is explicitly disputed by the source [L311].|
|D Interaction|DCP changes both distinct capacity and hit granularity [L36][L61]. Replicas trade against KV and repair diversity [L241][L60].|
|E Contradictions|Reconcile isolated versus integrated collective timing and the two CP2 table values in the comparison note. Do not infer an unmeasured cause.|
|F Generalization|Do not extrapolate GQA head limits to MLA, uniform attention to recurrent state [L70], or one switched fabric to PCIe [L315].|
|G Production|A fallback flag can leave several paths active [L331]. A graph or communicator can fail before placement matters [L79]. Verify actual implementation.|
|H Method|Record offered and completed demand, warm state, quality, energy, costs and deadline violations. Public 512-token blocks [L32] and 16-token blocks [L66] support different claims.|
|I Technology|Shared latent KV, MTP and index states move bottlenecks [L18][L222]. A compact model can be harder to shard.|
|J Transfer|Storage scatter already exists. C2 must beat it under normal traffic. See table above.|
|K Limits|Use cut, local memory and dependency bounds in the landscape. A configuration below a simulated network ceiling need not be network-limited.|
|L Negative|Compression slowdown, nonuniform backend path, failed route statistic and real cache misses are useful regime tests [L301][L331][L42][L76].|
|M Retreat|Distinguish replacement [L60], a stale proposal [L28], and continued work in smaller PRs [L243][L244][L245]. No supported case here for a thesis based on abandonment alone.|
