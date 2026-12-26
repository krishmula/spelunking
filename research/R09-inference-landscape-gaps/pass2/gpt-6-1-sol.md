# R09 pass 2: gpt-6.1-sol

## Tools and scope

Available tools: web.run search_query/open/find (used); exec_command for read-only local inspection and this one output file (used); apply_patch, MCP search-service, browser/computer tools, and collaboration tools (available, unused). No subagents, experiments, purchases, or shared-state changes. Date: 2026-12-02. Read PROMPT.md, constraints.md, all six narrowed cards, their parent pass-1 attacks, adversarial-checklist.md, recording.md, and relevant ledger entries. Only this file is written.

Judgment: none of the six is conclusively killed across its entire narrowed question by the opened evidence. C4' has a particularly damaging new upstream fix. All six are at best MEASURE-FIRST. Novelty survival is not a claim that each is sufficient for a top systems venue.

## Source keys

All URLs below were opened. Existing ledger sources are referenced by their ledger ID plus a URL. New sources use N keys; metadata and short quotes appear below. Failed retrievals are recorded separately. Repository pages are current snapshots, not independently reproduced performance results.

- L1601: [LASER: Load-Aware Serving with Early-Exit for Reasoning LLMs at the Edge](https://arxiv.org/abs/2606.31580), 2026 arXiv; page says forthcoming WASA 2026. Load-adaptive budgets and early exit exist; no KV-pool elasticity experiment on the abstract page.
- L1605: [Efficiently Scaling LLM Reasoning with Certaindex](https://arxiv.org/html/2412.20993v2), 2025 arXiv. Dynamic token allocation and online serving gains already exist.
- L1606: [When Does Learning to Stop Help? Configuring Risk-Controlled Early Exit for Reasoning-Model Services](https://arxiv.org/html/2606.30852), 2026 arXiv. At fixed 16 requests, mean time per generated token is 0.98-1.01 of full reasoning; does not settle binding KV capacity.
- L1704: [XGrammar-2: Efficient Dynamic Structured Generation Engine for Agentic LLMs](https://arxiv.org/html/2601.04426v2), 2026 arXiv, Under Review on page. Near-zero structured-generation overhead is already a goal and reported result; does not exhaust the card's batch/TP/schema grid.
- L1717: [feat(router): add dynamo-power-of-two-cost-fn worker-selection policy](https://github.com/ai-dynamo/dynamo/pull/19491), 2026 GitHub PR. The currently opened page reports 42.7 versus 17.8 ms for default versus temperature 0.5, and 18.0 ms for the new policy, on a 24-H100 run. These differ from the ledger's older 20.9-ms comparator. Each arm ran once and builds differ; do not present this as controlled causal evidence. It explicitly excludes stages where cache overlap decides cost.
- L1718: [Global Router replica sync, shared bookings and session pins between Global Frontends](https://github.com/ai-dynamo/dynamo/issues/17639), GitHub design issue, reopened. Design activity is not a prefix-stage evaluation.
- L1531: [Proposal: deterministic hybrid dispatch implementation](https://github.com/deepseek-ai/DeepEP/issues/689), 2026 GitHub issue. Dispatch merge ordering and prefix-sum layout are being addressed; proposal claims are not decode TPOT measurements.
- L1811: [Why Speculative Decoding Works Better Than Predicted on Sparse MoE Models](https://arxiv.org/html/2610.38981), 2026 arXiv. Ten-model batch analysis, routing overlap, GPU execution effects and an IPF expert-union model are already present.
- L1815: [MoESD: Unveil Speculative Decoding's Potential for Accelerating Sparse MoE](https://arxiv.org/html/2505.19645v4), 2026 arXiv revision. Explicitly predicts that extensive EP may eliminate the small-batch inefficiency; prediction is not an EP-degree sweep.
- L1820: [EAServe: Encode-Aware Disaggregated Serving for Multimodal Large Language Models](https://arxiv.org/html/2609.31551), 2026, PACT '26 as printed on page. Offline configuration plus online micro-batching and SM partitioning already exist. Its s controls remote PREFILL, not remote encoding.
- L1821: [When to Use Encode-Prefill-Decode Disaggregation to Accelerate Multimodal Model Serving](https://developer.nvidia.com/blog/when-to-use-encode-prefill-decode-disaggregation-to-accelerate-multimodal-model-serving/), 2026 NVIDIA Technical Blog. Colocated encoder baseline and workload-dependent topology crossover; homogeneous dedicated-encoder setup excluded because it underperforms colocation in that test environment.

## C3'. Throughput elasticity of a thinking budget when KV binds

**Shortest rejection:** The proposed gain is a memory-residency consequence of shortening service, while load-aware early exit already exists in LASER and Dynasor; a KV-pool sweep supplies no new policy. This rejects the current contribution pitch, but does not establish that the narrowed empirical question is already answered.

**Attacks**

1. Novelty: Survives. L1601, L1605 and L1606 do not vary KV pool size to isolate elasticity. Their early-exit mechanisms are unavailable as novelty claims.
2. Adjacent work: Open. Resource-time accounting supplies the basic argument, but I did not open a neighboring queueing result that answers the exact continuous-batching question. Next: derive a batch-dependent service model and compare the ledger's queueing work directly.
3. Combination: Narrows. The remaining contribution must explain departures from residency accounting, including preemption, step time and admission caps, rather than combine existing budgets with existing KV admission.
4. Simplicity: Open. Compare a static output cap and fixed answer reserve against adaptive stopping, at matched accuracy. L1606 makes the static cap a serious baseline; no fetched evidence establishes its remaining gap.
5. Scale: Open. L1606's fixed-16 result is counter-evidence for universal superlinearity, not evidence against a KV-bound regime. Artificially shrinking the pool needs a matched naturally capacity-limited configuration.
6. Oracle: Open. P*L+L^2/2 counts KV-token-steps, not KV-token-seconds when step time changes. Measure a free-stop oracle with the actual step-time curve; the claimed 3.6x request ratio is conditional, not a general upper bound.
7. Correctness: Open. Budgeting can truncate the answer as well as reasoning. Prespecify accuracy tolerance, answer reserve and grading; count correct completed answers, including timeouts and failures.
8. Feasibility: Survives for screening. One CUDA GPU preserves KV pressure; access for a broader hardware result is separate. No evidence of one-year infeasibility.
9. Relevance: Narrows. L1601 and L1605 establish budget-aware serving relevance, but not prevalence of the exact KV-bound regime. Measure the fraction of realistic load that binds capacity rather than request caps or compute.
10. Scoop risk: Narrows. LASER and Dynasor already occupy load-aware stopping; restrict the claim to a predictive explanation and externally validated operating boundary.

**New sources:** No new successful primary source beyond the ledger directly settles this question. The Delethink lead failed retrieval (see failures); it remains an explicit novelty check, not supporting evidence.

**Queries run:** `LLM thinking budget KV memory throughput LASER LearnStop 2026`; `"LASER" "Load-Aware" reasoning serving KV`; `"thinking budget" "KV" "throughput" 2026 vllm SGLang TensorRT-LLM`. The first and third also searched static caps and current engine support. Recent Delethink and reasoning-serving leads appeared, but were not converted into unverified citations.

**What would change my mind:** A held-out workload where an accuracy-matched static budget plus the measured step-time/residency model fails systematically, and a proposed admission or stopping mechanism recovers a substantial gap. Define elasticity before testing: percentage throughput gain divided by percentage token reduction has a non-unit baseline for finite reductions. Prefer log elasticity or throughput divided by the reciprocal-token-length prediction. The card currently mixes percentage gains with multiplicative speedup normalization.

**Compute:** Resource readiness: runnable now for CUDA screening; blocker: none for first test, unknown Colab GPU and session duration. Local screening: CPU accounting and replay on the user's 16-GB M5 MacBook Air; a Metal result cannot establish CUDA behavior. Ideal: one H100 SXM 80GB, one node, 128GB host RAM requested, no network dependency. Lower-resource: available single Colab GPU with Qwen3-4B and capped KV pool; cannot establish prevalence on an uncapped large-memory server. Estimate: 10-30 GPU-hours for several budgets/pools and repeated accuracy checks, high uncertainty from output lengths and grading. Access: Colab confirmed; H100 allocation uncertain, request institutional access before the first month's decisive test.

## C4'. Where the structured-output TPOT gap comes from

**Shortest rejection:** The strongest cited host-plumbing regression is already explained and fixed by merged vLLM PR #49919: CPU thread oversubscription, not a new grammar-engine mechanism. A remaining profile plus preallocated buffers or mask fusion is an engineering contribution unless a new, recurring scaling constraint survives current releases.

**Attacks**

1. Novelty: Narrows. N1 already identifies and fixes a major host-side cause. L1704 reports near-zero overhead. The whole remaining batch/TP/schema grid is not answered, so this is not a whole-card Kill.
2. Adjacent work: Narrows. N2 already overlaps CPU grammar work with TensorRT-LLM and attributes typical residual cost mainly to GPU mask application. Overlap and an apply kernel are existing primitives; identify a constraint they cannot handle.
3. Combination: Narrows. CPU quota, OpenMP spinning and process count are the coupling in N1. Rediscovering that coupling in another configuration is not a new mechanism.
4. Simplicity: Open. Current release with the thread fix, OMP settings recorded, warmed schemas and preallocated staging is the baseline. No current-release sweep establishes residual room.
5. Scale: Open. N2 claims large batches need not be CPU-bound, but offers no controlled batch-512 multi-schema TP4 experiment. L1704 does not settle that full grid either.
6. Oracle: Open. Measure the current gap before attributing any old 2x regression to available upside. A structured-versus-unconstrained comparison must match output token traces or control output-length differences.
7. Correctness: Open. Fusion must preserve masking before sampling, grammar state advancement, rollback and speculative-token behavior. Test semantic equivalence, not merely valid JSON.
8. Feasibility: Open for full claim. Single-GPU screening is available; TP2-TP4 access is not. Missing compute does not kill.
9. Relevance: Survives. N1 is concrete engine evidence of a serious structured-output performance fault, although it is now addressed.
10. Scoop risk: Narrows. N1 is a completed fix, not only a scoop risk. L1704 and evolving runners make version pinning essential; remaining work must survive at least two current engines.

**New sources:** N1 and N2 below. N3 was also opened as an adjacent hardware implementation check; its slow Neuron forward pass does not settle CUDA short-step behavior.

**Queries run:** `structured output vllm bitmask staging XGrammar 2026 overhead`; `site:github.com vllm sglang TensorRT-LLM FlashInfer structured output pinned bitmask 2026`; `site:github.com/NVIDIA/TensorRT-LLM structured output overhead grammar mask 2026`.

**What would change my mind:** Current pinned releases retain more than a heuristic 10% gap after CPU affinity/quota/thread controls, and one mechanism closes it across schema-diverse workloads and TP degrees. A regression tied to one allocation or one release should become an upstream fix, not the thesis.

**Compute:** Readiness: runnable now for TP1; blocked on compute for TP2-TP4. Local screening: inspect and microbenchmark host mask/staging only. Ideal: one 4-H100-SXM node, 80GB each, NVLink, 256GB host RAM requested, controlled CPU affinity/cgroups; no cross-node fabric needed. Lower-resource: one Colab GPU with 0.6B/1.7B model preserves short steps, but cannot establish rank replication or shared-host contention. Estimate: 5-15 GPU-hours TP1, 20-60 GPU-hours for TP sweeps, high uncertainty from profiling/rebuild overhead. Access: Colab confirmed; multi-GPU institutional access uncertain and needed within month one.

## C5'. Herding in prefix-aware routing with several router replicas

**Shortest rejection:** Affinity-preserving load balancing already exists in bounded-load consistent hashing, and Dynamo already supplies temperature over its routing cost. No rejection sticks for the whole narrowed question because neither opened source measures their effectiveness with stale prefix-holder load under batched inference.

**Attacks**

1. Novelty: Survives. L1717 explicitly warns against applying its random-pair policy where cache overlap determines cost; it does not solve the claimed prefix-stage evaluation.
2. Adjacent work: Narrows. N4 directly couples cache placement and balancing, contrary to treating all neighboring work as interchangeable-server theory. The new claim must be stale distributed inference-state behavior beyond known bounded-load hashing.
3. Combination: Narrows. Affinity plus balance is old (N4); the plausible remaining coupling is delayed load, evolving prefix residency and nonlinear prefill/decode service.
4. Simplicity: Open. Temperature on the full cost, bounded-load hashing, ingress stickiness and active-passive must all be tested. L1717's temperature matches its new policy in the load-only run, making a tuned-temperature comparison mandatory.
5. Scale: Open. N5 documents multi-EPP concern, L1717 measures a load-only effect, and N6 exposes real event visibility faults. None proves a prefix-stage loss at R=8 under accurate prefix events.
6. Oracle: Open. Compare perfect shared load with realistic stale load using the same residency stream. Separate loss from stale residency, stale load, duplicate reservations and deterministic tie breaking; otherwise the oracle attacks the wrong mechanism.
7. Correctness: Narrows. N6 shows cache-event identity, publication and visibility can be wrong before the policy acts. Establish event-state validity first; cache misses are performance failures, and a route to a worker without KV must safely recompute.
8. Feasibility: Open for live validation. Mac simulator is feasible; four GPU backends and credible prefix traces are unconfirmed. Simulated policy wins need live calibration, not a generic step-time constant.
9. Relevance: Survives. L1717, L1718, N5 and N6 show active production engineering pressure around replicated routing and state.
10. Scoop risk: Narrows. N7 shows cross-replica APIs and routing observability are already moving. A generic replica-sync implementation is not a durable contribution; quantify the residual stochastic control problem.

**New sources:** N4, N5, N6 and N7 below. N5 may duplicate an existing ledger row under a different title; check URL before importing. Do not double-count independent evidence.

**Queries run:** `"Dynamo" "prefix" "herding" router temperature`; `site:github.com llm-d LMCache "routing" replicas prefix`; `load balancing affinity stale information bounded load consistent hashing cache power two choices`; `"prefix" "herding" "Gateway" inference routing`; `site:github.com/kubernetes-sigs/gateway-api-inference-extension replica active passive herding`.

**What would change my mind:** A realistic prefix trace with verified residency events shows a substantial prefix-stage loss after tuned temperature and bounded-load hashing, and a policy recovers it across independently chosen skew and sync delays. Report served cached tokens and TTFT separately: routing to one warm backend can preserve hit rate while destroying TTFT, so hit-rate loss is not necessary for herding.

**Compute:** Readiness: runnable now for simulation, blocked on compute for calibrated serving. Local screening: Mac discrete-event model, modest traces within 16GB. Ideal: one 4-8-H100-SXM node (80GB/device), 256GB host RAM requested, independent engine processes, CPU router replicas, controlled network delay; optionally two nodes to validate delay realism. Lower-resource: four smaller single-GPU replicas with a small model; preserves affinity/load coupling but not large-model prefill cost. Estimate: 1-3 CPU days of simulation and 20-80 GPU-hours including calibration, high uncertainty. Access: simulator confirmed; GPU allocation and suitable public prefix trace must be secured, no booking authorized.

## C7'. Cost of batch-invariant decode under expert parallelism, by component

**Shortest rejection:** Batch-invariant MoE serving already exists, and order-independent summation is an established HPC primitive; measuring their component costs is not a new correctness mechanism. No whole-card rejection sticks because the opened evidence does not show whether EP4-EP8 combine cost is already below the card's 10% line.

**Attacks**

1. Novelty: Narrows. N8 ships batch invariance alongside MoE EP/EPLB; L1531 addresses deterministic dispatch. The remaining claim is cost and a demonstrably faster combine, not first deterministic EP.
2. Adjacent work: Narrows. N9 already supplies order-independent summation. A new reduction needs a GPU/interconnect-specific performance insight beyond porting a reproducible accumulator.
3. Combination: Open. Accumulator width and arithmetic can increase wire bytes and destroy overlap. No opened source settles whether those costs beat fixed ordering for a small top-k expert combine.
4. Simplicity: Open. Benchmark current deterministic mode and a fixed-order gather/combine before building an order-independent algorithm. The vLLM and FlashInfer PR fetch failures leave those exact current implementations unchecked in this review.
5. Scale: Open. EP4-EP8 intra-node says nothing about wide-EP cross-node behavior. Do not generalize one-node results to network-dominated serving.
6. Oracle: Open. Free combine is the appropriate bound: if removing combine entirely saves less than the heuristic 10%, stop. The ledger's assumed combine fraction is not a measurement.
7. Correctness: Narrows. Invariance must cover expert assignment, grouped arithmetic, router ties, EPLB remapping, graph shapes and sampling. N8 separates deterministic sampling from batch invariance; do the same in the test contract.
8. Feasibility: Open, resource blocker. Four or eight GPUs needed; no evidence this is unattainable within a year, but no confirmed month-one path either.
9. Relevance: Survives. N8's shipped feature and L1531's active implementation establish demand; they do not establish a large performance problem.
10. Scoop risk: Narrows. N8 and L1531 make a correctness-only contribution weak. Reopen FlashInfer EP follow-up before investing.

**New sources:** N8 and N9 below. ReproBLAS project page failed; the Berkeley technical report was successfully opened instead.

**Queries run:** `"batch invariant" "expert parallel" DeepEP deterministic 2026`; `reproducible parallel floating point summation ReproBLAS order independent reduction`; `site:github.com/deepseek-ai/DeepInfer batch invariant`.

**What would change my mind:** Measured deterministic-mode slowdown exceeds 1.1x at EP4-EP8, combine dominates the excess, and a reproducible reduction beats fixed ordering after wire volume and overlap costs. Require bitwise equality across batch companions, rank placement and EPLB changes, with a defined hardware/dtype scope.

**Compute:** Readiness: blocked on compute. Blocker: one Colab GPU and the M5 cannot establish distributed combine cost. Local screening: reduction error/correctness tests and wire/arithmetic accounting only. Ideal: one 8-H100-SXM node, 80GB each, NVLink, 512GB host RAM requested, Qwen3-30B-A3B with fixed precision and backend. Lower-resource: four GPUs preserve EP4; EP2 cannot establish the claimed EP4-EP8 effect. Estimate: 40-160 GPU-hours for repeated stock/deterministic/component runs and invariance stress tests, high uncertainty, excluding kernel development. Access: unconfirmed; secure a four-GPU allocation in month one or retain as resource-blocked.

## C12'. Does speculation's break-even batch move with EP degree?

**Shortest rejection:** This is the EP axis added to an existing ten-model batch sweep and expert-union model, with the qualitative EP prediction already stated in MoESD. No rejection sticks against a genuinely predictive EP communication model, because the opened studies do not validate that model across EP degree.

**Attacks**

1. Novelty: Survives. L1811 covers batch/overlap and L1815 predicts EP behavior; neither opened source answers the EP1-to-EP8 break-even sweep.
2. Adjacent work: Open. Searches for collective-amortization/speculation produced MoE serving material rather than an opened HPC result settling this coupling. A dedicated HPC search remains needed; do not claim high gap confidence.
3. Combination: Narrows. Expert union plus an all-to-all byte term is an obvious starting model. The research core must explain latency, message packing, overlap and per-rank skew where that additive model fails.
4. Simplicity: Open. Compare a per-EP empirically tuned static threshold against the model. A static EP1 threshold is a deliberately weak baseline if EP8 changes capacity.
5. Scale: Open. N10 explicitly warns that large-batch acceptance and joint speculation/EP/DP validation are limited. One node may not represent wide-EP deployment.
6. Oracle: Open. A moving crossing alone has no serving benefit. Bound regret against the oracle choice of speculation on/off (and draft length) over actual batch traces; a 20% prediction error near a flat crossing may be practically irrelevant.
7. Correctness: Open. Verify exact speculative acceptance and sampling semantics under the selected EP backend; pin acceptance distribution or replay drafts to distinguish communication effects from different accepted lengths.
8. Feasibility: Open, resource blocker. EP1 screening exists in principle; an 8-GPU node is required for the stated sweep, access unconfirmed.
9. Relevance: Survives. N10 provides current engine recipes and concrete limitations for speculation with EP. This supports relevance, not the numerical Qwen3 claim.
10. Scoop risk: Narrows. L1811 is October 2026 and L1815 already names the hypothesis. A one-model sweep is especially vulnerable; require held-out EP/model prediction.

**New sources:** N10 below.

**Queries run:** `"speculative decoding" "expert parallelism" break even batch 2026`; `"speculative" "EP8" "batch" SGLang 2026`; `speculative decoding expert union all to all EP degree break even batch 2026 November`. Opened both relevant arXiv models and the current SGLang cookbook.

**What would change my mind:** An EP1/EP2-calibrated model predicts held-out EP4/EP8 decisions and materially reduces oracle regret against tuned static thresholds. Hold total requests and requests per rank as separate axes: increasing EP changes hardware count and aggregate work, so a per-rank crossing alone is not a clean causal result.

**Compute:** Readiness: blocked on compute. Local screening: model accounting on Mac; EP1 only on a sufficiently large CUDA GPU, not guaranteed by generic Colab access. Ideal: one 8-H100-SXM node, 80GB each, NVLink, 512GB host RAM requested, fixed precision/backend and same physical node for all EP degrees. Lower-resource: EP1/EP2/EP4 on four GPUs screens movement but cannot validate EP8 or cross-node scaling. Estimate: 80-320 GPU-hours for batch/EP/draft sweeps plus repeats and profiling, high uncertainty; the card's 20-40 GPU-hours looks optimistic if interpreted as total device-hours. Access: eight-GPU access unconfirmed, obtain institutional allocation before the first decisive month.

## C13'. Online control of encoder offload under drifting multimodal load

**Shortest rejection:** EAServe already exposes and tunes the ratio and adapts its runtime; replacing an offline setting with ordinary feedback control needs evidence of a new control difficulty. The card also conflates EAServe's remote-prefill fraction with encoder placement, so its two-GPU test may not preserve the mechanism it proposes to extend.

**Attacks**

1. Novelty: Narrows. L1820 already controls remote PREFILL from encode GPUs, with online batching/SM partitioning but offline s. Choose this actuator or actual encoder placement before claiming a gap; they are different questions.
2. Adjacent work: Narrows. N11 already uses runtime workload/bandwidth feedback for adaptive offloading. A controller over a scalar s is not by itself novel; identify cache hysteresis, delayed signals or shared-resource interference that defeats ordinary feedback.
3. Combination: Open. L1820 documents coupling among batch bound, SM split and s. Freezing two knobs while optimizing one may create artificial gains; compare against its full runtime rather than a fixed-ratio toy implementation.
4. Simplicity: Open. Best fixed s is insufficient. Add queue-length routing or a slowly updated lookup table with hysteresis, plus L1821's colocated encoder. No opened evidence says these lose.
5. Scale: Open. L1821 establishes workload/topology dependence, not online-control upside under real drift or cache reuse. Need realistic burst duration relative to queue drain and controller response.
6. Oracle: Open. A sequence of isolated steady-state per-window optima is not an achievable oracle: queues and caches carry over windows. Replay one continuous trace with backlog and switching costs. Kill if its gain over reactive routing is under a heuristic 5%.
7. Correctness: Narrows. Changing prefill destination per request need not move encoder cache or rebuild topology. Ownership/cache migration is a different problem and cannot be imported as difficulty unless the chosen actuator actually requires it.
8. Feasibility: Open, resource blocker. Two GPUs can test local-versus-remote work only with a carefully changed layout; L1820 keeps decode on a separate GPU. Its faithful local-encode/prefill, remote-prefill, dedicated-decode topology needs at least three devices.
9. Relevance: Survives. L1820 and L1821 establish production-facing EPD placement and balancing concerns; burst/caching distributions remain a data dependency.
10. Scoop risk: Narrows. EAServe already adapts multiple runtime knobs, NVIDIA ships placement guidance, and online estimation is a natural extension. A generic online/offline comparison is weak.

**New sources:** N11 below. ModServe's DOI fetch failed and is not treated as evidence against novelty.

**Queries run:** `"encoder offload" multimodal online EAServe 2026`; `multimodal disaggregated inference online offload adaptive scheduler 2026`; `"EAServe" online adaptive offload ratio controller`; `site:github.com/ai-dynamo/dynamo encoder offload online demand driven 2026`; `online control offloading queue length hysteresis edge cloud adaptive scheduling`.

**What would change my mind:** A precisely defined remote-prefill actuator, continuous trace oracle, and strong reactive baseline reveal a substantial cache/interference-driven gap; a controller closes it across unseen burst timescales without violating TTFT SLO. If the actuator is actually encoder placement, rewrite the model and compute plan before testing.

**Compute:** Readiness: blocked on compute and exact topology definition. Local screening: CPU trace/control model on the Mac, one-GPU colocation profiling on Colab; neither validates remote scheduling. Ideal: one 4-H100-SXM node (80GB each), NVLink, 256GB host RAM requested, with encode/local-prefill, remote-prefill and dedicated decode roles; later heterogeneous encoder GPU validation if claiming placement economics. Lower-resource: three GPUs for faithful EAServe-style separation; two GPUs can screen a modified aggregated remote backend but cannot establish the original separated pipeline's control result. Estimate: 30-120 GPU-hours for steady profiles, continuous traces and repeats, high uncertainty from model/media mix. Access: multi-GPU allocation and bursty multimodal trace unconfirmed; settle both in month one without purchasing compute.

## New opened sources, with limits

N1 (C4'): **[Core] Explicitly manage torch CPU threads in workers**, 2026, vLLM GitHub PR #49919, https://github.com/vllm-project/vllm/pull/49919. Quote: “Clamp for startup, single thread for serving.” Proves a merged host-thread fix and identifies OpenMP contention as the structured-decode regression's cause. Does not prove every current structured workload is within 3%.

N2 (C4'): **llgtrt: TensorRT-LLM server with Structured Outputs (JSON) built with Rust**, year not stated on opened README, GitHub, https://github.com/guidance-ai/llgtrt. Quote: “comes mostly from apply masking kernels on the GPU”. Proves an existing CPU-overlap/GPU-mask path with claimed typical 1-3% overhead. Does not prove the vLLM/SGLang grid or a current matched benchmark.

N3 (C4'): **Structured Outputs and Tool Calling**, year not stated, AWS Neuron Documentation, https://awsdocs-neuron.readthedocs-hosted.com/en/v2.34.0/vllm-neuron/docs/design/vllm/structured-outputs-and-tool-calling.html. Quote: “Structured output adds virtually no per-token overhead.” Proves another implementation decomposes mask compute/transfer and reports negligible overhead in its setting. Does not prove short CUDA decode-step behavior; the documented forward pass is much slower.

N4 (C5'): **Revisiting Consistent Hashing with Bounded Loads**, 2021, AAAI copyright printed on paper, https://cdn.aaai.org/ojs/16517/16517-13-20011-1-2-20210518.pdf. Quote: “Dynamic load balancing lies at the heart of distributed caching.” Proves neighboring work addresses balance with cache/object placement. Does not prove stale prefix-event inference routing performance.

N5 (C5'): **EPP: Support Active-Active HA**, 2025, Gateway API Inference Extension GitHub issue #1406, https://github.com/kubernetes-sigs/gateway-api-inference-extension/issues/1406. Quote: “This will require some experiments to quantify the impact.” Proves maintainers anticipated stateful multi-replica degradation and discussed 3/5-replica tests. Does not isolate prefix-stage herding. May already be ledger L1719/L1720 under another title.

N6 (C5'): **[Tracking][MP] Native KV events: scheduler-side subscription, engine-native identities, vLLM + SGLang**, 2026 (body checks dated November 23), LMCache GitHub issue #5932, https://github.com/LMCache/LMCache/issues/5932. Quote: “Dynamo/llm-d SGLang host-tier routing cannot see LMCache at all.” Proves event visibility/identity is an active confound and roadmap. Does not measure herding with correct shared events.

N7 (C5'): **llm-d-router/RELEASE-NOTES.md**, 2026 entries, GitHub, https://github.com/llm-d/llm-d-router/blob/main/RELEASE-NOTES.md. Quote: “The EPP configuration API is available as `llm-d.ai/v1`.” Proves current cross-replica configuration and predicted-versus-delivered prefix metrics exist. Does not prove active-active routing quality or exact consistency semantics.

N8 (C7'): **DeepInfer: High-performance, large-scale inference framework for DeepSeek models**, 2026 dated news entries, GitHub, https://github.com/deepseek-ai/DeepInfer. Quote: “keep model results identical across different batch compositions.” Proves a current engine exposes batch invariance alongside EP/EPLB and separately specifies deterministic sampling. Does not quantify the incremental cost at EP4-EP8 on Qwen3.

N9 (C7'): **Efficient Reproducible Floating Point Summation and BLAS**, 2015, UC Berkeley Technical Report UCB/EECS-2015-229, https://www2.eecs.berkeley.edu/Pubs/TechRpts/2015/EECS-2015-229.html. Quote: “independent of the order of summation”. Proves reproducible accumulator/reduction is an established primitive; the report describes one reduction with a six-word accumulator and nonzero arithmetic cost. Does not establish a fast low-precision GPU MoE combine.

N10 (C12'): **Kimi-K3**, year not stated as publication metadata (current recipe includes November 2026 images), SGLang GitHub cookbook, https://github.com/sgl-project/sglang/blob/main/docs/cookbook/autoregressive/Moonshotai/Kimi-K3.mdx. Quote: “Acceptance thins at large batch”. Proves explicit current recipe caveats on speculation/EP/DP scaling. Does not measure Qwen3's EP-degree break-even or supply a predictive model.

N11 (C13'): **Energy-Aware Adaptive Offloading of Soft Real-Time Jobs in Mobile Edge Clouds**, 2021, arXiv, https://arxiv.org/abs/2102.05504. Quote: “runtime offloading decisions based on system feedback”. Proves feedback-based workload/bandwidth-aware offloading is old. Does not solve multimodal encoder-cache interference or EAServe's coupled runtime.

N12 (all compute plans): **H100 GPU**, year not stated, NVIDIA product specifications, https://www.nvidia.com/en-us/data-center/h100/. Quote: “GPU Memory” table lists “80GB” for H100 SXM. Proves requested device memory and 900GB/s NVLink specification. Does not guarantee access, achieved bandwidth or proposed host RAM; host RAM above is a requested configuration, not a vendor specification.

## Retrieval failures and coverage limits

- vLLM PR #45683 and FlashInfer PR #9283 returned internal access errors on direct retrieval/retry. Their ledger claims were read but are not independently accepted as fetched evidence in this review. Reopen before concluding their performance or EP scope.
- ReproBLAS project site failed; N9 is the successful primary replacement.
- ModServe DOI https://doi.org/10.1145/3772052.3772254 failed. Its search result is not cited as evidence; reopen primary full text for C13' novelty.
- Delethink OpenReview PDF https://openreview.net/pdf?id=3As6AQ9ELI redirected to a browser verification challenge. Its apparent throughput/context result remains unverified and C3' novelty needs that check.
- SGLang Amazon Ergo support blog failed retrieval. The search excerpt about grammar-mask GPU idle reduction is not evidence used here.
- Repository searches covered vLLM, SGLang, TensorRT-LLM, Dynamo, llm-d, LMCache, FlashInfer, DeepEP and Gateway API Inference Extension, but not an exhaustive per-candidate audit of every project's open PR. Adjacent-work searching is weakest for C3' queueing and C12' HPC. Those attacks remain Open, explicitly lowering confidence.
- No benchmark ran because this task is a read-only review and the lab requires a prediction before experiments. Resource estimates are reviewer planning ranges, not measurements or booked allocations.

## Ranking: strongest to weakest thesis candidate

1. **C5'**: strongest live systems conflict and CPU oracle path; must beat temperature and bounded-load hashing with correct cache events.
2. **C12'**: plausible predictive systems result from EP communication coupling; hardware blocked and a one-model parameter sweep would be too small a contribution.
3. **C13'**: real control coupling and manageable eventual scale, but actuator/topology confusion and strong reactive baselines must be resolved first.
4. **C3'**: cheapest decisive experiment and clear measurable quantity, but high risk of confirming elementary residency accounting without a mechanism.
5. **C7'**: real distributed numerical issue, but correctness primitives and shipped engine features already exist; upside and eight-GPU access are unknown.
6. **C4'**: best concrete regression has an upstream root-cause fix, existing paths claim small overhead, and the remainder is most likely engineering profiling.
