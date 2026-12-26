# Sweep I: reasoning-model serving, test-time compute, and inference inside RL training

Ledger: `frontier/I.tsv`, rows L901 to L926 (17 area papers, 9 follow-up sources). All fetched 2026-12-02.

## Scale audit table

| Ledger | Paper | Eval hardware (GPUs x nodes) | Largest model | Workload realism | Limitation / future-work quote (short) | Scale-sensitive effect left untested |
|---|---|---|---|---|---|---|
| L901 | Dynasor / Certaindex (2025) | A100-80GB, 1 to 2 GPUs (Runpod) | DeepSeek-R1-distill 32B, QwQ | Synthetic Poisson arrivals over math benchmarks | "did not explore its integration"; impact on latency-accuracy "in real-world workloads" left open | Whether early exit's token saving becomes throughput at large batch on H100, where freed KV raises admissible batch size and step time grows with batch |
| L902 | Pascal (2026) | 1 H100 for profiling; 8 H100 nodes simulated | R1-distill-Qwen-32B | Traces built from AlpacaEval2.0 and Arena-Hard prompts, lengths from o4-mini | heterogeneous environments "beyond the scope of this work" | Real multi-instance behavior; served model's own reasoning-length distribution |
| L903 | SART (2025) | 8x H100, 1 node | R1-distill-Llama-70B | Two fixed arrival rates (1 and 4 req/s) | "processes the requests in a first-come-first-served manner" | Branch pruning under multi-tenant mixed load and higher rates |
| L904 | DEER (2025) | Not stated | DeepSeek-R1 (and 32B family) | Offline benchmarks; latency via HF Transformers | No limitations section | Any batched serving effect of early exit (KV freeing, probe prefill cost) |
| L905 | ETS (2025) | 1 H100 NVL per model (LLM, PRM) | Llemma-34B | Batch emulated by 4 to 32 threads | "requires the use of a trained process reward model" | Tree-search KV sharing under real arrivals and multi-GPU |
| L906 | Speculative Rejection (2024) | DGX H100, 1 to 4 GPUs | Llama-3-8B | Offline AlpacaFarm | adaptive rejection rate "can potentially achieve higher speedup" | Interaction with continuous batching of other tenants |
| L907 | FlashTTS (2025) | 1x RTX 4090 | 7B generator + 7B verifier | Offline benchmarks | "when memory is relatively abundant (e.g., 14 GB), the benefits diminish" | Benefit is memory-pressure-driven, so it likely shrinks on 80 GB GPUs |
| L908 | Reasoning serving empirical study (2025) | 8x A6000, 8x 4090, 8x A100-40GB (single servers) | Llama-3.3-70B | Benchmarks on vLLM 0.8.1, SGLang 0.4.6 | "our hardware resources were limited" | H100-class behavior; budget control as a serving knob |
| L909 | HybridFlow / verl (EuroSys 2025) | 128 A100 x 16 nodes | 70B | RLHF datasets | GPU-sharing auto-mapping "a promising direction for future research" | Long-tail rollouts not addressed |
| L910 | RLHFuse (2024) | 256 Hopper x 32 nodes | LLaMA-65B | Production cluster | No limitations section | Migration threshold is a fixed constant |
| L911 | StreamRL (2025) | 128 H800 x 16 nodes + 32 H20 x 4 nodes | Qwen2.5-72B | RL math tasks | async "only empirically verifies the feasibility... for specific LLM tasks" | Covered at scale |
| L912 | AReaL (2025) | Up to 48 of 64 H800 nodes | 32B | RL math and code | device ratio "could be further optimized"; multi-turn agentic left to future | Cost of discarding and recomputing KV after each weight update is not quantified |
| L913 | RhymeRL (2025) | 128 GPUs x 16 nodes (model unnamed) | Qwen2.5-32B | RL math | No limitations section | None obvious; large scale |
| L914 | APRIL (2025) | 8x H100 or 8x MI300, 1 node | Qwen3-8B | RL math in slime | how many policy versions a rollout may span: "This remains an open question" | Tail length and carried-over fraction grow with longer max length and larger clusters |
| L915 | RollPacker (2025) | 128 H800 x 16 nodes, 400 Gbps IB | Qwen2.5-32B | RL math, 8k to 32k responses | planner "focuses only on TP"; "we plan to explore Green Contexts" | MoE / expert parallelism rollouts |
| L916 | Seer (2025) | 256 H800 x 32 nodes | Kimi-K2 (~1T) | Production RL math and VL | No limitations section | Async variant asserted, not shown |
| L917 | Laminar (2025) | 1024 H800 x 128 nodes | Qwen2.5-72B | RL math and code | experience sampling "a promising direction for future exploration" | Covered at scale |

## Seeds

### I1. Does thinking-budget control or early exit pay off as a serving mechanism, at batch?

- **Source kind:** small-scale eval plus stated future work (L901 Section 6; L904 has no batched measurement).
- **Question:** When early exit or a thinking budget cuts reasoning tokens by X%, how much does sustained throughput (and TPOT) change under continuous batching at batch 8 to 64 on one modern GPU? The token saving acts through two effects nobody separates: fewer decode steps per request, and freed KV that admits a larger batch size. Probing-style exit (DEER, Dynasor) also adds extra prefill for probes, which stretches other requests' steps.
- **Why open / scale-sensitive:** Dynasor ran on 1 to 2 A100s with Poisson arrivals; DEER measured latency on HF Transformers one request at a time; L925 reports only "mean response time fell in proportion to generated tokens"; LASER (L926) is edge only. On a memory-bound decode, step time grows slowly with batch size, so the freed-KV admission effect could make throughput gains larger than the token saving. Probe prefill could make them smaller. Which one dominates depends on batch size and GPU memory, and neither has been measured.
- **Follow-up searches:** "early exit reasoning thinking budget serving throughput continuous batching vLLM SGLang KV cache freed 2025 2026"; "reasoning early termination serving cluster throughput goodput batch size memory early exit Dynasor follow-up 2026 arxiv"; "vLLM thinking token budget max_thinking_tokens reasoning parser PR RFC".
- **Later work found:** vLLM now ships a per-request `thinking_token_budget` [L921] with no performance evaluation. L925 compares learned exit with a static budget on token savings and response time only. LASER [L926] adds load-aware thresholds on edge devices. GrowPage [L922] targets reasoning KV pressure by compression, not exit. None answers the batched throughput question.
- **Smallest hardware that preserves it:** one GPU (one H100, or an A100/4090 with a 4B to 8B reasoning model) running vLLM with a load generator. The KV-admission effect needs enough load to fill KV memory, which one GPU reaches easily with long reasoning outputs.

### I2. How many policy versions can a partial rollout span?

- **Source kind:** stated future work (L914: "This remains an open question and a promising direction for future exploration.").
- **Question:** With abort-and-resume partial rollouts, a long response is generated by several policy versions. What depth is safe, and does the answer change with response length and cluster size?
- **Why scale-sensitive:** APRIL ran on one 8-GPU node with Qwen3-4B/8B, where about 40% of tokens came from carried-over partial rollouts. Longer max lengths and larger rollout fleets lengthen the tail and so the version span.
- **Follow-up searches:** "partial rollouts staleness how many policy versions off-policy bound asynchronous RL LLM 2025 2026 arxiv"; "in-flight weight updates RL rollout KV cache stale recompute PipelineRL weight sync inference engine".
- **Later work found:** M2PO [L920] trains stably with data "stale by at least 256 model updates"; StaleFlow [L919] enforces a per-trajectory bound eta across segments; PipelineRL [L918] studies mixed-policy sequences. The algorithmic side is largely answered; the remaining gap (version span within one sequence, per segment) is narrow and needs RL training runs to test.
- **Smallest hardware:** 1 node of 8 GPUs (as APRIL), since it needs a real RL loop.

### I3. Keep or recompute the KV cache after a mid-rollout weight update?

- **Source kind:** limitation (unquantified cost in L912) with a partial answer (L918).
- **Question:** After a weight update, AReaL rollouts "discard KV caches computed by old weights, and re-compute them" [L912]; PipelineRL keeps the stale cache and reports "only slightly higher divergence" [L918]. What is the recompute cost as a function of context length (8k to 32k) and update frequency, and when does stale KV start to hurt?
- **Why scale-sensitive:** recompute cost grows with context length and with how often updates land; Laminar [L917] makes updates cheap (stall 0.64 to 1.40 s), which raises update frequency and so the share of time spent re-prefilling. PipelineRL compared the two only at 7B by KL.
- **Follow-up searches:** the PipelineRL/in-flight search above; "partial rollouts staleness ..." (shared).
- **Later work found:** PipelineRL [L918] (KL only, 7B), StaleFlow [L919] lists abort, recompute and migrate as options without a cost model. Not answered as a cost curve.
- **Smallest hardware:** the cost side fits on one GPU: a vLLM engine with N in-flight long sequences and a forced weight reload every k decode steps, measuring re-prefill time against context length. The accuracy side needs an 8-GPU RL loop.

### I4. Speculative decoding for the rollout tail

- **Source kind:** small-scale gap in RhymeRL/RollPacker (no tail-batch analysis).
- **Question:** As the tail shrinks the batch, when should speculative decoding switch on, and with which drafter?
- **Status:** largely answered. SpecActor [L923] handles large per-worker batches with decoupled verification and picks drafters online; TLT [L924] adapts per batch; Seer [L916] does grouped speculative decoding. Weak seed; listed for completeness. One follow-up search ran ("speculative decoding RL rollout long-tail generation small batch arxiv 2025 SpecActor FastGRPO").

### I5. Parallel sampling under multi-tenant load

- **Source kind:** small-scale eval and stated limitation (L903: FCFS; L905 batch emulated by threads; L907 single 4090).
- **Question:** When branch-heavy requests (best-of-n, tree search) share an engine with ordinary requests, how should branches be pruned and scheduled, and does prefix sharing survive KV eviction under load?
- **Why scale-sensitive:** all evaluations use one server, low fixed rates, or one request at a time. FlashTTS states its benefit shrinks with more memory, so 80 GB GPUs may erase it.
- **Follow-up searches:** none beyond the discovery search; not among the three most promising.
- **Smallest hardware:** one GPU with a 7B to 8B model and a mixed arrival generator.

## Coverage

- **Searched:** reasoning serving schedulers and early exit; parallel sampling / best-of-n / tree search serving; RL rollout systems (verl, RLHFuse, StreamRL, AReaL, RhymeRL, APRIL, RollPacker, Seer, Laminar); partial-rollout staleness; in-flight weight updates and KV handling; speculative decoding for rollouts; vLLM thinking-budget feature.
- **Opened but incomplete:** Dynasor main-body Section 6 was quoted only in part (first pass); Laminar Appendix C discussion and StaleFlow conclusion were past the fetched window; DEER GPU type not stated in the fetched text; RhymeRL does not name its GPU model.
- **Seen only in search results, not opened, not in the ledger:** vLLM PR #37112 (reasoning_budget), LoongSage (2610.16352), KnitTrans (2610.32389), DAS (2511.13841), EfficientRollout (2606.18967), ACER thesis, DREX (2512.15705), Olmo 3 and Motif 3 reports, Kimi k1.5 partial rollouts, SGLang fork primitive docs.
- **Fetch failures:** none.
