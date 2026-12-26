# R09 pass 2 review: opus-5-5

Tools: WebSearch, Exa web_search_exa and web_fetch_exa (search returns page text; key pages re-fetched). Read-only except this file.

Ledger note: L1707 records vLLM issue 62442 with the title "~2x decode throughput regression for structured outputs since #45424". The page I opened with that exact title is issue **#49013** (https://github.com/vllm-project/vllm/issues/49013). Check whether L1707's URL is wrong.

---

## C3'. Throughput elasticity of a thinking budget when KV binds

**Shortest rejection.** When the pool binds, the elasticity follows from Little's law and KV residency (P*L + L^2/2), and KV-compression serving papers already measure the same lever: smaller resident KV per request on a saturated GPU gives superlinear finishes per second. The card measures an identity, not a mechanism, and the only open variable (where max_num_seqs or step-time growth caps it) is a tuning fact.

**Attacks.**
- 1 Novelty: Narrows. No opened source reports elasticity versus pool size for a thinking budget. But AbridgeKV measures the same quantity through a different lever: with 3.5x less resident KV, a saturated H100 finishes a problem 3.2x faster, and an 8 GiB cache holds 22 sequences instead of 6 (2610.20641). GrowPage reports resident concurrency C against throughput under one memory budget (2609.03494, ledger). What remains is "budget, not compression, as the lever", which changes accuracy, not the systems mechanism.
- 2 Adjacent work: Kills the mechanism question, Narrows the measurement. Closed-form queueing gives the prediction; a public discrete-event simulator of a KV-admission engine shows doubling median output from 200 to 400 cut goodput 21 to 14 req/s and 800 cut it to 7 (POFE, simulated, not measured). The thesis is a measurement of where reality departs from that.
- 4 Simplicity: Open. The simplest lever (max_tokens cap) gives the same KV effect; POFE notes it buys goodput by truncating every long answer. Whether a "thinking budget" differs from a max_tokens cap in throughput terms is unmeasured; it differs only in accuracy.
- 5 Scale: Narrows. RLLM serving study saw KV usage near 100% for long periods with requests queued (2510.18672, ledger L908), so the KV-bound regime is real for reasoning models. On large-HBM GPUs with few users it vanishes (card).
- 6 Oracle: Open. The closed-form ceiling (about 1.8 for the card's case) is the upper bound; whether step time growth with batch takes most of it needs the experiment. Cheap to settle.
- 9 Relevance: Survives. vLLM #55382 and SGLang #19200 ask for server-side budgets (ledger L1607, L1608).
- 10 Scoop: Low. Any KV-compression serving paper could add a budget arm.

**New sources.**
- AbridgeKV: Compressing Long Reasoning into the KV Cache of Learned Pause Tokens, 2026, arXiv 2610.20641, https://arxiv.org/abs/2610.20641. "Served in vLLM, the cache is 3.5x smaller per sequence and a saturated H100 finishes a problem 3.2x faster than with full KV." Proves: KV residency reduction on a saturated GPU gives near-proportional finishes-per-second gain, measured. Does not prove: anything about thinking budgets or pool-size sweeps.
- ReasonAlloc, 2026, arXiv 2606.11164, https://arxiv.org/abs/2606.11164. "FullKV memory grows with sequence length, so the maximum batch size drops from 4 at 8K generation to 2 at 16K generation." Proves: on a 24 GB GPU, KV bounds batch for reasoning. Does not prove: elasticity of a budget.
- LLM Latency SLO Tuning Explained (POFE), 2026, https://pofe.ai/learn/inference/latency-slo-tuning/. "doubling the median output from 200 to 400 tokens cut goodput from 21 to 14 requests per second at 128 sequences ... and 800 tokens cut it to 7." Proves: a simulator already predicts output-length elasticity of goodput. Does not prove: anything measured; not peer-reviewed.

**Queries.** "thinking budget reasoning length throughput KV cache memory-bound serving capacity superlinear 2026"; "reasoning model serving output length cap max_tokens effect on throughput requests per second KV cache capacity continuous batching measurement".

**What would change my mind.** A measured elasticity well below the closed-form value in the KV-bound regime, traced to a cause the queueing model omits (for example, preemption/recompute storms or the scheduler's admission reservation), plus a scheduler change that recovers it. Then it becomes a mechanism.

**Compute.** Runnable now. Ideal: one H100 80GB, Qwen3-8B, vLLM. Lower-resource: Colab L4/A100, Qwen3-4B, capped `gpu_memory_utilization` / `num_gpu_blocks_override` to force the KV-bound regime; preserves the phenomenon but not large-HBM conclusions. Estimate 10-20 GPU-hours (card's figure; I agree within 2x). Mac screening can check the closed form only.

---

## C4'. Where the structured-output TPOT gap comes from

**Shortest rejection.** Upstream already decomposes and fixes each component piecemeal: a bisected, hunk-level root cause for the 2x staging regression with a thread-oversubscription explanation for its 5.4x variant, and a merged-path PR showing mask fill is 25% of the step at batch 64 with a parallel fix. The thesis is a profiling report of a moving target, and the card's own "no" condition (mask compute dominates) is met for the guidance backend.

**Attacks.**
- 1 Novelty: Narrows to near-Kill. vLLM PR #61456 measures `grammar_bitmask` share of wall at batch 1/4/16/64 (4.5%, 6.0%, 10.4%, 24.9%) and cuts it to 11.2% with llguidance parallel fill. Issue #49013 isolates staging allocation as the whole 2x regression and shows `OMP_NUM_THREADS` matching the cgroup quota "fully eliminates" a 5.4x variant. The decomposition the card proposes exists for the two biggest components.
- 4 Simplicity: Kills the hypothesis "host plumbing dominates". Where plumbing dominated, the fix was a revert or an env var (#49013). Where compute dominated, the fix was an existing library call (#61456). Neither is research.
- 5 Scale: Narrows. Gap grows with batch for guidance (#61456) and with host cores / CPU quota (#49013). TP not covered anywhere; the only unmeasured axis is TP, which needs multi-GPU.
- 6 Oracle: Narrows. Remaining gap after fixes: about 11% mask share at batch 64 for guidance; XGrammar-2 within 6% at batch 128 (L1704). Margin after upstream fixes is a few percent.
- 9 Relevance: Survives. Production users report it (#49013 comments, KServe pods on B300).
- 10 Scoop: High. Active PRs monthly.

**New sources.**
- vLLM issue #49013, 2026, GitHub, https://github.com/vllm-project/vllm/issues/49013. "So `OMP_NUM_THREADS` matching the cgroup quota fully eliminates the regression without reverting anything." Also reporter, 2026-09-11: v0.28.0 stock 987 s vs patch 495 s. Proves: the plumbing component is identified, bisected, and has a workaround and patch; regression still present in v0.28.0 stock. Does not prove: the patch merged.
- vLLM PR #61456, 2026, GitHub, https://github.com/vllm-project/vllm/pull/61456. "With the guidance backend, bitmask fill is about 25% of the decode step at batch 64." Proves: mask compute is a large share for guidance at batch 64; parallel fill cuts it 62%. Does not prove: xgrammar backend behaves the same; merge status not shown on the fetched page.
- Grammar-as-a-Drafter, 2026, arXiv 2611.28349v2, https://arxiv.org/html/2611.28349v2. "plain requests in shared batches pay a modest TPOT penalty (+7–42% ...)". Proves: mixed structured/unconstrained batches impose a penalty on plain requests. Does not prove: which component causes it (I saw only the highlight).

**Queries.** "structured output constrained decoding overhead TPOT breakdown bitmask host-to-device copy vLLM profiling 2026".

**What would change my mind.** After the #49013 patch and #61456-style parallel fill, a residual gap above 10% at batch 128-512 that none of mask compute, staging, or thread contention explains, for example a synchronization bubble from async scheduling plus speculative decoding plus grammar (the PR #29821 path). That residue, at TP>1, would be new.

**Compute.** Runnable now on Colab for TP1 (5-10 GPU-hours). TP2-4 blocked on multi-GPU (unconfirmed). CPU count matters as much as GPU: Colab's vCPU count is a confound and must be recorded.

---

## C5'. Herding in prefix-aware routing with several router replicas

**Shortest rejection.** Hash-based affinity-preserving routers (CHWBL, DualMap) are consistent across router replicas by construction because the candidate set comes from a deterministic hash, and Ray Serve already merged atomic select-and-reserve with reservation broadcast to fix herding across KV-aware ingress replicas. What is left is a simulator sweep of a solved trade-off.

**Attacks.**
- 1 Novelty: Narrows. Ray PR #65010 (merged 2026-08-01) targets exactly this herding in KV-aware routing with several `LLMRouter` replicas, using Dynamo's `select_and_reserve` and best-effort broadcast. It reports "more evenly" routed requests and lower p50 TTFT, with no hit-rate or p99 numbers and an ablation that "the gap narrows under fixed concurrency". Dynamo's `--router-replica-sync` shares add/prefill-complete/free but keeps output-block growth local and drops events under queue pressure (Dynamo router operations doc). llm-d still runs the router as a single replica because in-flight accounting is local (llm-d precise-prefix-cache-routing guide). So the fix is in production in one stack; its residual cost is unmeasured.
- 2 Adjacent work: Narrows. DualMap (L726) maps each prefix to two hash candidates and picks by load; CHWBL (L1727) bounds load on a hash ring. Both use only local load for a deterministic, replica-independent candidate set; stale load can only mis-pick within that set. The card's "power-of-d among prefix holders" is DualMap with d=2.
- 3 Combination: Narrows. The only new constraint is that prefix-holder sets change with eviction, so hash-based schemes lose precision where event-based routers win. The comparison "hash-based with R replicas vs event-based with sync" under eviction is not in any opened source.
- 4 Simplicity: Open. Active-passive (L1719, L1720) and single-replica (llm-d) are the simple baselines; their throughput ceiling for one router process is unmeasured.
- 5 Scale: Survives (inverse risk). Ray reports herding "becomes more evident under higher concurrency, higher request rate, or bursty workloads".
- 6 Oracle: Open. No opened source gives the R=1 vs R=8 gap on prefix hit rate.
- 10 Scoop: High. Ray (11/N series), Dynamo, llm-d are all on it.

**New sources.**
- Ray PR #65010, 2026, GitHub, https://github.com/ray-project/ray/pull/65010. "This herding problem becomes more evident under higher concurrency, higher request rate, or bursty workloads and directly inflate TTFT." Proves: multi-replica KV-aware herding is real, recognized, and has a merged fix. Does not prove: hit-rate cost, p99, or that eventual-consistency broadcast is sufficient.
- Dynamo Router Operations doc v1.4.2, https://docs.nvidia.com/dynamo/v1.4.2/knowledge-base/modular-components/router/router-operations. "its bounded outbound publisher queue drops the newest event when full, so replicas can temporarily disagree." Proves: replica sync is best effort with known gaps. Does not prove: the size of the effect.
- llm-d guide, precise-prefix-cache-routing README, https://github.com/llm-d/llm-d/blob/main/guides/precise-prefix-cache-routing/README.md. "two active-active replicas would each see only half the per-endpoint load and mis-gate the affinity filter." Proves: llm-d avoids the problem by running one router. Does not prove: a cost number.

**Queries.** "multiple router replicas prefix cache aware routing herding stale load state KV-aware routing"; "prefix-aware load balancing bounded load consistent hashing LLM router cache affinity power of d choices among cached replicas".

**What would change my mind (toward stronger).** A measured gap at R=4-8 with Ray/Dynamo sync on, above 10% in hit rate or p99 TTFT on Mooncake or agent traces, that DualMap-style hashing does not close because of eviction-driven holder churn. That is a real result: "eventual-consistency routing costs X; hash candidates cost Y; here is the crossover".

**Compute.** Runnable now in simulation on the Mac. Calibration: 4-8 single-GPU replicas with Qwen3-0.6B (unconfirmed); a Colab GPU can calibrate the step model for one replica only. Estimate under 10 GPU-hours plus simulator time.

---

## C7'. Cost of batch-invariant decode under expert parallelism, by component

**Shortest rejection.** The vLLM team published this decomposition at DP8/EP8: the consistent path started 33% slower, about 83% of that from non-overlappable DeepEP low-latency communication rather than the expert GEMM, and they closed it to 3.2% faster than baseline by matching the transport and moving the shared expert to an auxiliary stream. The card's "no" condition (within 1.1x of stock) is met upstream.

**Attacks.**
- 1 Novelty: Kills. vLLM blog 2026-10-14: "the consistent version started 33% slower than the baseline, about 83% of it from non-overlappable LL communication"; "the GEMM is not most of the gap"; "With matched transport and the shared expert on an auxiliary stream, the consistent version was 3.2% faster than the baseline (16834 vs 16313 tok/s)". Expert merge is local in FP32 top-k order, so the combine needs no reduction tree. That is the card's decomposition and its proposed order-independent combine.
- 3 Combination: Kills. The order-independent combine (local FP32 accumulation in top-k slot order) is already the recipe.
- 5 Scale: Narrows. The blog is GB200 MNNVL, DeepSeek-V4-Flash, TP=1. Qwen3-30B-A3B on PCIe or NVLink H100 at EP4 is not shown; TP>1 and decode context parallel are "not supported yet".
- 10 Scoop: realized.

**New sources.**
- Finish RL Training Faster: Bitwise-Consistent, High-Performance, Agent-Driven, vLLM Blog, 2026-10-14, https://vllm.ai/blog/2026-10-14-train-inference-consistency. Quotes above, plus "diff is 0 at every step at 91.3% of the baseline's rollout throughput". Proves: deterministic EP decode cost decomposed and largely removed at EP8. Does not prove: TP>1 + EP, or H100 PCIe.
- LLM-42 (SOSP 2026), https://apanwariisc.github.io/publications/sosp-2026-llm42/llm42-sosp26.pdf. "we found that these implementations are not deterministic!" (SGLang deterministic baselines on MoE, Qwen3-30B-A3B TP-4). Proves: deterministic MoE in SGLang was broken at TP4. Does not prove: EP cost. (Ledger has LLM-42 by name; this is the SOSP PDF.)

**Queries.** "batch invariant deterministic inference expert parallelism DeepEP all-to-all overhead MoE decode".

**What would change my mind.** Evidence that the 3.2% result depends on MNNVL and that on 8x H100 NVLink with DeepEP LL the communication share stays above 20%, with no transport fix. Even then it is engineering.

**Compute.** Blocked on 4-8 GPUs (unconfirmed). 10-20 GPU-hours. Not worth acquiring for this card.

---

## C12'. Does speculation's break-even batch move with EP degree?

**Shortest rejection.** It is a characterization with a predictable answer: EP changes per-rank expert bytes and adds all-to-all latency, and existing bytes-over-bandwidth MoE speculation models already take per-GPU weight bytes and TP as inputs, so EP is one more parameter. Production teams already tune MTP draft length per batch and EP size empirically.

**Attacks.**
- 1 Novelty: Narrows. 2610.38981 (L1811) shows target efficiency "varies substantially ... as we change SD method, TP, and precision" and that higher TP shifts peak speedup toward smaller batches; EP is not swept. No opened source sweeps break-even across EP degree.
- 2 Adjacent work: Narrows. Ant Group/SGLang on H20 report EP16 vs EP32 crossover at batch 16 and MTP draft tokens trading off per batch (LMSYS 2025-09-26). 2610.34440 writes step time as bytes over effective bandwidth (seen as abstract). Extending to EP is a parameter fit.
- 3 Combination: Narrows. New coupling: verification multiplies tokens per rank, which changes all-to-all message size. That is the only non-trivial term.
- 5 Scale: Open. Needs 8 GPUs.
- 7 Correctness: Kills as a mechanism (pass 1 already): nothing to keep consistent.

**New sources.**
- Together with SGLang: Best Practices for Serving DeepSeek-R1 on H20-96G, LMSYS, 2025-09-26, https://www.lmsys.org/blog/2025-09-26-sglang-ant-group/. "Batch-size ≥ 16: EP16 pulls ahead of EP32." and "At BS=32, throughput drops from 675 tokens/s ... to 554 tokens/s". Proves: EP size and MTP depth interact with batch in production, tuned empirically. Does not prove: a break-even model.
- Efficient LLM Serving with MTP: DeepSeek V3 and SGLang on AMD Instinct GPUs, ROCm blog, https://rocm.blogs.amd.com/software-tools-optimization/mtp/README.html. "We observe that the speedup ratio decreases as the max concurrency increases." (2.11x at 1 to 1.25x at 64 on 8 MI300X). Proves: speedup-vs-batch curve at one EP. Does not prove: EP dependence.
- The Limits of Speculation: Bounding Speculative Decoding in MoE, 2026, arXiv 2609.22156 (ledger has it). Seen: B=1 only, single A100. Confirms no EP.

**Queries.** "speculative decoding MoE expert parallelism batch size break-even EAGLE MTP all-to-all cost model"; "MTP speculative decoding wide expert parallelism decode throughput per GPU batch size SGLang DeepSeek EP benchmark acceptance".

**What would change my mind.** A screen showing the TP-only model mispredicts EP break-even by more than 2x because of all-to-all message-size effects, which would make the all-to-all term the contribution.

**Compute.** Blocked on an 8-GPU node. EP1 screen on one 80 GB GPU (FP8 Qwen3-30B-A3B), about 5 GPU-hours. Decisive sweep 20-40 GPU-hours (card's estimate; plausible).

---

## C13'. Online control of encoder offload under drifting multimodal load

**Shortest rejection.** EAServe's own burstiness test shows its offline-tuned configuration loses only 3% throughput going from Poisson to CV=2 arrivals, so the oracle margin for online re-tuning on goodput is small, and drift-triggered re-planning (TriInfer) and reactive elastic scaling (ElasticMM, ModServe) already cover the online part.

**Attacks.**
- 1 Novelty: Narrows. Online adaptation of the offload ratio s is still untested (EAServe: "The search runs once offline"). TriInfer reruns its planner on detected workload shift (L in ledger); ElasticMM does reactive scaling for bursts.
- 4 Simplicity: Narrows. EAServe Table 7: throughput 1.77 to 1.71 req/s from CV=1 to CV=2, but P99 TTFT 10.19 to 16.52 s (+62%). The offline ratio holds up on throughput; the remaining room is tail TTFT. The question narrows to P90/P99 TTFT goodput under bursts.
- 6 Oracle: Open. The card's oracle test is right and is the whole decision. EAServe's numbers suggest the throughput oracle gap is under 5%, the tail gap may be larger.
- 7 Correctness: Narrows (pass 1): only encoder-cache ownership during a switch.
- 8 Feasibility: Open; 2 GPUs unconfirmed.

**New sources.**
- EAServe, 2026, arXiv 2609.31551 (ledger L1820), reopened: "Throughput is largely insensitive to burstiness within the tested range: even under Gamma CV=2, throughput drops by only 3% (1.77→1.71 req/s)." and "P99 TTFT increases by 62% (10.2→16.5 s)". Proves: offline s holds up on throughput, not on tail. Does not prove: online s would fix the tail (the paper attributes it to the micro-batcher's Poisson-gap threshold, not to s).
- ElasticMM, NeurIPS 2025, https://proceedings.neurips.cc/paper_files/paper/2025/file/87726969ce38e9a676ca1fd4459ba77d-Paper-Conference.pdf (ledger has ElasticMM). "we design a reactive scaling mechanism to dynamically expand capacity upon detecting resource shortages." Proves: reactive multimodal scaling exists. Does not prove: offload-ratio control.

**Queries.** "multimodal serving encoder disaggregation adaptive online dynamic encode offload ratio bursty load".

**What would change my mind.** An oracle run showing the best per-window s beats the best fixed s by more than 10% on P90-TTFT goodput on a real bursty multimodal trace, and that the gain is from s rather than from the micro-batcher threshold.

**Compute.** Blocked on 2 GPUs (unconfirmed). Ideal: 2-4 H100 with NVLink for embedding transfer. Lower-resource: 2 L4s on one host via PCIe; preserves the ratio trade-off, not the transfer cost. 10-20 GPU-hours.

---

## Ranking (strongest to weakest thesis candidate)

1. **C5'**: runnable now in simulation, a real production problem with a merged but unmeasured fix (Ray #65010) and a clean comparison (eventual-consistency sync vs hash candidates under eviction); high scoop risk.
2. **C3'**: cheapest decisive test on hardware in hand, but the answer is a closed-form prediction; becomes a thesis only if the measurement departs from the model for a fixable reason.
3. **C13'**: oracle test is well defined, but EAServe's own data shrink the throughput margin to about 3%; only tail TTFT remains, and it needs 2 GPUs.
4. **C4'**: upstream has already decomposed and fixed the two largest components (#49013, #61456); what remains is TP>1 residue on unavailable hardware.
5. **C12'**: characterization with a predictable answer and an 8-GPU blocker.
6. **C7'**: killed by the vLLM 2026-10-14 decomposition and fix at EP8.
