# Cross-paper synthesis

Read alongside the [independent comparison](cache/composition.md) and the [engine audit](frontier/runtime.md). Claims below are scoped to the cited evidence. The causal interpretations and tests are ours.

## Compare the right denominators

For uniform dense KV, bytes per stored token are layers × KV heads × head dimension × (bytes per key component + bytes per value component). For distinct unshared tokens multiply by their count. Recompute per layer for mixed attention, sharding, replication or different precision. Add scale metadata, page slack, temporary branches and checkpoint state. Count shared blocks once until copy-on-write. This estimates *capacity*. Device reads depend on the actual attention path, not simply the number of retained tokens.

For a chain of length k, if aᵢ is the probability position i is accepted conditional on surviving all earlier positions, expected committed tokens with a bonus or correction are 1 + Σⱼ₌₁…ₖ ∏ᵢ₌₁…ⱼ aᵢ, absent early stops. This is a survival sum, so mixing conditional rates across tasks before multiplying can mislead. A tree needs the probability of reaching each depth on the committed path. Total accepted nodes across siblings overcounts progress.

At fixed live batch B and no prefill, break even when total committed tokens divided by elapsed round time exceeds B divided by ordinary step time. Include proposal, verification, transfers, bookkeeping and synchronization on the critical path. A kernel lower bound is the maximum of bytes divided by sustained bandwidth and operations divided by sustained compute, plus unavoidable serial dependencies. The weight-read floor alone omits growing history. Even perfect chain acceptance caps progress at k+1 per request. If only fraction f of job time is accelerated by s, the fixed-work upper bound is 1/(1−f+f/s). This bound excludes queue feedback. Near saturation use open-loop arrivals and remeasure both queues.

For service energy use integrated device power over the *same* arrival horizon with a drain rule, divided by completed work meeting joint targets. Also report absolute joules, offered arrivals, backlog and raw completions. For money, use occupied replica-seconds times actual applicable rates plus transfer and storage charges. Board joules cannot determine that bill. The smallest step saving that removes a replica can matter more than a larger saving below a provisioning threshold.

## Apparent contradictions

|Observation|What changed|Decisive comparison|
|---|---|---|
|EAGLE throughput gain falls from 1.73× to 1.21×, batch 1 to batch 128 [L304]. MagicDec reports 2.01× at 32k prompt, batch 128 [L203].|Large batch amortizes weights matmul. Long context can bring back memory pressure from attention. Different models prevent attributing the difference to batch alone.|Cross prompt length with realized batch on one target. Keep the attention backend fixed, then permit best dispatch. Measure KV traffic per committed token.|
|At batch 1 a 52.4% acceptance configuration is 0.50×, while one with 43.3% reaches 1.57× [L55].|Different ordinary baselines and verifier parallelism. E07 independently found backend sensitivity.|Report each absolute rate, same-target paired ratios and a verify-only scaling curve.|
|TurboSpec's abstract describes consistent improvement. Its high-load Sonnet comparison reports a regression [L4]. TableTune finds unchanged ordering with bursts [L441].|Absolute load and temporal dispersion are separate variables. A burst alone does not guarantee a reversal.|Match mean, length mix, runtime and graph policy. Hold out burst duration and clustering.|
|Median TTFT worsens while p99 improves under compute-aware eviction [L5]. Retaining KV still misses edited prompts [L2].|Depth-dependent miss cost differs from count. Residency does not imply validity.|Classify misses as changed, absent, misplaced or unusable and charge marginal recompute.|
|A larger batch can make speculation worse for energy [L3] [L352], while a faster draft can still save latency.|Energy includes active bytes, elapsed time and idle policy [L351] [L354].|Fix output contract, device count, power policy and deadline, then vary arrivals.|
|A coding-specific proposer can win large decode gains [L151] while actual coding runs regress on some pairings [L152].|Copyable spans, prompt processing, tools, host footprint and target differ.|Pair full jobs, preserve tool turns and compare against suffix matching and no drafting.|

## Twelve independent routes to a gap

|Route|Evidence and conclusion|
|---|---|
|A Explicit|[L121] raises recurrent memory. [L243] names chunked prefill. [L309] names burst and preemption. These are prior claims on the question. Require a sharper decision error.|
|B Scale|[L313] pools drafters. Switch from fixed local compute to shared transport and tail synchronization. Simulated scale needs measured contention before inferring savings.|
|C Assumption|[L6] distinguishes deployment locality. [L2] changes byte stability. A residency predictor can select the wrong victim despite accurate reuse time.|
|D Composition|Stabilization selects residual misses for Callo. Drafting reduces waiting, which changes the slack available to the next draft [L1] [L2]. C1.|
|E Contradiction|Batch scaling, acceptance and energy comparisons above suggest measuring transitions, not averaging papers.|
|F Generalization|Different heads, recurrent state and quantized kernels change recovery and verification work [L55] [L477].|
|G Production|The memory design is already being built [L459] [L484]. Evidence of complexity includes replay and layout dependencies. No evidence for an industry-wide adoption rate.|
|H Measurement|[L50] exposes delivery stalls. [L54] Table 11 flags missing comparable metadata, completion, lifetime and slack measurements in its sample. [L6] is a newer lifetime study.|
|I Change|Editing tools, visibility masks and retained agent state change what cache identity means [L470] [L471].|
|J Transfer|See below. Equivalent primitives raise the baseline, even outside inference.|
|K Limits|An oracle must charge verification and capacity. [L157] Fig 9 leaves only a small margin from improving remaining-step information alone.|
|L Negative|[L4] [L55] [L484] show actual reversals. A boundary prediction is useful only when it beats fixed policies and simple load controls on unseen traces.|

## Transfer tests

|Earlier primitive|Where transfer breaks|Question it creates|
|---|---|---|
|Database LRU-K [L61] and flash admission [L30]|Shared ancestors, varying recompute depth and mandatory active state|Does history add value after simple recency and a depth price [L5]?|
|HTTP stale revalidation [L401] and speculative clients [L31]|A stale token cannot escape before verification. A tool action may be irreversible.|How much latency is hideable before an exact commit [L1]?|
|Network hedging [L60]|A hedge can congest its own critical path. Draft work may also evict prefixes.|Does an idle-only gate beat a learned rule after burst transitions?|
|GPU fragmentation [L413] and OS paging [L8]|Logical cache groups can share a physical pool [L480]. Future demand determines usable capacity.|Can an allocator trace refute nominal byte gains [L484]?|
|Energy-proportional computing [L409] and scheduling [L473] [L474]|GPU power can stay high while serving no work and may change on wake [L351].|Does an advance decision improve over a calibrated idle and ramp model?|

A missing comparison is an evidence gap. A reproducible inability to admit a request despite spare usable capacity would be a capability gap. Only an intervention beating corrected accounting, tuned controls and current implementations would support a mechanism claim. R11 establishes no such new mechanism.
