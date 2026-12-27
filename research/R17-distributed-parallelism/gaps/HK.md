# R17 · Measurement and limits of distributed inference

## Closed: studies already separate several causes on one machine

**The strongest counterexample I found is [AMD's December 15 vLLM study](https://vllm.ai/blog/2026-12-15-when-the-trace-blamed-all-reduce).** On one eight-MI355X node running gpt-oss-120b it benchmarks tensor parallelism (TP) at widths 1, 2, 4 and 8 and traces TP4 and TP8. Fig. 1 and the host controls separate a TP8 prefill arrival stagger (7.81 ms) from estimated transfer (0.16 to 0.26 ms) and separate host stalls (130 to 160 ms). The kernel-path change cut sample stagger to 0.017 ms. Figs. 5 and 6 separate small-shard padding, a replicated router, an extra collective stage and attention gains. The profiled MoE block went from 4,363 to 4,466 microseconds, **slower** with twice the GPUs. This refutes both "collective time means link time" and "a single-system multi-cause diagnosis is missing." The authors warn about Fig. 3: "It does not decompose collective transfer time or represent an additive end-to-end throughput ablation." Their published baseline bundles software changes (footnote 1).

[L520](https://arxiv.org/abs/2607.11368) §5.3 and Appendix C compare one and four RTX A5000s, profile coordination, check weights matmul efficiency and assign residual work to the host. **Do not carry its 80% into a scaling-loss claim.** My arithmetic on Table 16, 64 requests, 256 output tokens, smaller model:

- Reported gap = 21.82 − 14.61 = 7.21 ms, the improvement over one GPU. The authors' 5.77/7.21 = 80%. The excess over linear scaling is instead 14.61 − 21.82/4 = 9.155 ms. Even 5.77/9.155 = 63% is a ratio, not a causal share. These are serving timings, not necessarily equal-work decode steps.
- Appendix C estimates 9,594 ms over either 2,718 or 1,811 steps, or 3.53 versus 5.30 ms/step, and reports 5.77 in another capture. Its prose says "On six of the seven" communication exceeds the gap. Table 16 lists 164, 144, 107, 92, 154, 145 and 80 percent: **five** exceed 100%. A ratio above one against the improvement does not establish overlap.
- Appendix E finds a 0.95 bandwidth ratio at 512 KiB on **two** ranks. It changes the links of the larger model's paired instances, not all four links of the smaller model. It cannot settle the effect of an all-fast switch.

**Tools are not the gap.** Searches `HPC GPU strong scaling loss attribution critical path profiler`, `Nsight Systems NCCL wait skew`, `HTA critical path multi rank idle` and `2026 distributed inference profiler root cause` turned up:

- [HPCToolkit](https://hpctoolkit.gitlab.io/hpctoolkit/hpctoolkit.pdf) differences matched call paths across scales; its [GPU analysis](https://arxiv.org/abs/2109.06931) assigns idle time to CPU functions. [Scalasca](https://scalasca.org/trace-tools/) traces waits back to late participants in MPI/OpenMP. [GapScope](https://github.com/Sonbrightside/gapscope) describes an FSDP2 training dependency model and injected stalls. Reuse these ideas, not the training dependencies.
- [Nsight Systems](https://docs.nvidia.com/nsight-systems/AnalysisGuide/index.html) reports NCCL timing and overlap. NVIDIA's [Megatron Bridge method](https://docs.nvidia.com/nemo/megatron-bridge/latest/skills/nemo-mbridge-perf-nsys-analysis/SKILL.html) §§3 to 9 already separates launch starvation, blocking, unresolved waits, and shortest-participant transfer proxies. [HTA](https://hta.readthedocs.io/en/latest/) has all-rank categories and idle breakdown, but its [lightweight critical path](https://hta.readthedocs.io/en/stable/source/features/lightweight_critical_path_analysis.html) is explicitly "single rank".
- [Herschel](https://arxiv.org/abs/2609.40247) Fig. 5 resolves dependencies across processes in serving and leaves missing edges unresolved. Its latency comparison uses different models at TP2 and TP8. [StriaTrace](https://ennanzhai.github.io/pub/osdi26-tracing.pdf) deliberately omits CUDA API tracing. [TELLER](https://arxiv.org/abs/2608.01975) evaluates fault localization, [LatencyPrism](https://arxiv.org/abs/2601.09258) detects production anomalies, and [TaxBreak](https://arxiv.org/abs/2603.12465) decomposes host costs on a single GPU. None of those results by itself establishes recoverable scaling loss.

## H · Measurement and methodology

### H1 · Predict recoverable scaling loss (measurement opportunity)

**Question.** On clean dense-model decode, does a cross-rank dependency budget predict the best intervention at a held-out TP width more accurately than a shortest-rank collective timer plus local compute timings?

**Evidence and search.** `TP scaling efficiency breakdown Nsight`, `"LLM inference" "decomposition" performance`, `"tensor parallelism" "scaling efficiency"` and the profiler searches above. Beyond AMD and L520, [L55](https://arxiv.org/abs/2511.09557) Fig. 3 explicitly reports "per-GPU breakdowns rather than aggregating across the critical path." [L257](https://arxiv.org/abs/2610.05305) Table 1 and Fig. 5 group launches and memory management as Other. The [Qwen3.5-27B study](https://github.com/bandham-manikanta/vllm-tp-scaling-study) reports TP1/2/4 kernel tables. [L231](https://arxiv.org/abs/2612.17570) Figs. 2 and 8 average over ranks for dense and MoE models; [L87](https://arxiv.org/abs/2606.01927) Figs. 2 and 3 model scheduling, I/O and sampling dependencies. These are strong baselines. The remaining question is predictive, not taxonomic.

**Decision and oracle.** Fund collective work, host scheduling or better shard kernels. [L56](https://arxiv.org/abs/2607.08973) pp. 1 and 4, Llama-3.1-8B on H200, reports 2.73 to 1.43 ms TPOT from TP1 to TP8. Excess = 1.43 − 2.73/8 = 1.09 ms. Even its invalid-output all-reduce bypass (+43% throughput) saves about 1.43 − 1.43/1.43 = 0.43 ms, about 39% of excess. Roughly 0.66 ms remains, not necessarily recoverable. This is my scale estimate, not a decomposition of AMD or L520.

**Test.** Four linked GPUs, dense 8B that fits one without spilling. Replay identical token IDs, batch and cache lengths at TP1/2/4. Pair unprofiled step times with actual step IDs on all ranks. Keep graph coverage fixed. Attribute `T(p) − T(1)/p` by differencing exclusive path intervals: weights matmul, attention, small kernels including sampling, collective service, host and unresolved idle. Follow a wait to its late producer exactly once. Compare replacement collective, pinned workers and retuned shard kernels separately and jointly; preserve outputs, report interactions separately. Predict TP4 savings before timing interventions. **Kill** if the simple baseline selects the same best fix and predicts its savings within repeat noise across short and long contexts.

### H2 · How much TP throughput comes from extra KV space? (understanding gap)

**Question.** Does the 32B TP8 advantage over eight replicas disappear when both layouts can retain the same total number of distinct KV tokens?

**Evidence and search.** [L88](https://arxiv.org/abs/2605.19775) pp. 7 and 8, Figs. 8 and 9, says "primarily from released KV capacity" because preemption and the crossover coincide. `TP vs DP equal KV capacity controlled ablation` also found L87 §8.2 and L231 Figs. 1 and 6, where batch, traffic and layout change together. [vLLM issue 51454](https://github.com/vllm-project/vllm/issues/51454) reports the opposite capacity direction with replicated single-head MLA and expert sharding. Count logical tokens, not allocated bytes.

**Decision and oracle.** Buy more memory or optimize parallel execution? L88's FP16 weight-only estimates leave 133 versus 77 GB per H200, a nominal 1.73 ratio before other allocations. The reported speedups relative to one fitting GPU imply 6.15/4.9 − 1 = 25.5% throughput advantage on eight H200s if capacity explains all the difference. A larger effective batch or less stranded space across replicas might suffice without more memory.

**Test.** Reproduce the 32B crossover on eight H200s. Sweep only the TP KV block cap down to the measured aggregate DP token budget. Keep scheduling limits, prompts and generated lengths fixed. Give DP both round-robin and least-loaded routing; log preemptions, active batch and completed requests. **Kill** the capacity explanation if the lead persists at equal usable space without preemptions; close the gap in its favor if the lead vanishes at the predicted cap and returns when lifted.

### H3 · Do numerical differences change the winning layout? (measurement opportunity)

**Question.** Can TP-dependent changes in reasoning length or correctness reverse the layout ranking by correct, on-time answers per GPU-hour relative to fixed-token replay?

**Evidence and search.** `tensor parallelism deterministic length goodput quality benchmark` led to [L340](https://arxiv.org/abs/2506.09501) Tables 3 and 4 and Fig. 6: greedy output length and accuracy vary over GPU type, count and batch together, not a TP-only effect size. [L176](https://arxiv.org/abs/2511.17826) p. 1 and [L348](https://arxiv.org/abs/2612.11575) under "Bit-identical across TP degrees" provide invariant controls. [FleetSieve](https://arxiv.org/abs/2608.19659) §5 uses counts and arrival times, "not prompt content." Determinism itself is not the gap.

**Decision and oracle.** Choose a layout for reasoning service. A fast run could finish fewer correct answers or merely have shorter generations. **Unknown** joint effect. Do not multiply aggregate accuracy variance by an unrelated throughput result.

**Test.** Four identical GPUs, a fitting 7B reasoning model, two TP2 replicas versus TP4. Replay the same scored prompts with greedy natural stopping; replay each resulting token stream on both layouts, then repeat with invariant reductions as a control. Separate changes in generated work from changes in its execution cost. **Kill** if paired uncertainty excludes a ranking reversal near the speed crossover and the same layout wins all modes.

### H4 · Can the load generator change the purchase decision? (evidence gap)

**Question.** Does eliminating client queueing change the least-GPU layout that meets both TTFT and completion-tail targets at a fixed offered rate?

**Evidence and search.** `benchmark client bottleneck tensor parallel tail SLO multi process` found [vLLM RFC 30383](https://github.com/vllm-project/vllm/issues/30383) and [Chandrasekar and Kramberger](https://arxiv.org/abs/2605.24217) §§5.2 and 5.3. The latter's simulated server at 1,000 requests/s saw vLLM Bench reach 146 versus 1,000 with Inference Perf. This is not a demonstrated GPU-layout inversion. [L258](https://arxiv.org/abs/2610.19405) shows strict TTFT can favor pipeline parallelism; [FleetSieve](https://arxiv.org/abs/2608.19659) §6.1 reports identical 11.27 requests/s at TP4 and TP8 but mean completion p99 of 46.4 and 25.2 s against 30 s. There is no evidence that either paper's client was saturated.

**Decision and oracle.** Avoid buying GPUs for a client bottleneck. The simulated generator delivered 146/1,000 = 14.6% of target; the real ranking effect is **unknown**. At low load the server alone may set the tail.

**Test.** One four-GPU node, small streaming model at TP1/2/4, separate client host. Replay identical open-loop arrivals and output counts near the throughput knee, with one and then enough client workers to remove launch lag. Record scheduled, sent, server ingress/egress and received times; count missed sends and failures against goodput. **Kill** if server-side and client-side layout choices agree across the knee once offered rate is verified.

## K · Limits and design choices

### K1 · What should an expert kernel tune for? (mechanism opportunity)

**Question.** At fixed local decode batch, can the distribution of tokens across active experts predict the best kernel tile better than a separate tuned default for each expert-parallel (EP) width?

**Evidence and search.** `estimate_local_valid_shape_m Humming EP4 EP8` and `MoE inference smaller K padding tile aligned sharding` found [SGLang issue 56938](https://github.com/sgl-project/sglang/issues/56938). DeepSeek-V4.1-Flash-1017, H20-3e, batch 64 per attention rank, global batch 256 then 512: changing only the work estimate helped EP8 but hurt EP4. **Weak scaling**, also changing TP and attention DP; not a link experiment. The author says "We did not validate numerical parity in this benchmark." [PR 49873](https://github.com/sgl-project/sglang/pull/49873) and [the Humming report](https://www.lmsys.org/blog/2026-11-18-humming-sglang/) already test the local estimate at EP8 in another recipe. [L216](https://arxiv.org/abs/2612.16088) Fig. 5 finds 0.30 versus 0.99 ms for 16 versus 64 active expert groups at 128 tokens on one GPU. [L217](https://arxiv.org/abs/2606.04101) §3 argues compute skew matters less in memory-bound decode. Both can hold: balanced token counts do not fix weight traffic.

**Decision and oracle.** Fix kernel selection before paying for more fabric or changing EP width. My arithmetic on the issue's medians: EP8 lost 1,732.81 − 1,162.74 = 570.07 output tokens/s/GPU relative to EP4; the local estimate restores (1,727.01 − 1,162.74)/570.07 = 99% of that deficit, but loses 7% at EP4. **This is already obtainable by a width switch.** Further upside over that switch is unknown.

**Test.** On eight H20-3e GPUs replay the same layer at EP4 and EP8 with fixed local token counts and varied expert occupancy. Time all legal tiles to get the hindsight minimum for the slowest rank. Compare width-specific fixed tiles and the two existing estimates against a rule using active groups and padded tile counts. Include selection cost and graph capture; check outputs against the reference and test unseen routes in full decode. **Kill** if a fixed choice per width matches the oracle within noise or counting costs the gain.

### K2 · When should a prefill worker ignore a remote hit? (understanding gap)

**Question.** Can changing context-parallel (CP) width alone reverse whether loading a remote prefix or recomputing it minimizes TTFT when other workers share the store?

**Evidence and search.** `context parallelism recompute remote KV bandwidth CP degree` found [L507](https://arxiv.org/abs/2610.21500) Fig. 2, §6 and §8: one GLM-5.3 prefill engine on eight B300s, "contention from several engines on shared instances is estimated, not measured." [L395](https://arxiv.org/abs/2609.04774) Fig. 2 and §§5.2 and 5.3 already choose widths using load and prefix reuse. For Qwen3-30B-A3B at 64k, CP4 and CP8 give 2.71 and 3.91 times single-rank prefill speed. Those ratios cannot calibrate GLM. [Together](https://www.together.ai/blog/cache-aware-disaggregated-inference) Fig. 2 routes by warm versus cold. [L506](https://arxiv.org/abs/2612.26616) Figs. 9 and 10 include cache tiers and CP, but the CP4 and CP8 testbeds differ. [L132](https://arxiv.org/abs/2411.01783) Algorithm 1 and [Ma et al.](https://arxiv.org/abs/2606.01502) handle moving queries versus KV between compute ranks, distinct from a store that cannot execute attention.

**Decision and oracle.** Route a cached request to a narrow worker, a wider recompute worker, or bypass storage. For exposed loads compare `fixed cost(p) + prefix bytes / delivered bandwidth(p, load)` with recompute at width p, adding each queue separately. L507's optimized 16k hit costs about 0.33 + 0.074 = 0.404 s versus 0.31 s recomputing. Even infinite bandwidth saves only 74 ms at that point; a fixed cost above 310 ms precludes a median win. Yet reported p99 is 0.67 versus 1.28 s, a 0.61 s tail difference. Single runs, not guarantees.

**Test.** One eight-GPU node with a model fitting CP4 and CP8, one remote store and an independent replay client producing competing reads. Hold weights layout, prefix bytes, uncached suffix and cache placement fixed; normalize storage striping across widths. Cross widths with forced hit/bypass and shared/idle store. Repeat near the predicted crossover, measuring median, p99, GPU-seconds and exposed transfer after overlap. **Kill** if the same choice wins at both widths under load or a width-independent threshold predicts all held-out choices.

### K3 · How much of the decode floor is actually serial? (understanding gap)

**Question.** Does a bound that charges only unavoidable producer-to-consumer waits rule out more infeasible batch-1 TP layouts than a global resource maximum without rejecting a measured feasible layout?

**Evidence and search.** `"LLM inference" "lower bound" communication`, `TP decode theoretical bound latency floor` and `LLM inference critical path GPU` found [Floor First](https://arxiv.org/abs/2607.05876) §§3.1 and 5.6. It uses a sum at batch 1 and explicitly says "the residual sweep in particular is planned, not yet performed." Its 122 calls at a measured 33 microseconds each cost about 4.0 ms in the H20 example; a launch-dominated measurement is not a hardware minimum. [L57](https://arxiv.org/abs/2607.16100) §VI and Fig. 10 estimate 1.404 microseconds from two GB200s with L2-resident buffers, not an H200 step bound. [L56](https://arxiv.org/abs/2607.08973) Fig. 19 demonstrates a real batch-1 throughput gain on eight H200s from changing synchronization. [L486](https://arxiv.org/abs/2612.26201) §6 calls out release order and unresolved startup. [L386](https://arxiv.org/abs/2512.19606) models tiling and congestion, and [Dooly](https://arxiv.org/abs/2605.07985) profiles operators for simulation. Prediction accuracy alone is not a feasibility proof.

**Decision and oracle.** Before buying more GPUs to meet a step target, distinguish impossible targets from poor attained bandwidth. Approximation for L56's FP8 8B model, assuming 8 GB streamed once, even sharding and L88 §III-A's 4.8 TB/s H200 peak: weight-read floor 1.67 ms at TP1 and 0.208 ms at TP8. Measured/floor rises from 2.73/1.67 = 1.64 to 1.43/0.208 ≈ 6.9. The roughly 1.22 ms difference at TP8 is optimistic headroom, not a forecast. Count actual unique streamed weights, cache residency, KV and scale bytes before using a floor to reject anything.

**Test.** Four linked H200s, FP8 8B, batch 1, TP1/2/4, short and long contexts. Build a dependency graph at tile granularity. Bound each independent resource by mandatory work divided by peak rate; combine by maximum with the longest chain of provably serial events. Allow prefetch, fusion and partial arrivals. Keep same-host ready-input timings as a separate practical estimate. Compare global max, full sum and chain against graph replay and a fused path under identical inputs. **Kill** a bound on any reliable faster execution; drop the method if it rejects no extra target or a simple max predicts the same minimum width. Do not sum overlapping HBM and collective intervals.

### K4 · Does a balanced link still limit expert waves? (hardware/software co-design)

**Question.** For DeepSeek-V4-Pro on a fabric meeting the nominal compute-to-bandwidth condition, can extra link bandwidth still shorten a fused expert layer because the last wave cannot hide its transfers?

**Evidence and search.** [L150](https://arxiv.org/abs/2606.19348) pp. 15 and 16 describes steady-state waves, says "Once bandwidth meets this threshold, it ceases to be the bottleneck" and also warns about power throttling. `6144 MegaMoE overlap EP8 measured` found [DeepGEMM PR 316](https://github.com/deepseek-ai/DeepGEMM/pull/316): "All values are averaged across 8 ranks." Averages cannot check the last peer. [L486](https://arxiv.org/abs/2612.26201) §6 shows release order can change the useful bandwidth threshold for explicit packing, not necessarily for this fused path. [L421](https://arxiv.org/abs/2612.16928) p. 12 reports approximately uniform routing and at most 4.4% excess pairs on the busiest GPU at 2,048 tokens in its synthetic comparison.

**Decision and oracle.** Spend silicon on ports, signaling or power headroom. L150's ideal `6hd / (3h) = 2d = 6,144 FLOPs/byte` uses d = 3,072 for Pro ([benchmark](https://github.com/deepseek-ai/DeepGEMM/pull/316)). At fixed compute, doubling bandwidth can save at most half the *exposed bandwidth-dependent* time under linear transfer scaling; its value is **unknown**. The same transfer volume divided by the same kernel duration on both axes cannot verify overlap.

**Test.** Eight compatible Blackwell GPUs and the Pro layer only. At fixed EP8 replay uniform and concentrated routes with equal total work. Compare long and short wave trains at two calibrated bandwidth settings both satisfying the nominal rule. Check independent link capacity, startup, clocks, power and per-rank arrival times; reject runs where throttling also changes compute or startup. Measure last-wave completion and steady-state throughput separately. **Kill** if the layer is insensitive above threshold, or wait changes track only readiness, power or signaling latency. A plateau supports the simple ratio in that regime.

## Other closed questions

- **Can output throughput hide a failed tail target?** Yes, the matched-throughput case in [FleetSieve §6.1](https://arxiv.org/abs/2608.19659) closes this; H4 concerns the observer.
- **Is unequal TP for tile alignment unexplored?** No. [vLLM-EXL3 PR 36](https://github.com/vcruz305/vllm-exl3/pull/36) proposes splitting 2,304 into 640/640/512/512 at TP4. This is an implementation example, not a general performance result.
- **Should every decode use prefill-style overlap?** [L51](https://arxiv.org/abs/2505.11329) Fig. 11 uses a fused but non-overlapped path for smaller decode batches. [L65](https://arxiv.org/abs/2612.16414) §7 explicitly selects by profiling because extra synchronization can outweigh overlap. [L56](https://arxiv.org/abs/2607.08973) Fig. 4 explains the short supply of independent work.
- **Can a CPU delay look like communication?** [L337](https://arxiv.org/abs/2603.22774) busy-wait analysis and Fig. 12, plus [AMD](https://vllm.ai/blog/2026-12-15-when-the-trace-blamed-all-reduce), answer yes. [L356](https://arxiv.org/abs/2608.08382) p. 1 instead divides latency among requests; that is a different attribution problem.

## Shared assumptions and limits

Counts are of named examples, not prevalence estimates. "Shared" is my grouping, not a claim by all authors.

| Claim or limit | Sources | Papers |
|---|---|---:|
| Single-node scope for the cited scaling evidence or design | L56 setup, L87 limitations, L88 §III-A, L520 p. 3 | 4 |
| Per-GPU timings or rank averages, not a cross-rank critical path in the cited figure | L55 Fig. 3, L231 Figs. 2 and 8 | 2 |
| Freed KV space helps explain better throughput at higher TP | L87 §8.2, L88 pp. 7 and 8 | 2 |
| Small decode workloads limit overlap opportunities | L51 Fig. 11, L56 Fig. 4, L65 §7 | 3 |
| Cache replay omits part of production interaction: sampled reuse or other clients | L395 evaluation footnote, L507 §8 | 2 |

## Sources opened outside the ledger

The [screen records](../frontier/gap-HK.jsonl) contain URLs, exact quotations, locators and scope. Work checked through December 26, 2026. I did not replay raw traces, validate GitHub reports independently, inspect proprietary dashboards or establish exhaustive citation coverage.

- Profiling: [AMD](https://vllm.ai/blog/2026-12-15-when-the-trace-blamed-all-reduce), [Nsight](https://docs.nvidia.com/nsight-systems/AnalysisGuide/index.html), [Megatron Bridge](https://docs.nvidia.com/nemo/megatron-bridge/latest/skills/nemo-mbridge-perf-nsys-analysis/SKILL.html), [HTA](https://hta.readthedocs.io/en/latest/), [HTA critical path](https://hta.readthedocs.io/en/stable/source/features/lightweight_critical_path_analysis.html), [HPCToolkit manual](https://hpctoolkit.gitlab.io/hpctoolkit/hpctoolkit.pdf), [GPU blame](https://arxiv.org/abs/2109.06931), [Scalasca](https://scalasca.org/trace-tools/), [GapScope](https://github.com/Sonbrightside/gapscope), [Qwen TP study](https://github.com/bandham-manikanta/vllm-tp-scaling-study).
- Serving analysis: [Herschel](https://arxiv.org/abs/2609.40247), [StriaTrace](https://ennanzhai.github.io/pub/osdi26-tracing.pdf), [TaxBreak](https://arxiv.org/abs/2603.12465), [TELLER](https://arxiv.org/abs/2608.01975), [LatencyPrism](https://arxiv.org/abs/2601.09258), [FleetSieve](https://arxiv.org/abs/2608.19659), [client bias](https://arxiv.org/abs/2605.24217), [vLLM RFC](https://github.com/vllm-project/vllm/issues/30383), [Floor First](https://arxiv.org/abs/2607.05876), [SLIM](https://arxiv.org/abs/2607.29575), [Dooly](https://arxiv.org/abs/2605.07985).
- Layouts and caching: [vLLM MLA report](https://github.com/vllm-project/vllm/issues/51454), [Humming issue](https://github.com/sgl-project/sglang/issues/56938), [Humming PR](https://github.com/sgl-project/sglang/pull/49873), [Humming report](https://www.lmsys.org/blog/2026-11-18-humming-sglang/), [DeepGEMM PR](https://github.com/deepseek-ai/DeepGEMM/pull/316), [uneven TP](https://github.com/vcruz305/vllm-exl3/pull/36), [Together CPD](https://www.together.ai/blog/cache-aware-disaggregated-inference), [query routing](https://arxiv.org/abs/2606.01502), [Premix](https://arxiv.org/abs/2612.17776).
