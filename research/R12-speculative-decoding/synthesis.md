# When faster speculation delivers less service

The most useful comparison is **how much additional work the system can finish before a deadline with the same resources and output contract**. A drafter can increase accepted tokens, a verifier can reduce target calls, and the service can still finish fewer useful tasks. The evidence below follows each transition separately.

The measurements come from the [draft](frontier/alg-matrix.tsv), [verification](frontier/ver-evidence.tsv) and [serving](frontier/sys-matrix.tsv) matrices. Each numerical comparison stays inside a paper. Explanations across papers are interpretations. None of the proposed comparisons below has been run for R12.

## A map of interacting decisions

Read across a line to see what might nullify an improvement. Read down a column to assemble a system. Many designs span several lines.

| Decision | Alternatives with evidence | Scarce resource or condition | Compare on |
|---|---|---|---|
| What predicts the next span? | Early layers [L101], joint future heads [L102], target features [L104], parallel masked blocks [L105], text indexes [L103] [L106] [L107], experts [L108] | Training access, cache locality, host time, domain persistence | Distinct useful prefixes added per unit of exposed draft time, training and resident capacity charged separately |
| Which paths get scored? | Chain, fixed or expanding tree [L109] [L210], budgeted subset [L14] [L222] | Additional nodes may share a prefix, add no useful alternatives, or trigger a larger execution shape | Physical positions computed, useful prefix survival by depth, attention kernel and graph shape |
| Which outcomes commit? | Greedy match, exact random correction [L301] [L302], joint block check [L304], deliberately relaxed rules [L323] | Proposal law, numerical target, processor history, end conditions | Verified output distribution or declared quality tolerance, final length and termination reason |
| Where does state live? | Full target plus compressed draft [L202] [L328], shared history [L225], host transfers [L15] [L226], recurrent rollback [L224] | Peak allocation and bandwidth vary by phase. Movable bytes may arrive too late | Peak live bytes by owner, bytes moved, exposed wait and actual admissions |
| When should the method run? | Fixed, batch-conditioned [L3] [L34], online feedback [L18] [L14], per-request [L223], train or serve [L227] | Actions change which future outcomes are observed and how long requests stay active | Control decisions, age and support of observations, changes in service under identical arrivals |
| Whose work matters? | Latency of one request, accepted tokens across devices [L208], multiple deadlines [L205], whole agent jobs [L24], board energy [L219] | Tool dependencies, queueing among classes, power outside the GPU | Successful jobs and SLO-compliant completions per class, reserved accelerator time and joules per success |

Proposal sources and token allocation are crowded. In this review the evidence is much thinner for **joint distributions** such as prompt predictability at admission, eligibility to update a controller, and actual client deadlines. The distinction matters. A controller can perform well on each workload in isolation yet see mostly long-lived requests just as the mix changes. A new scheduling mechanism is warranted only if the resulting decisions cost useful service beyond simple fixes.

## Six comparisons that resolve apparent contradictions

| Observation | Competing reading | What would separate them |
|---|---|---|
| **More tokens per forward pass, lower speed.** On ShareGPT at batch 8, SpecTr achieved block efficiency 3.824 versus 3.63 for block verification, yet speedups were 1.244× versus 1.333× [L304] App D.1 Table 5. | The extra verified paths may cost more than the saved calls. Different implementations may also price sampling differently. SonicSampler's large sampling-only advantage translated to 15–17% decode throughput improvement against its modified engine baseline [L319] §§4.1–4.5. | Hold the target, support, sampler contract and proposal tape fixed. Measure time by phase and replay the two progress series under equal per-call costs. This separates the algorithmic ordering from the implementation ordering. |
| **Batching can erase or restore speedup.** A 21-node tree beats a chain at batch 1 on Qwen3-8B GSM8K, 1.85× versus 1.65×. At batch 64 the tree falls below ordinary decoding in the reported tests [L210] Fig 2. MagicDec reports 2.51× on CWE with a 100k prompt, batch 41 [L202] Table 2. | Many requests can already amortize the weights matmul, leaving little spare compute. Long histories instead make attention traffic expensive enough that reusing KV across positions can pay. The tree and chain in [L210] also use different attention implementations. | Cross prompt length with batch size, holding the target constant. Vary topology and draft KV budget separately. Record traffic, actual attention route and prefill cost. A fixed batch threshold alone cannot distinguish these regimes. |
| **A fast lookup can add almost nothing.** AgSpec reports 1.08–4.76× generation throughput versus ordinary decoding at batch 16 [L106] Fig 4. TLAR adds 0.2% over SmallDraft on one Mistral debugging condition at batch 1, with a 4.1% gain for the union [L107] Tables 29–32. | The first comparison prices a complete method against no speculation. The second prices incremental coverage over an existing draft. Session text and a single generation supply different opportunities. | Hold verified nodes fixed and replace the last neural branches with retrieval branches. Compare replacement, addition, and host lookup disabled. Include prefill, tool waits and index maintenance. A global host index should be charged to host memory. |
| **Compressing KV can leave admission unchanged.** In the 16k packed prototype draft storage fell 71.05% while speculative peaks both reached 10.76 GiB. Packed, BF16 speculative and target-only times were 17.20, 14.54 and 8.65 seconds [L328] Tables 7–9. | Full-precision prefill can set peak allocation. Unpacking can lengthen decode. The long-context benefit in [L202] measures a different compressed self-draft and a different timed region. | Sample allocations through prefill, verification and release. Count admitted requests under a fixed pool. Recheck greedy agreement first. Both speculative versions matched only 2 of 12 outputs in this prototype, so compression alone cannot explain the discrepancy. |
| **More acceptance can require more rounds.** In the GPT-OSS-20B EAGLE3 GSM8K fuzzy condition, output length reached 1.70× and rounds 1.14× strict verification [L323] §3. | Relaxation can prolong reasoning. Work may also change because the stopping policy truncates some outputs or because per-round work changes. This is a different problem from preserving the target law. | Pair by prompt. Record time to first correct answer, final answer, forced stops, output length and client time. Replay observed lengths under strict service to isolate the cost of extra tokens from changes in contention or execution shape. |
| **Pooling can improve utilization while migration becomes visible.** NebulaSD reports 1,914.83 steady rounds/s pooled versus 1,273.35 with fixed split affinity [L15] Table 1. In a separate sweep, raising the output cap from 128 to 512 increases exposed draft wait from 0.57 to 31.06 ms per batch and target wait from 3.69 to 23.51 ms [L15] App G.1 Table 3. | More flexible placement fills devices. Longer state transfers can exhaust overlap. A declining pooled rate alone does not show fixed placement wins, especially when fixed placement runs out of memory. | Equalize memory limits, devices and useful work. Count rejected admissions. Vary shared-link contention independently of state size and compare to queue-aware placement. Hardware measurements are needed before generalizing host-backed PCIe to a cluster fabric. |

## Where the denominator changes

For a fixed cohort, let R be completed verification rounds, M the number of emitted tokens after stopping, and T the elapsed time. The identity M/T = (M/R)/(T/R) prices both progress and round cost. Apply it to the same observation window, including any alignment or synchronization stalls. Under overlap, adding all kernel durations double-counts time. For a tree, charge every executed branch and count only the surviving output.

For completed requests in a drained cohort, requests per second equals emitted tokens per second divided by mean emitted tokens per request. This identity ceases to describe successful service if the measurement silently drops timeouts, incomplete requests or invalid answers. Use a fixed arrival window, follow that cohort to deadlines, and report unfinished work and drain time separately. Define goodput as the count meeting **all** declared conditions divided by the arrival-window duration. Report it per class alongside offered rate and miss fraction. An overloaded run can complete old work during the window while accumulating a queue of new work.

A matching endpoint is essential for energy too. [L219] Table 2 reports best captured Qwen3-4B DSpark savings of 56±5% at batch 1 and 19±1% at batch 64 on H100, with half-ranges across repeats. Its H200 result for DSpark-7 at batch 64 loses the energy advantage. The experiment submits a fixed batch without refill and counts board energy. A serving decision needs the integral over the actual occupancy history, including idle periods, processor work for lookup, and any remote device. Convert to money only with a specified reservation policy, utilization horizon and transfer tariff. Lower energy consumption per token does not establish a smaller paid fleet.

## Shared assumptions worth testing

| Assumption used or exposed in the compared studies | Evidence boundary | Cheapest discriminating control |
|---|---|---|
| Each candidate depth has representative feedback | LightSpec's mixed-admission exclusion [L14] App B and [L228] [L229] protects the denominator. HedgeSpec [L108] extracts information about multiple experts, which requires access to their predictions. | Match the number of missed updates by dropping clean observations at random. Compare to actual omissions, then to masking newcomers with the correct denominator. Unscored depth outcomes remain unknown. |
| The implementation executes the proposed budget | [L30] records a propagation fix. [L104] Tables 4–5 compare different configurations, with conflicting device descriptions in §4.4 and Table 5. | Log the proposed depth, the executed shape and the charged work. Compare the default backend with a common backend across settings. |
| A mathematically exact verifier receives the intended target distribution | [L327] Tables 2–6 isolate a history-sensitive discrepancy on selected probes. [L330] raises a separate numerical issue. Neither estimates population frequency. | Freeze a logical prefix. Compare target scores across shapes before processing, then replay processors on the correct branch and test the sampling law. |
| Request replacement and content can be sampled independently | [L31] gives invocation times and lengths but hides text. [L231] supplies acceptance profiles. Neither establishes their joint distribution for the same service. | Preserve each marginal distribution and vary the pairing from independent to deliberately correlated. Label these as sensitivity bounds. A robust effect needs confirmation with linked observations. |
| Early gains last long enough to repay setup | [L103] uses a substantial host resource, [L106] stores a host index, [L108] maintains experts, and [L227] spends capacity on learning. | Divide incremental setup cost by net savings per successful task at fixed load. Compare that break-even count with observed session or workload lifetime. If savings are nonpositive there is no break-even point. |

## What kind of gap remains?

- **Published evidence.** Arrival timestamps and acceptance histories are available separately. Correlating them arbitrarily cannot establish how often LightSpec misses an informative update. A linked trace with the scheduled action, eligibility reason and outcome would permit a direct incidence estimate.
- **Understanding.** Distinguish fewer samples from selectively missing samples, and stale estimates of cost from stale estimates of progress. Equalizing one at a time would identify which intervention can improve the decision.
- **System capability.** A per-request acceptance history [L1] does not by itself expose skipped controller updates or the counterfactual for an unverified path. Check whether existing runtime logs already permit the join before proposing more telemetry.
- **Mechanism.** Expiration, masking, and table exploration [L18] are strong simple controls. A different controller would need to beat these under equal exploration cost and respect mandatory positions. Even a correct correction for missing observations can raise variance enough to lose.
- **Measurement.** Mixed strict and relaxed service is worth characterizing only after demonstrating simultaneous support, credible demand and a quality-preserving operating point. Otherwise [L323] already provides a substantial standalone warning about length inflation.
- **Hardware and software co-design.** Fused verification or state movement can matter when timing exposes that stage on the critical path. Bound the benefit by removing that exposed stage alone while preserving dependencies and memory capacity. If the decision never changes, a faster primitive has little leverage for that deployment.

These are boundaries on inference from the reviewed sample. They do not establish priority, prevalence, or a general absence of prior work.

## Which author suggestions still justify work?

These are follow-up checks, not assertions that one paper was written in reaction to another. The source statements and our interpretation are separate columns in [limitations](limitations.tsv). Some neighboring works are contemporary or earlier.

|Author statement or bound|What already attacks it|Remaining reason to care|
|---|---|---|
|Leviathan et al. leave variable lookahead open [L57] §3|Dynamic serving tables [L18], joint control [L14], per-request verification [L52]|Do not rediscover adaptive depth. Check how the observations are obtained|
|LayerSkip proposes finer exits [L101] §§8–9. MTP discusses choosing horizon [L102] p9|Dynamic exit and skipping [L130][L147], adaptive MTP [L132][L133], first-token anchoring [L62]|A choice of horizon during inference does not necessarily answer the training-horizon question|
|REST suggests generated datastores [L103]. AgSpec proposes many sessions on one repository [L106]|Suffix reuse [L137] and trajectory retrieval [L107] compete with a dedicated store|A useful incremental result must survive prompt and prefix reuse, access control and agent completion accounting|
|EAGLE-3 cites insufficient compute for larger targets [L104] §4.1|Larger model families in [L7][L38], conditional expert coverage in [L8]|New scaling question requires a change in active experts, memory or synchronization. Parameter count alone is insufficient|
|DFlash discusses variable block cost [L105]. TLAR suggests queue and memory awareness [L107]|Joint draft/verify budgets [L21], confidence and actual execution tables [L52], dedicated agent scheduling [L24]|Cost of a skipped proposal differs from the cost of skipping its verification. Report both|
|MagicDec scopes claims to decode [L202]. Stable latency model excludes preempting saturation [L8]|Host staging [L20], moving traffic [L14], prefill-inclusive case in [L38] Table 21|These are different conditions. Combine actual queue, staging and context only when the decision is a deployment choice|
|Block verification proposes broader multi-sample work [L304] p10|Multi-draft block and unified verification [L313][L314]|A new theorem must specify its admissible proposal family and a system must pay for logits and state|
|Latency and power scope in [L219] §10 is limited|R11 already proposes the service-energy transfer test|Additional fixed batches do not answer whether a reserved server saves energy under bursty arrivals|
|APEX proposes online updates [L410]. LightSpec discusses reprofiling [L14]|Direct acceptance calibration [L59], profile correction [L18]|Separate stale execution time, unobserved deep positions and omitted observed outcomes|
|Relaxed reasoning may benefit from earlier closure [L16] p8|Bounded regret [L37], thinking-only policy [L49], quality evaluation [L45]|Verify the baseline preserves task success before looking for an effect on other requests|

## Gap audit by investigation question

|Question|Independent check and disposition|
|---|---|
|A · Explicit gaps|The table above removes generic dynamic control and multi-draft proposals. Unresolved suggestions without a falsifier remain reading leads|
|B · Scale|Expert coverage grows differently from dense weights matmul [L8]. Moving state across a link instead of a local copy can expose a new deadline [L15]. C3 requires that measured change|
|C · Assumptions|Missing observations may be selective, and execution costs may drift for a separate reason [L14]. C1 varies them independently|
|D · Composition|A compressed draft and graph capture can save stored bytes yet increase peak memory or change kernels [L328][L18]. Match allocation, staging and launch paths|
|E · Contradictions|The six comparisons above identify cases where different denominators or implementations explain apparent disagreement|
|F · Generalization|A rule derived on a chain may be invalid for parallel blocks, MoE or recurrent state [L105][L8][L224]. Cross architecture only after matching legal actions|
|G · Production|A scheduled shorter draft once failed to suppress actual work [L30]. Current grammar code [L337] changes the reading of older issues [L333]. Check versions before declaring gaps|
|H · Methodology|Client timestamps, per-request acceptance and emitted tokens differ [L7][L1][L331]. Timing attribution is a required control, not sufficient novelty|
|I · Technology|Full graphs can change the preferred table [L18]. MTP can supply a block's first token [L62]. Re-evaluate the bottleneck, not just the published multiplier|
|J · Transfer|Database feedback, resource isolation and coflow priorities [L401][L404][L403] supply simpler alternatives. See [transfer analysis](frontier/adj.md)|
|K · Limits|Progress cannot exceed a committed path. Free information, no extra residence and free movement test different ceilings. Each is conditional on legal actions and scheduling|
|L · Failure|A small fixed rule wins on some workloads [L410], and the best speculative policy can be off [L7][L18]. Include both in every selection claim|
|M · Abandonment|No strong evidence a whole family was permanently abandoned. The [history](landscape.md) distinguishes displaced assumptions from missing adoption data|
