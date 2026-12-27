# R17 · Interactions and conflicting results

The deployment question is whether a second optimization changes which parallel layout wins. A gain over a weak default does not establish that. Compare the best independent settings with a joint policy at the same device budget, workload, output quality and latency target.

## D · Interaction and composition

### D1. Price a draft branch by where its experts live · mechanism opportunity

**Question.** At fixed expert-parallel (EP) width, does selecting draft branches by predicted extra time on the slowest rank beat selecting by extra distinct experts at the same output distribution and TPOT target?

**Evidence.** [L171](https://arxiv.org/abs/2610.38981), p.2: "MoE layers account for only 33% of forward-pass time despite representing 67% of model weights" for Qwen3-30B FP8 at batch 1 on H100. [L228](https://arxiv.org/abs/2608.13057), Fig. 6 and §4, shows why the cost of more work on one EP rank depends on occupied kernel tiles. Two branches touching the same number of new experts can put them on an idle rank or extend the slowest rank's work. The rank can change each layer.

**Search and decision.** `expert parallel speculative decoding tree pruning slowest rank` and `"expert parallelism" "speculative decoding" expert rank straggler verification` found [EVICT](https://arxiv.org/abs/2605.00342) §3.2.3 (profile by tree size), [EcoSpec](https://arxiv.org/abs/2607.12696) Eq. 8 (additional experts along the path) and [Routing the Speculation](https://arxiv.org/abs/2612.32635) §§5-6 (coalesced batch footprint, even tested against busiest-expert load). The last explicitly leaves "multi-GPU expert-parallel serving" for future work (p.13). A drafter needs the physical placement map only if equal-footprint choices have materially different costs after batching.

**Oracle.** Unknown for EP. For scale only, eliminating the entire MoE portion of the L171 pass would give `1/(1 - 0.33) = 1.49` times the original rate. This is neither an EP bound nor a prediction for accepted tokens.

**Smallest test / kill.** Use a pair of NVLink H100s, Qwen3-30B, identical draft trees and two balanced permutations of expert placement. Hold replica routing fixed. Replay candidate subsets with matched expected acceptance and footprint. Compare the sum of per-layer maximum rank times, then actual committed tokens/s including prediction and graph dispatch. Use future routes only for an oracle, then a causal predictor. Kill if permuting ownership does not change the best subset, or the causal policy ties the stronger of coalesced-footprint and profiled-size selection. Never prune target experts.

### D2. Choose TP width with pressure-triggered KV precision · evidence gap

**Question.** Does reducing KV precision only during bursts move the best layout for long-output 32B serving from pairs of tensor-parallel GPUs to independent replicas at fixed quality, TTFT and TPOT limits?

**Evidence.** [L88](https://arxiv.org/abs/2605.19775), pp.3, 7-8, Fig. 7: the reasoning sample has 45% of outputs above 5,000 tokens. On eight 141 GB H200s the 32B weights fit on each GPU, but the paper attributes the DP penalty to preemptions. Elapsed times: DP8 857 s, TP8 686 s, DP4 with TP2 484 s. The claim that "the benefit of TP arises primarily from released KV capacity" deserves a causal test. [L381](https://arxiv.org/abs/2602.22593) §6.1 and Fig. 9 uses 64-512 output tokens in synthetic bursts and reports peak generation rate, not time to finish a reasoning workload. Its favorable DP result does not establish the opposite mechanism.

**Search and decision.** `tensor parallelism data parallelism crossover KV cache quantization compression FP8 long reasoning inference preemptions` found [L75](https://arxiv.org/abs/2608.23962), Fig. 2, which sweeps two alternatives in a simulator ("no crossover was found"), and [Downshift](https://arxiv.org/abs/2612.18060), pp.1, 7-9, which changes running requests from INT8 to INT4 or lower on demand. Its single-H200 evidence is for Qwen3-8B. A fleet could avoid TP synchronization if only the replicas under pressure need to compress. Static low precision, admission limits or routing to the least loaded replica could suffice.

**Oracle.** L88's idealized pre-runtime memory arithmetic: `141 - 64 = 77 GB` per independent replica versus `141 - 64/2 = 109 GB` per TP2 rank. At fixed fleet size with evenly sharded KV, DP needs `109/77 = 1.42` times the effective capacity to match uncompressed TP2. Halving bytes for a fraction `f` of KV requires `1 - f/2 = 77/109`, or about 59% demoted. This is a storage threshold, not a speed estimate. TP2 can compress too.

**Smallest test / kill.** One NVLink H200 pair, same 32B weights, DP2 vs TP2, each with tuned admission, fixed precision and adaptive precision. Match per-GPU offered load, vary only output tails, and record preemptions, task accuracy and goodput including verification. First equalize usable KV tokens by capping the larger pool. Kill the capacity explanation if TP2 still wins by the same margin without preemptions. Kill the joint policy if the layout never flips or static precision matches it at equal quality.

### D3. Choose which EP ranks to retire by the prefixes that will return · mechanism opportunity

**Question.** At a fixed shrink deadline, can choosing departing ranks and idle-session destinations together reduce next-turn p99 TTFT without worsening active TPOT or delaying GPU release?

**Evidence.** [L1](https://arxiv.org/abs/2610.18451), p.8, chooses targets by state, queue and KV occupancy, "then drains requests or migrates their state" while moving missing experts. Its Qwen3-30B EP8 to EP4 contraction takes 4.21 s (Fig. 10). Equal occupancy can hide different sets of unique, soon-returning prefixes. [L392](https://arxiv.org/abs/2612.26085), Fig. 3, shows why pushing everything to a warm surviving rank is risky: the two hottest ranks absorb 52.3% of long stalls.

**Search and decision.** `elastic expert parallel vLLM preserve prefix cache cold scale down` and `"elastic EP" "prefix cache" scaling namespace SGLang` found [L139](https://vllm.ai/blog/2026-10-19-elastic-ep-near-zero-downtime), [SGLang's Mooncake scale-down change](https://github.com/sgl-project/sglang/pull/58644) and [its KV-preserving drain proposal](https://github.com/sgl-project/sglang/issues/57723). The proposal already prioritizes idle sessions but says "The two transfer columns are emulated." Its worker is already chosen. A controller should trade the cost of moving experts against the return value of unique prefixes only where the runtime permits equivalent KV reuse across layouts.

**Oracle.** Unknown on EP. In the proposal's emulation with eight 32K sessions and 30 s warning, pushing versus lazy retrieval saves `7.74 - 0.82 = 6.92 s` of recovery p99 at 10 Gbps but only `0.77 - 0.61 = 0.16 s` at 100 Gbps. Those are single-run alternatives on a 4090, not additional savings from rank selection. The warning alone exceeds L1's whole contraction.

**Smallest test / kill.** Shrink one H20 node from EP8 to EP4 under matched active load. Swap hot and cold idle prefixes between otherwise identical ranks. Compare occupancy-based retirement plus urgency-first push, lazy shared-store fetch and joint retirement at the same deadline. Charge expert transfers, admissions and any prefix reconstruction. Verify cache hits against recomputation under the new topology. Kill if compatibility rules invalidate all retained prefixes, if shared storage hides the misses or if the best survivor set is insensitive to return order.

### D4. Shard according to shared reads, not logical context length · mechanism opportunity

**Question.** When requests share most of their history, does combining their prefix reads lower the optimal decode context parallelism (DCP) degree even after physical cache deduplication?

**Evidence.** [L138](https://vllm.ai/blog/2026-08-07-decode-context-parallelism) §§2.2, 4.1 shows a capacity win on eight B200s with Kimi K2.6: TP fills its KV pool at 64 outstanding requests. DCP shards KV but exchanges queries and partial results. [L407](https://arxiv.org/abs/2611.04401) §5 and Fig. 14 schedules work over evenly sharded history with preloaded KV. A cache hit avoids prefill. It need not prevent the decode kernel from fetching the same tile for every query.

**Search and decision.** `decode context parallel prefix sharing load balancing` and `"prefix sharing" "decode context parallelism" kernel cascade attention` found [CoDec](https://arxiv.org/abs/2505.17694), p.1, and [TensorRT-LLM cascade attention](https://github.com/NVIDIA/TensorRT-LLM/pull/14396), Design. The latter packs beams for the prefix and processes private suffixes separately. If shared reads collapse, a collective priced per query may cost more than the remaining reads it saves. An engine might choose narrower groups for repeated prompts and wider ones for private histories.

**Oracle.** The cascade design's example has 16 beams, 1,000 shared tokens and 10 private tokens each. Ideal KV token reads per head fall from `16 × 1,010 = 16,160` to `1,000 + 16 × 10 = 1,160`, about 14-fold. This counts neither attention arithmetic nor communication. The number of distinct physical tokens stays fixed.

**Smallest test / kill.** Two H100s, fixed TP2, a single-KV-head attention layer, DCP off/on and grouped reads off/on. Use identical page aliasing in both kernel paths, then vary shared fraction at fixed logical length and batch while both layouts fit. Measure actual HBM bytes, merge time and step time in a full model before recommending a layout. Kill if the ordinary kernel already gets the same reuse, or if grouped reads leave the preferred degree unchanged.

## E · Contradictory findings

### E1. When should decode move expert weights? · understanding gap

**Question.** Does predictive weight movement still outperform routing among resident replicas under sudden workload shifts when both use the same time-based dispatch objective and KV budget?

**Evidence.** [L217](https://arxiv.org/abs/2606.04101) §3 says decode imbalance is "largely diluted by memory access latency" to justify targeting prefill. That is not a controlled decode result. [L218](https://arxiv.org/abs/2512.09277) Fig. 5 and §VI-A: Qwen3-30B on eight 40 GB A100s, InstructCoder, at most batch 32 per GPU. Increasing EPLB replication to 1.5 times raised activated experts by nearly 30%, decode latency by 14% and **lowered** overall throughput by 10%. [L213](https://arxiv.org/abs/2602.00509) §6.1 and Figs. 7-10 instead uses GPT-OSS-120B, EP8 on Hopper with 900 GB/s NVSwitch, batch 512 to 1,536 per rank. It reports up to 1.26 times the throughput of **one-shot** EPLB over the first 500 steps. At batch 768 per rank the authors show split transfers hidden behind other work. Cyclic slots also leave more room for KV. These results change workload, placement freshness and time available to hide transfers together.

**Search and decision.** `decode MoE expert token load balancing crossover METRO PROBE UltraEP` and `"expert parallel" decode predictive expert weight prefetching TEMPO PROBE MoonEP` found [L228](https://arxiv.org/abs/2608.13057), Fig. 6 and p.17. It answers the simpler dispatch question below. On its anonymized eight-GPU Testbed B at 128 tokens per rank, MoonEP costs 528-829 microseconds versus 95-107 for DeepEP dispatch plus combine. This is a library comparison on a DeepSeek-V3 shape, not L213's lookahead pipeline. The decision is whether to reserve copy bandwidth and predictor state or just refresh resident routing.

**Oracle.** Unknown versus current routing. Even the favorable L213 comparison translates to `1 - 1/1.26 = 20.6%` less time at equal work. On L228's separate benchmark the smallest gap between the ranges is `528 - 107 = 421 microseconds` to hide or recover per call. Do not subtract one result from the other.

**Smallest test / kill.** One eight-H200 node, GPT-OSS-120B EP8, replay Code then Chinese as in L213 Fig. 8 alongside a stationary control. Hold total replica space, useful KV capacity and TPOT limit fixed. Sweep batch from the small decode regime through L213's range where feasible. Cross resident versus movable weights with a common tile-time dispatcher, then give the mover perfect next-layer routes. Measure exposed transfers and full-step tails including the first steps after each shift. Kill if even perfect foresight cannot beat refreshed resident placement within the latency limit, or prediction erases its gain.

### E2. Can sequence sharding cut batch 1 decode latency across hosts? · understanding gap

**Question.** With dense layers confined to local TP8 and the request already fitting one host, can an unpadded query plus a tree merge make two-host decode faster than one host at 128K context?

**Evidence.** [L132](https://arxiv.org/abs/2411.01783) §4, Tables 7-8: FP8 Llama3 405B on H100 hosts, batch 1. Adding a second TP8 host with context parallelism cuts TTFT from 42,010 to 21,042 ms but raises decode step time from 46.26 to 60.23 ms. The implementation "pads the number of queries" and circulates queries before exchanging partial outputs. [L399](https://arxiv.org/abs/2408.04093) §6.1 and Fig. 3 reports almost eightfold at 5.12M tokens on 128 H100s over "our own Ring Attention execution times". Both use Flash Attention 2 locally in that comparison of 16-head attention blocks. Beating a distributed ring does not imply beating one host. [L280](https://raw.githubusercontent.com/NVIDIA/TensorRT-LLM/main/docs/source/blogs/tech_blog/blog22_Helix_Parallelism_Scaling_Multi_Million_Token_Decoding_with_KV_Cache_Sharding.md) instead reports better interactivity for DeepSeek-R1 at 1M on GB300 NVL72. Neither is the same model, network or baseline.

**Search and decision.** `decode context parallelism batch one ring padding merge KV sharded decode` and `Decode Token Parallelism cross-node DCP local TP8 balanced layer block placement` found [L407](https://arxiv.org/abs/2611.04401) §7 and Fig. 14 (one H100 node, mixed serving) and [L501](https://arxiv.org/abs/2611.13293) §§5.1, 6. L501's DCP expands dense TP across four or eight hosts because "DCP reuses the TP group"; localizing dense collectives with sharded sequences is future work. If local TP cannot rescue batch 1, use extra hosts to accelerate prefill, or for capacity, without promising faster decode.

**Oracle.** L132 Table 8: single-host attention takes 38.9 microseconds. A half-context local op takes 22.0, leaving only `38.9 - 22.0 = 16.9 microseconds` for all exposed communication and merging per layer. Their full pass-Q takes 157.7. Even deleting the second padded query cannot by itself close that gap.

**Smallest test / kill.** Two eight-H100 hosts with RDMA. First replicate the query and measure just the exact partial-output reduction at the L132 head shape. If it cannot fit the budget even with free query distribution, stop. Otherwise compare local TP8, padded pass-Q, unpadded pass-Q and unpadded tree merge with identical local attention and dense kernels. Preload the same KV and charge all inter-host synchronization. Kill if step time stays above local TP8. Report the cost of the extra host separately.

### E3. Which signal should override cache affinity? · measurement opportunity

**Question.** After matching free-page admission and prefix visibility, does increasing EP coupling make a router profitably abandon a warm rank earlier than it should for independent replicas?

**Evidence.** [L511](https://llm-d.ai/blog/kvcache-wins-you-can-see), Results and benchmark setup: eight independent pods using 16 H100s, 150 customers sharing 6,000-token contexts, total cache demand 73% of fleet capacity. Precise scheduling gives p90 TTFT 0.542 s against random 92.551 s. [L392](https://arxiv.org/abs/2612.26085) §6 and Fig. 3: GLM-5.3 on three prefill and two decode H200 nodes, 16 attention ranks coupled by EP16. In production trace replay SMG cuts logical KV transfer by 53% and median TTFT by 9% versus token balancing, yet p99 rises from 24.7 to 41.1 s. The gateway counts requests and does not check room for the prompt. These are different percentiles, alternatives and kinds of avoided work: prefill versus transfer.

**Search and decision.** `prefix affinity DP attention routing coupled decode ranks saturation token routing cache-aware EvoDP vLLM llm-d` found [L512](https://llm-d.ai/blog/sticky-until-saturated-token-aware-routing), Calibration (pending uncached prefill work on TP2 replicas), and L392 §6.3. EvoDP already adds capacity admission, spill and bounded replicas. Its Fig. 12 shows spreading a fixed episode cuts first-dispatch readiness spread from 539 to 430 microseconds. [L391](https://arxiv.org/abs/2605.06113), App. A.3, distinguishes independent endpoints from synchronized execution. The unresolved decision is whether to track peer delay in addition to local backlog once all requests fit.

**Oracle.** In L392's episode the measured difference is `539 - 430 = 109 microseconds` per first dispatch, not a saving on every layer. The `41.1 - 24.7 = 16.4 s` tail regression includes allocation stalls. The tail gain left after a capacity check is unknown.

**Smallest test / kill.** On one NVLink node use a small MoE that fits a single GPU. Replay identical multi-turn arrivals with independent replicas, then coupled EP groups, with equal per-rank KV caps, common prefix index, same prefill path and measured local service curves. First exclude allocation stalls by construction. Sweep the affinity override threshold against a page-safe, calibrated backlog router, measuring p99 TTFT, TPOT, bytes and peer wait. Reintroduce pressure separately. Kill if one normalized threshold wins throughout, or if the reversal follows only free pages or index accuracy.

### E4. Is a separate draft machine buying anything beyond a better verifier? · evidence gap

**Question.** On an Apple Silicon cluster where the target also fits locally, does reserving a node for drafting lower request completion time more than using it for target layers once both paths use the same optimized verifier and clock policy?

**Evidence.** [L114](https://arxiv.org/abs/2610.31479) p.7, Fig. 6: on M2 Pro and M3 Ultra, 100 conversational prompts averaging 1,776 tokens and short replies, all six methods lose decode throughput with 4-bit Qwen3-4B. Yet Table 4 of the same paper moves Qwen3-8B with a 0.6B draft at depth 7 from 0.99 to 1.13 times plain decode by changing the verification kernel. [L92](https://arxiv.org/abs/2612.03838) pp.8-12, Fig. 5 and Table 4 instead uses a dense 27B 8-bit target, six M4 minis in TP2 with three pipeline stages, a dedicated 0.8B drafter, Thunderbolt and a keep-warm policy. On Pub40-128, pooled means are 4.59 tokens/s for the six target ranks and 11.24 with the draft node at depth 4. This comparison adds a processor. Comparing against seven pipeline stages changes the target layout too, and p.10 reports only 21/40 identical greedy sequences across target layouts.

**Search and decision.** `speculative decoding Apple Silicon MiniMesh pipeline llama.cpp MLX single device throughput crossover draft M4 distributed baseline` returned L92. Its matched clock traces and L114's kernel control make clock state, model size and verifier efficiency stronger first explanations than network savings alone. A cluster owner must decide whether a spare device is worth dedicating to drafts.

**Oracle.** L92 p.12 isolates a 22-layer stage: at one input token its 44 reductions total 7.86 ms versus 9.59 ms at five. If all five positions commit, the reduction saving is at most `5 × 7.86 - 9.59 = 29.71 ms` for that stage. Completely removing reductions at one token would save only `7.86/66.68 = 11.8%` of measured stage time. Most of the possible saving comes from reusing target computation and memory traffic, not this link alone.

**Smallest test / kill.** Two M4 minis connected by Thunderbolt, a locally fitting 4-bit 8B target and 0.6B draft. Compare plain local, colocated draft, remote draft and target split with colocated draft. Match verifier, clock policy, prompts, output length and total machine budget. Use forced identical token paths for timings, then free generation to report acceptance, answer agreement, completion time and energy. Kill if optimized local verification or using both devices for the target wins across chat and predictable tasks. Restrict conclusions to models that fit.

## Closed

| Question to retire | What the source actually settles |
|---|---|
| D: Should a tree picker consider expert activations at all? | [EcoSpec](https://arxiv.org/abs/2607.12696), Eq. 8, explicitly charges additional experts. [Routing the Speculation](https://arxiv.org/abs/2612.32635), §§5-6, measures the coalesced footprint under varying load and tests alternative predictors. D1 needs physical placement to change the choice. |
| D: Can a runtime shrink EP, and has anyone proposed moving idle prefixes before shutdown? | [Mooncake scale-down](https://github.com/sgl-project/sglang/pull/58644) merged. [The drain proposal](https://github.com/sgl-project/sglang/issues/57723) already compares urgency-first push to lazy recovery. These are separate results, not evidence of joint deployment. |
| E: Is the memory-to-compute crossover for fixed expert dispatch policies itself missing? | [L228](https://arxiv.org/abs/2608.13057), Fig. 6, already maps the winning policy by batch and replication with a fitted time model. A repeat of the token-versus-expert sweep is weak. The moving-weight comparison in E1 changes the resource being scheduled. |
| E: Must a router choose between cache hits and overload protection? | [L512](https://llm-d.ai/blog/sticky-until-saturated-token-aware-routing) overrides affinity at saturation. [L392](https://arxiv.org/abs/2612.26085), Fig. 10, already isolates adding spill after admission: 1,573 to 1,650 requests meet 4 s out of 1,675. |
| E: Is speculation always slower on one Apple machine? | [L114](https://arxiv.org/abs/2610.31479) Table 4 supplies its own counterexample for decode. This is not an end-to-end win on its main chat workload. |

## Repeated limits and assumptions

Counts are for the named papers only. These are shared experimental boundaries unless explicitly labeled author limits.

| Claim | IDs and locators | Papers |
|---|---|---:|
| Authors limit the layout evaluation or implementation to one NVLink node. | L88 §III-A, L381 §5.3.2 | 2 |
| The cited measured EP comparison runs within one eight-GPU node. | L213 §6.1, L218 §VI-A, L228 p.17 library test | 3 |
| The cited scaling plot or table compares attention across hosts on H100s, with local work shrinking as more ranks participate. | L132 Table 8, L399 §6.1 Fig. 3 | 2 |
| The cited speculative comparison targets a single interactive request, so it cannot price the alternative use of a device under queued load. | L92 pp.15-16, L114 p.7 | 2 |

## Sources opened outside the ledger

Screen reads, dated by the displayed revision, merge or issue date. Queries above are search terms, not an exhaustive absence claim. The cache preserves the source text for the companion records. I did not verify the private production replay, the hardware identity withheld in L228, or an equal-batch baseline behind L280's chart.

| Source | Decisive passage |
|---|---|
| [CoDec](https://arxiv.org/abs/2505.17694), March 2026 revision | p.1, shared prefix reads |
| [TensorRT-LLM cascade implementation](https://github.com/NVIDIA/TensorRT-LLM/pull/14396), July 2026 | Design and expected gains, beam packing |
| [EcoSpec](https://arxiv.org/abs/2607.12696), July 2026 | Eq. 8 and §5.1 |
| [EVICT](https://arxiv.org/abs/2605.00342), September 2026 revision | §3.2.3, profiled cost table |
| [SGLang KV-preserving drain](https://github.com/sgl-project/sglang/issues/57723), December 2026 | Motivation, emulation methods |
| [Routing the Speculation](https://arxiv.org/abs/2612.32635), December 2026 | §5.1 and p.13, single-GPU scope |
| [Downshift](https://arxiv.org/abs/2612.18060), December 2026 | pp.1, 7-9, live precision changes |
| [SGLang Mooncake scale-down](https://github.com/sgl-project/sglang/pull/58644), December 2026 | Modifications and tests |
