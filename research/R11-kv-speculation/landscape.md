# What work can a server avoid, and what does it promise in return?

Start with three kinds of progress. Prefill turns a prompt into reusable state and the first output. A proposal predicts possible continuations. Verification decides which continuations can become visible and which state can be retained. Only committed tokens advance a request. A faster request may still consume more accelerator time or reduce the number of other requests that fit.

## How the taxonomy changed

The initial map used representation, placement and execution from the KV surveys [L15] [L18], proposal and verification from [L10] [L101], and engine scheduling [L8] [L11] [L12] [L332]. That misses four distinctions exposed by later work.

1. Retained state, device-resident state, state touched this step and state eligible for reuse after an edit differ [L206] [L209] [L1].
2. A cache hit requires identity, residency and routing to coincide [L2] [L6]. A history-dependent visibility operation may require more than matching token IDs [L471].
3. A proposed sequence, a verified sequence and a sequence delivered to the client can differ in length and timing [L120] [L315]. Count messages, tokens and completed jobs separately.
4. The model, runtime configuration and admission policy together determine the effective batch. Turning off drafting midstream can leave state and graph costs [L336] [L346].

Read the [KV map](cache/map.md), [algorithm map](algorithm/map.md) and [serving map](serving/map.md) as parts of this taxonomy. Maturity below describes how established a *mechanism* is in this evidence set. It says little about adoption share or the best implementation.

## Design space

|Decision and pressure|Families and operating assumption|Cost, boundary and maturity|
|---|---|---|
|What state is produced per token? Capacity and memory traffic grow with history.|MQA and GQA share heads, latent representations compress channels, recurrence summarizes history [L217] [L218] [L219] [L224].|Established architectural choices. Changing trained representations is different from retrofitting a runtime. Recurrent checkpoints complicate rewind and branching.|
|What precision and redundancy to retain?|Per-channel keys and per-token values, outlier handling, cross-layer merging, quantized residual tails [L201] [L222] [L223].|Crowded. Scales, unpacking and recent uncompressed tokens survive. A smaller cache can shift the bottleneck to compute.|
|Which history matters?|Windows with sinks, heavy hitters, prompt-selected subsets, query-aware page selection [L205] [L220] [L221] [L204].|Established approximations. Long-lived evidence can become relevant again. A page skipped today can remain available tomorrow. Test retrieval and reasoning quality separately [L211] [L212].|
|How to execute attention?|Tiling, overlap, paged attention, split work, specialized kernels [L8] [L226] [L227].|Mature techniques, changing dispatch. Occupancy, layout and reduction order can change as query length grows beyond one. Include gather and index time.|
|How to allocate and reuse?|Fixed pages, shared prefixes, eviction weighted by depth, recompute holes, retain across tools [L8] [L5] [L7] [L16].|Mature page abstraction. Choosing victims remains sensitive to cadence and memory. Prefix ancestry breaks flat-object replacement.|
|How to reuse changed text?|Selective recompute [L13], stabilize bytes [L2], mask visibility [L470], use stale state only to draft [L1].|Emerging and semantically distinct. Exact refill preserves the new prompt. Keeping older observations changes it. Visibility can preserve indirect dependence.|
|Where to put state?|Phase splitting, prefix-aware routing, alternate tiers and progressive transfer [L9] [L11] [L14] [L17] [L19] [L209].|Large design literature. Require useful overlap, free destination capacity and enough actual link bandwidth. Eviction and remote traffic can coincide at peak.|
|Who proposes?|Small independent model, on-policy distillation, early exit, layer skip, hidden feature prediction, multi-token heads and block diffusion [L101] [L124] [L107] [L111] [L106] [L131] [L117].|Crowded. Agreement, sequential draft passes, checkpoint compatibility, draft weights and KV all matter. Shared weights save capacity but couple execution.|
|Can training be avoided?|Prompt matches, suffix indexes, retrieval and draft reuse [L109] [L151] [L154] [L155].|Strong in edits with copied spans. Pay indexing, host memory and isolation. New reasoning or novel identifiers reduce match length.|
|How much parallelism?|Chain depth, tree width, feature confidence, parallel heads, multiple drafters or asynchronous devices [L103] [L105] [L140] [L313] [L314].|Extra branches hedge uncertainty but add mask, temporary KV, logits, padding and rollback work. Compare at equal verified node budget.|
|Which tokens are legal?|Greedy equality, corrected sampling, block coupling and tree mass allocation [L101] [L118] [L119] [L136] [L137]. Relaxed or semantic acceptance changes the contract [L158].|Exact single-chain theory established. Processors, tokenization, sampling support and finite precision need separate checks [L120] [L406].|
|Which work goes next?|Fixed depth, confidence stop, learned tables, online selection, request budgets, joint prefill and verification, workflow critical path [L4] [L133] [L135] [L315] [L344] [L157] [L441].|Active production work. A policy can improve aggregate rate and starve low-acceptance work. Keep zero speculation and tuned ordinary service in the feasible set.|
|What happens at scale?|Shared draft pools, phase-specific hardware, edge coordination, load switching, temporary state release [L313] [L342] [L450] [L459].|Emerging. Transport, synchronization, warmup, reservations and placement change the break-even point. Measure both sides and charge idle capacity.|
|Whose objective?|First response, sustained output, fluid delivery, whole job, correct solution, energy or spend [L3] [L157] [L158] [L350] [L352].|Metric choices remain unsettled. Shorter wall time can draw more power, more peak memory can require an extra replica, and faster text can be irrelevant during tools.|

## Evolution and unresolved boundaries

The earlier architecture work [L217] reduced recurring traffic at its source. Exact draft correction [L101] [L102] exploited the gap between parallel scoring and serial generation. Paged sharing [L8] increased achievable batch size, changing that gap. Tree and feature methods [L103] [L106] and long-context sparsity [L203] then changed how much work is worth verifying. Newer work treats the context itself as an input to scheduling and the verifier as a consumer of multiple memory tiers [L1] [L209] [L244]. These developments coexist. Don’t infer progress by sorting headline speedups by year.

Sparse evidence here concerns repeated topology changes, correlated failures, non-NVIDIA production, the cost of enforcing tenant boundaries, and simultaneous energy, quality and deadline observations. These are search limits. Each needs a demonstrated exposure before a new mechanism is justified.

## Additional branches from the stratified search

These are mechanism pointers from primary abstract screens. They justify taxonomy entries only.

- [L674] and [L675] precede modern exact sampling. [L678] exploits reference text. [L685] stages trees, [L690] treats token candidates through transport and [L705] addresses hardware-aware trees. Compare sequential passes, total nodes scored and working memory at equal sampling contract.
- [L688] adapts online, [L689] distills, [L702] conditions later heads, [L670] exposes a draft to different cache budgets and [L667] addresses vocabulary mismatch. Training budget, tokenizer compatibility, cache budget and online shift are separate selection axes.
- [L694] provides RadixAttention, [L701] targets shared reads, [L706] chunks storage, [L710] shares across layers, [L715] adapts eviction budgets and [L666] couples bit width and rank. These intervene at different boundaries even if all report memory savings.
- [L622] introduces rack-scale CXL sharing, [L654] pushes attention toward storage and [L646] includes communication fidelity. A remote hit is useful only if transfer and queue time beat local regeneration under the required semantics.
- [L719] moves speculation into prompt processing. [L723] moves it up to actions. [L58] forks agent execution. Their rollback units and visible effects differ from token correction. External effects must remain isolated until commitment.
