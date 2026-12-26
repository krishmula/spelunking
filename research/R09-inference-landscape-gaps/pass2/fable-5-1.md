# Pass 2 review: fable-5-1

Reviewer: Claude Fable 5.1, acting as hostile top-venue reviewer. Date: 2026-12-02.
Scope: the six narrowed cards C3', C4', C5', C7', C12', C13' in candidates.md. Read-only except this file.

## Tools available

- Exa `web_search_exa` and `web_fetch_exa` (used for all searches and page opens).
- `WebSearch` (deferred, not needed).
- `gh` CLI for GitHub state. Worked for most of the session; the last batch (GAIE issues #2102/#1406, vLLM and FlashInfer "batch invariant" PR searches, vLLM `thinking_token_budget` issues) failed with "error connecting to api.github.com" and was not rerun. Those checks are marked Open below.

Ledger conventions: `[Lnnnn]` means the source is already in ledger.tsv and is not relisted under "New sources". One ledger mismatch: L1707 is titled "vLLM issue 62442" but the issue I opened with that content is vLLM #49013 (closed 2026-07-18). The ledger title or URL needs checking.

Failed fetches: none of the fetches below failed. gh network failure as noted.

---

## C3' Thinking budgets and KV-bound elasticity

### 1. Shortest rejection

The superlinear throughput gain from cutting per-request KV residency is already measured by the KV-compression line (ThinKV batch 13 to 290, 15.8x; AbridgeKV 1.05x/1.38x/2.43x at batch 1/8/32), and the closed-form Little's-law model in candidates.md predicts a budget's elasticity from (P, L, pool) with no experiment. Sweeping a budget knob confirms a known curve.

Counter I accept: no opened source varies a thinking budget together with pool size and reports elasticity, and LearnStop measured ~1.0 at batch 16 while the oracle model says 1.8. That disagreement is the only live question and it is runnable on Colab. So this is a MEASURE-FIRST, not a kill.

### 2. Attacks

- Novelty. Narrow. No paper reports throughput elasticity vs thinking budget. But ThinKV, AbridgeKV and ReasonAlloc all state the mechanism (KV residency sets max batch, batch sets throughput) and measure it with KV compression instead of a budget. Source: ThinKV, AbridgeKV, ReasonAlloc (new, below).
- Adjacent work. Narrow. Dual-Pool Token-Budget Routing (2604.08075) sizes pools by L_total ≤ 8192 to eliminate preemption; same lever, applied as routing not budgeting. Source: new, below.
- Combination. Survives. Budget + pool size + admission (kv_cache_watermark) is not combined in any opened source. Source: vLLM `benchmarks/kv_cache_watermark.sh` (seen in pass 1, ledger).
- Simplicity. Open. The simplest baseline is "set max_tokens = budget" with no engine change; the candidate must beat it, and LearnStop's 0.98–1.01 TPOT ratio suggests the engine-side gain is small at batch 16 [L1606]. Resolved only by the sweep.
- Scale. Open. On Colab (one GPU, 4B–8B model) KV-bound regimes exist (ReasonAlloc: batch 4 at 8K drops to 2 at 16K on 14B). On H200-class with FP8 KV the pool is rarely the limit (vLLM V4.1-Flash blog: "KV capacity rarely limits batch size"). So elasticity depends on model/hardware and the result may not transfer. Source: new, below.
- Oracle. Open. The pass 1 oracle (1.8) vs measured (1.0) gap is the thesis; must be measured before anything else.
- Correctness. Survives. Throughput is a direct measurement.
- Feasibility. Survives. Colab T4/L4 with a 4B reasoning model and vLLM; 1–2 days.
- Relevance. Survives. Reasoning serving under KV pressure is a live production issue (PreemptBench EMNLP Industry 2026; vLLM budget issues [L1607][L1608]).
- Scoop risk. Narrow. Three groups (NVIDIA, Princeton/MSR, Tsinghua) published the mechanism as compression papers in 2026; a budget-axis version is one figure away for any of them.

### 3. New sources

- ThinKV: Thought-Adaptive KV Cache Compression for Efficient Reasoning Models. 2026 (arXiv 2510.01290, NVIDIA Research / Georgia Tech). https://arxiv.org/abs/2510.01290. Quote: "main throughput gains come from ThinKV's ability to sustain larger and more efficient batch inference"; Table 3 FullKV batch 13 / 297.5 tok/s vs ThinKV batch 290 / 4688.4 tok/s at 2048 budget, "15.8× throughput gain". Proves: cutting KV residency per request raises max batch and throughput superlinearly on one GPU. Does not prove: anything about a thinking budget or pool-size sweep.
- AbridgeKV (title on page): KV compression for reasoning. 2026 (arXiv 2610.20641, Princeton / Microsoft Research). https://arxiv.org/abs/2610.20641. Quote: "1.05×, 1.38× and 2.43× full KV's throughput at batch 1, 8 and 32" with 3.54× smaller resident KV. Proves: the gain is batch-dependent and grows with batch, which is exactly the elasticity curve C3' wants. Does not prove: elasticity of a budget rather than a compressor.
- ReasonAlloc: Hierarchical Decoding-Time KV Cache Budget Allocation for Reasoning Models. 2026 (arXiv 2606.11164, Tsinghua / CityU HK). https://arxiv.org/abs/2606.11164. Quote: "The continuous accumulation of the key-value (KV) cache during decoding becomes a major memory bottleneck and reduces batch size and inference throughput"; pass-1 full text: "maximum batch size drops from 4 at 8K generation to 2 at 16K generation, yielding only 39.66 tokens/s". Proves: KV-bound regime exists at 14B on one GPU with 8K–16K outputs. Does not prove: budget elasticity.
- Dual-Pool Token-Budget Routing for Cost-Efficient and Reliable LLM Serving. 2026 (arXiv 2604.08075, Xunzhuo Liu et al.). https://arxiv.org/html/2604.08075. Quote: "The short pool serves requests with L_total ≤ 8192 tokens ... no request can exceed its allocated KV budget, eliminating both OOM and preemption"; preemption 47.3‰ → 8.7‰. Proves: bounding total tokens per pool removes preemption at 90% utilization. Does not prove: throughput elasticity vs budget.
- What Signal Does Preemption Need? Benchmarking Preemption-Target Selection for SLO-Aware Reasoning LLM Serving (PreemptBench). 2026, EMNLP Industry. https://aclanthology.org/2026.emnlp-industry.145.pdf. Quote: "Truncating the R1D-Qwen and R1D-Llama decode budgets removes observed 1200–1800 s misses ... Because 13–51% of accepted requests then stop at the cap, this changes the deployed workload". Proves: decode caps are already studied as a serving intervention on one H200 and change the workload. Does not prove: elasticity or pool sizing.
- Serving DeepSeek-V4.1-Flash at Scale: vLLM Matches DeepInfer and Scales to GB300 NVL72. 2026-10-23, vLLM blog. https://vllm.ai/blog/2026-10-23-deepseek-v41-flash-pd-wide-ep. Quote: "KV capacity rarely limits batch size. The KV cache fits comfortably in HBM". Proves: on frontier hardware with compressed KV the premise (KV-bound decode) can fail. Does not prove: that it fails on dense models or small GPUs.
- Agentic Serving Qwen3.8-27B (PDF, softmaxxer101, 2026-11-16; author handle only, venue none). Opened in pass 1. Quote: reasoning_effort low vs xhigh at c=2 shows "no significant difference". Proves: at batch 2, budget does not change throughput. Does not prove: anything at higher batch.
- (Already ledger: LearnStop [L1606], Dynasor [L1605], 2508.06133 memory-constraint model seen in pass 1, vLLM budget issues [L1607][L1608].)

### 4. Queries

- Exa: "thinking budget reasoning length cap throughput KV cache batch size elasticity vLLM SGLang 2026"
- Exa: "KV cache compression reasoning models throughput batch size gain tokens per second"
- Exa: "measured request throughput or goodput gain versus reasoning token budget cap in vLLM or SGLang when KV cache memory is the bottleneck, preemption, batch size growth, early exit serving evaluation 2026"
- gh: `thinking_token_budget` issues in vllm-project/vllm (network failure, Open).

### 5. What would change my mind

A source that sweeps budget × pool size and reports elasticity, in either direction, would close it (kill if measured, survive-as-confirmation if the oracle is right). Toward Survives: a Colab run where elasticity exceeds 1.3 at batch ≥ 16 on a 4B dense model, which would contradict LearnStop and make the pool-sizing story worth a chapter. Toward Kill: elasticity ≤ 1.05 across the sweep, which means the budget is just max_tokens.

### 6. Compute

- Ideal: one H100/H200, Qwen3-8B or R1-Distill-14B, vLLM, 5 budgets × 4 pool sizes × 3 seeds, ~40 GPU-hours.
- Lower-resource: Colab L4 (24 GB) or T4, Qwen3-4B, vLLM with `--gpu-memory-utilization` swept 0.5–0.9 as the pool knob, budgets 1k/2k/4k/8k, ~10 GPU-hours. Local screening on the Mac with MLX for batch 1–4 only (does not reach the KV-bound regime).
- Estimate: 1–2 weeks including scripts. No blocker.

---

## C4' Grammar bitmask staging/fill/apply decomposition

### 1. Shortest rejection

The decomposition and the fix already exist upstream: vLLM #49013 bisected the 2x regression to the staging rewrite in #45424, #49919 (merged 2026-08-04) fixed the root cause (OpenMP thread spin, "Fixes #49013"), #49780 showed preallocated pinned buffers restore parity, and #61456 measured mask fill at 25% of the decode step at batch 64 and halved it. The remaining work is a changelog, not a thesis. Kill.

### 2. Attacks

- Novelty. Kill. Every stage (staging copy, fill, apply) has an upstream measurement and a merged or proposed fix. Sources: #49013, #49780, #49919, #61456, #21862, #24300 (new, below).
- Adjacent work. Kill. XGrammar-2 reports within 6% at batch 128 [L1704]; AWS Neuron publishes a per-stage budget (0.12 + 0.24 + ~0 ms) for its port. Source: new, below.
- Combination. Narrow. Overlapping bitmask build with the forward pass (#24300, +31.5% req/s, closed needs-rebase) is unmerged. That is an engineering PR, not research.
- Simplicity. Kill. The simple baseline is "upgrade vLLM past 0.11" and the 2x gap is gone.
- Scale. Survives. Batch 8–64 is reachable on one GPU.
- Oracle. Kill. Pass 1 oracle gap 5–27% at batch 8–32 on vLLM 0.23 [L1706] predates #49919 and #61456; post-fix gap is the 6% of [L1704] and the 11.2% mask share of #61456.
- Correctness. Survives.
- Feasibility. Survives. Colab is enough.
- Relevance. Narrow. Still relevant to vLLM users on old versions; not to the research community.
- Scoop risk. Kill. Already scooped by maintainers.

### 3. New sources

- vLLM issue #49013: structured outputs ~2x decode throughput regression (closed 2026-07-18). https://github.com/vllm-project/vllm/issues/49013. Quote: "~12.6 MB freshly allocated (normally pinned) host tensor per engine step"; "Concurrency-gated: at concurrency 1, guided ≈ free (0.93s vs 0.99s). The collapse only appears at concurrency 8+"; OMP_NUM_THREADS=12 gives 1.07 s / 738 tok/s. Proves: the regression was bisected and explained upstream with the same staging/fill decomposition. Does not prove: per-stage costs on current main.
- vLLM PR #49780: preallocated CpuGpuBuffer for grammar bitmask (closed, superseded). https://github.com/vllm-project/vllm/pull/49780. Quote: "Guided decoding returns to parity with unguided on the same build (1.07 s vs 1.11 s p50)"; 115 → 740 tok/s on B300. Proves: staging alone accounted for the whole gap at that version.
- vLLM PR #49919 (merged 2026-08-04, njhill): set torch CPU threads to 1 after warmup. https://github.com/vllm-project/vllm/pull/49919. Quote: "This is the root cause of the 2-6x structured-output decode throughput regression reported in #49013"; "Fixes #49013". Proves: root cause fixed upstream before the thesis would start.
- vLLM PR #61456 (2026-10-13): faster bitmask fill. https://github.com/vllm-project/vllm/pull/61456. Quote: "bitmask fill is about 25% of the decode step at batch 64"; 15.2% faster end-to-end at batch 64; mask share 24.9% → 11.2%; batch 1–4 unchanged. Proves: the fill stage has been measured and optimized at the batch sizes C4' targets.
- vLLM PR #21862 (2025-07): parallel bitmask fill above 128 requests, 92 → 148 req/s. https://github.com/vllm-project/vllm/pull/21862. Proves: fill parallelism threshold exists and was tuned.
- vLLM PR #24300 (closed, needs-rebase): overlap grammar_bitmask in gpu_runner, +31.5% req/s. https://github.com/vllm-project/vllm/pull/24300. Proves: the overlap idea is proposed; unmerged. Does not prove: that it works on current main.
- AWS Neuron structured-output doc. https://awsdocs-neuron.readthedocs-hosted.com (page opened in pass 1). Quote: "Scheduler: grammar bitmask computation ~0.12 ms; Model runner: bitmask unpacking + transfer ~0.24 ms; Forward pass delta ~0 ms; Total ~0.4 ms". Proves: a vendor publishes the per-stage budget. Does not prove: GPU numbers.
- mlinterviewnotes structured-output lab page (blog, no author/venue; opened pass 1). Quote: "The copy is not your problem." Proves: a tutorial already walks the same decomposition. Low weight.

### 4. Queries

- Exa: "structured output grammar bitmask overhead decomposition vLLM XGrammar decode step batch"
- gh: `gh issue view 49013`, `gh pr view 49780 49919 61456 21862 24300` in vllm-project/vllm (all succeeded earlier in session).

### 5. What would change my mind

A measurement on vLLM ≥ 0.33 showing a ≥ 20% structured-vs-unstructured gap at batch 16–64 that is not the fill stage. Then there would be an unexplained residue. Nothing opened suggests one.

### 6. Compute

- Ideal and lower-resource are the same: one Colab GPU, vLLM main, Qwen3-4B, JSON schema workload, batch 1–64; ~4 GPU-hours. Mac MLX cannot run XGrammar's CUDA apply path at scale.
- Not a blocker; the kill is on novelty.

---

## C5' Prefix-aware multi-router herding

### 1. Shortest rejection

Dynamo has already measured decode-stage herding across N routers (PR 19491: 19 frontends, 42.7 vs 20.9 ms ITL) and is shipping replica-sync, temperature and a two-tier cost function; the P2P paper already measures stale-metadata prefix hotspots as a function of polling period (74.8% → 42.2%). What remains is a knob study on their simulator.

Counter I accept: no source measures prefix-stage herding with R routers under an affinity-preserving fix (power-of-d with cache tier, deficit-aware temperature); llm-d documents the problem and runs a single router to dodge it; PR 19491 is still open. The Combination attack survives and the simulator runs on the Mac. Strongest of the six.

### 2. Attacks

- Novelty. Narrow. Herding itself is measured (Dynamo PR 19491 [L1717], DEP #17639 [L1718]). The prefix × R-router × affinity-preserving-fix cell is empty in every opened source.
- Adjacent work. Narrow. P2P network paper (2606.17059 [L725][L1723]) measures stale-metadata hotspots vs polling period with push-back; it is a P2P setting, not R stateless routers over one pool. CacheRoute blog review shows stale plan −3.0 pp hit, +858 ms p99 (seen pass 1, in ledger as L710 context).
- Combination. Survives. Power-of-d + cache tier + per-router load share 1/N is not in Dynamo 1.7 (two-tier is load-first then cache, not power-of-d), not in llm-d (single replica), not in GAIE (HA issue status Open, gh failed).
- Simplicity. Open. The simple baseline is "one router" (llm-d's choice) or "replica-sync on" (Dynamo). The candidate must show a case where both fail: many routers for availability and sync lag. The Serving Stack post shows one replica getting 31–32.5% of requests on 8 replicas with a single router; with R routers that gets worse, but nobody has the number.
- Scale. Open. Herding scales with R and arrival rate; the simulator can go to R = 32, but the real test needs ≥ 8 replicas and ≥ 4 routers, which the thesis cannot afford. MEASURE-FIRST in simulation.
- Oracle. Open. No oracle number exists for prefix-stage herding; pass 1 had only decode-stage (2x ITL).
- Correctness. Survives. Simulation plus a small real run on Colab with 2 engines is auditable.
- Feasibility. Survives for simulation; Narrow for real deployment (2 engines max on Colab).
- Relevance. Survives. Dynamo removed power-of-two in 1.7.0 and is changing defaults in 1.8; GAIE and llm-d both document the HA-router gap.
- Scoop risk. Narrow. Dynamo (NVIDIA) owns the testbed and the simulator; they could publish the knob study any month. The P2P paper (UT Austin) is the closest academic group.

### 3. New sources

- Dynamo v1.7.0 release notes (2026-11-24, GitHub ai-dynamo/dynamo). https://github.com/ai-dynamo/dynamo/releases/tag/v1.7.0. Quote: "The `power-of-two` router mode is removed (#17899)"; 1.8 will default to `dynamo-two-tier-cost-fn` (load tier first, then cache tier; ported from SGLang cache_aware_zmq). Proves: Dynamo is actively changing the routing policy space and dropped power-of-d. Does not prove: multi-router behavior of the new default.
- llm-d precise-prefix-cache-routing README (GitHub llm-d). https://github.com/llm-d/llm-d (guides/precise-prefix-cache-routing). Quote: "The router runs as a single replica: the token-load-scorer's in-flight token accounting is local to each router process, so two active-active replicas would each see only half the per-endpoint load and mis-gate the affinity filter." Proves: llm-d knows the R-router problem and sidesteps it. Does not prove: magnitude.
- The Serving Stack, "Prefix-Aware Routing Across Replicas" (2026-11-19, blog). https://theservingstack.com (post opened pass 1). Quote: Zipf hot prefixes on 8 replicas: llm-d 0.94 cached but 3.18/2.99 req/s vs Service 3.35 req/s, one replica 31–32.5% of requests; Mooncake agent trace "the router did not matter". Proves: prefix affinity alone herds even with one router on skewed prefixes, and on a real agent trace routing policy was irrelevant. Does not prove: R-router effect.
- CacheRoute review blog (Zhou, 2026-08-22). Quote: stale plan −3.0 pp hit, +858 ms p99; rewarming −13.6 pp. Proves: staleness cost on planned routing. Low weight (blog).
- (Already ledger: Dynamo PR 19491 [L1717] state OPEN as of 2026-11-25; DEP #17639 [L1718] "each replica sees about 1/N of the requests in flight"; router-operations doc [L1715] replica-sync fire-and-forget drops newest event when full; P2P paper [L725][L1723] hotspot 64.9–75.7% vs 28.7% baseline, 88.1% skewed, "as polling slows from 20 ms to 300 s, peak load falls from 74.8% to 42.2%"; GAIE PR 1851 [L1721]; GRID [L822]; CacheRoute [L710].)

### 4. Queries

- Exa: "multiple KV-aware routers herding prefix cache routing stale load replicas Dynamo llm-d"
- Exa: "Dynamo router replica sync RFC multi frontend prefix routing imbalance"
- gh: `gh pr view 19491 --repo ai-dynamo/dynamo` (OPEN); `gh issue view 2102 / 1406 --repo kubernetes-sigs/gateway-api-inference-extension` (network failure, Open).

### 5. What would change my mind

Toward Kill: Dynamo 1.8 release notes or a PR showing two-tier cost function measured across ≥ 4 frontends with the herding gone; or a GAIE paper on HA EPP routing with numbers. Toward Survives: the simulator showing a regime (R ≥ 4, Zipf prefixes, sync lag ≥ 100 ms) where replica-sync and two-tier both herd and power-of-d with cache tier does not; then a 2-engine Colab run confirming direction.

### 6. Compute

- Ideal: 8 engine replicas (8× L4 or A10) + 4 router replicas, Dynamo or llm-d, Zipf and Mooncake traces; ~100 GPU-hours. Access path: cloud credits or a lab cluster; unconfirmed.
- Lower-resource: discrete-event simulator on the Mac (Dynamo has a trace-replay retune loop in 1.7; or write one, 500 lines); then Colab with 2 vLLM engines on one GPU (two small models or MPS) and 2 router processes to check direction; ~6 GPU-hours.
- Estimate: 3–4 weeks for simulator + small real run. The real multi-replica run is blocked, which is a blocker not a rejection.

---

## C7' Batch-invariant MoE EP decode

### 1. Shortest rejection

NVIDIA and vLLM published bitwise-consistent DP8/EP8 decode in 2026-10 using exactly the proposed mechanism (local FP32 slot-order combine, DeepEP LL fixed shape) and got it 3.2% faster than baseline after attributing the earlier 33% gap 83% to non-overlappable LL communication; LLM-42 (SOSP'26) already measures the cost of determinism modes at TP-4 and shows SGLang's are not deterministic. What is left is TP > 1 and cross-node, which needs ≥ 8 GPUs the thesis does not have.

### 2. Attacks

- Novelty. Narrow. The EP-8 single-node cell is published. Residue: EP across nodes, TP > 1 with EP, and whether EP-width invariance (EP8 vs EP32) holds under NVLink one-sided combine. Source: vLLM bitwise-consistent blog (new, below).
- Adjacent work. Narrow. LLM-42 (SOSP'26) [L1535] PDF: "SGLang det modes on Qwen3-30B-A3B TP-4 are not deterministic!"; vLLM deterministic tree allreduce "10−20× lower bandwidth"; LLM-42 0.96×/0.89× at 2%/5% deterministic traffic. Proves cost of determinism is measured at TP-4; EP cost not isolated.
- Combination. Narrow. NVLink one-sided combine (2611.13188) "pushes each partial result when it is ready" so it is order-dependent; combining batch invariance with the fastest combine is open. But testing it needs GB200/NVL72.
- Simplicity. Kill at EP ≤ 2. Pass 1 established EP2 is bit-exact already; minimum interesting test is EP4, which is 4 GPUs.
- Scale. Kill for this thesis. 4–8 GPUs with NVLink and DeepEP are required; Mac and Colab cannot run DeepEP.
- Oracle. Open. The blog gives the oracle: 33% slower before, 3.2% faster after; the residual for TP > 1 is unmeasured.
- Correctness. Survives. Bitwise checks are exact.
- Feasibility. Kill. Compute blocker on top of a mostly closed question.
- Relevance. Survives. RL rollout consistency is a live need (blog, LLM-42, DeepEP issues #689/#820/#589 all still open).
- Scoop risk. Kill. NVIDIA, vLLM, SGLang and FlashInfer (PR 9283 [L1534]) are all on it; FlashInfer EP follow-up pending.

### 3. New sources

- Finish RL Training Faster: Bitwise-Consistent On-Policy RL with vLLM (title as on page). 2026-10-14, vLLM blog (Yan Bai, NVIDIA; Ao Shen, Inferact). https://vllm.ai/blog (post opened pass 1). Quote: "EP merge is local. The all-to-all only moves data. Expert outputs return to the token's owning rank and are accumulated in FP32 in top-k slot order, independent of EP=8 vs 32"; "86 serial all-to-alls per step that cannot overlap compute"; "the consistent version started 33% slower than the baseline, about 83% of it from non-overlappable LL communication"; "With matched transport and the shared expert on an auxiliary stream, the consistent version was 3.2% faster than the baseline (16834 vs 16313 tok/s)"; "TP>1 and decode context parallel… not supported yet". Proves: the C7' mechanism is implemented and costed at DP8/EP8 on GB200. Does not prove: cross-node or TP > 1.
- One-Sided NVLink Communication for MoE (title as seen on abstract; arXiv 2611.13188, NVIDIA). https://arxiv.org/abs/2611.13188. Quote: 1.2–3.0× faster than DeepEP; Sentinel combine "pushes each partial result when it is ready". Proves: the fastest combine is order-dependent, so invariance costs something there. Does not prove: how much.
- LLM-42 SOSP'26 PDF (Gond, Kamath, Ramjee, Panwar; MSR India / UW). URL as in [L1535] (arXiv html in ledger; PDF opened). Quote: SGLang det modes "are not deterministic!"; vLLM det tree allreduce "10−20× lower bandwidth"; 0.96×/0.89× at 2%/5% det traffic. Already ledger (L1535); listed for the PDF quote.
- ZCache blog "MoE parallelism in vLLM" (Charles Zhu, 2026-06-08). Quote: vLLM single-node DP+EP uses AgRsAll2AllManager; comm 47% of GPU-busy time; `use_all2all_kernels = dp_size > 1 and use_ep`. Proves: default single-node EP path is allgather/reduce-scatter, not DeepEP, so batch dependence differs by path. Low weight (blog).
- (Already ledger: DeepEP #689 [L1531], #820 [L1532], #589 open; FlashInfer PR 9283 [L1534]; 2511.17826 [L1307] BIO+TBIK overhead 22–63%; Detent [L1525].)

### 4. Queries

- Exa: "batch invariant deterministic expert parallel MoE decode all-to-all combine order vLLM SGLang DeepEP cost"
- gh: `gh issue view 689 820 589 --repo deepseek-ai/DeepEP` (open); `gh search prs "batch invariant" --repo vllm-project/vllm` and flashinfer (network failure, Open).

### 5. What would change my mind

Toward Survives: evidence that EP8 vs EP32 or cross-node LL mode breaks the blog's invariance claim, and access to 8 GPUs. Toward Kill (full): FlashInfer merging batch-invariant EP combine with a benchmark table, which the pending follow-up to PR 9283 would be.

### 6. Compute

- Ideal: 8× H100/H200 NVLink node with DeepEP, DeepSeek-V3-class or Qwen3-235B-A22B, vLLM main; ~60 GPU-hours. Access path: none confirmed.
- Lower-resource: 4× A100 (EP4) with DeepEP normal mode and Qwen3-30B-A3B; ~20 GPU-hours. Still unavailable. Mac/Colab: only EP1 simulation of combine order with synthetic FP32 sums (proves nothing about comm).
- Blocker. Not the rejection; the rejection is novelty.

---

## C12' Speculative decoding break-even vs EP/TP

### 1. Shortest rejection

No paper varies EP, but Cohere's 2610.38981 already shows the parallelism axis shifts the break-even through per-GPU shard size (TP1 → TP2 raises target efficiency 0.630 → 0.697), and production blogs already show MTP flipping sign with concurrency (vLLM GB300: worse above 256; AMD: 2.11× at c=1 to 1.25× at c=64) and draft communication offsetting wide-EP gains at DEP32. The EP sweep is one appendix table for any of those teams and needs 8–32 GPUs the thesis lacks.

### 2. Attacks

- Novelty. Survives narrowly. No opened source reports speedup vs EP width at fixed batch with the draft's all-to-all cost isolated.
- Adjacent work. Narrow. 2610.38981 (TP axis, target efficiency), vLLM V4.1-Flash blog (DEP4 → DEP32 at 64 req/GPU, "the draft's communication overhead also starts to offset the benefits"), LMSYS V4-Pro H20 (DP16-EP16 vs DP32-EP32, 3.6–20% per-GPU with MTP, no no-MTP table). Sources: new, below.
- Combination. Survives. Expert-union model (draft tokens hit more experts) × EP width is unmodeled in any opened source; Open Models Almanac gives a roofline but no EP term.
- Simplicity. Open. Simplest baseline: "turn MTP off above concurrency X" (vLLM GB300 blog already gives X ≈ 256 for EP2). The candidate must predict X as a function of EP, which no one has done.
- Scale. Kill for this thesis. EP ≥ 8 needed; multi-GPU unconfirmed.
- Oracle. Open. Roofline (Almanac: verify step 1.38× plain at five drafts, 405 sequences) exists but is computed, not measured, and has no all-to-all term.
- Correctness. Survives.
- Feasibility. Kill. Compute blocker.
- Relevance. Survives. Every wide-EP deployment blog in 2026 tunes MTP by hand.
- Scoop risk. Narrow. Cohere, vLLM, LMSYS, AMD each have the hardware; vLLM's blogs are already half the study.

### 3. New sources

- Cohere speculative decoding tensor-parallel study (title as on page; arXiv 2610.38981; Ranjan, Teru, Venkitesh, Locatelli). https://arxiv.org/html/2610.38981. Quote: "increasing TP or using lower precision increases target efficiency at batch size 1 and shift peak speedup toward smaller batch sizes"; Qwen3-30B TE 0.630 → 0.697 (TP1 → TP2 bf16), 0.818 FP8 TP1, 0.860 FP8 TP2; mechanism L2 reuse of smaller shards; long-context KV limits batch to 24. Proves: parallelism width shifts break-even; mechanism is per-GPU shard size. Does not prove: EP or all-to-all effects.
- Open Models Almanac (2026-11-11, web page, author not stated). Quote: "With data-parallel attention and 405 sequences the verify step is 1.38 times a plain step at five drafts; three and five drafts tie at 2.1× and seven falls to 2.0×". Proves: a roofline model of draft depth vs batch exists. Does not prove: measured, nor EP.
- vLLM GB300 DeepSeek-R1 blog (2026-02-13). https://vllm.ai/blog (post opened). Quote: EP2 MTP "higher throughput than disabling MTP… within a certain concurrency range (<=256)… throughput drops sharply when MTP is enabled under high concurrency"; ISL=2k/OSL=64 MTP worse at both ends. Proves: MTP sign flips with concurrency at EP2. Does not prove: dependence on EP.
- LMSYS DeepSeek-V4-Pro on H20 (2026-08-19, blog). https://lmsys.org/blog. Quote: DP16-EP16 vs DP32-EP32 "3.6%–20% higher per-GPU throughput" at 16/32 req per rank with MTP; tables C.1/C.2 concurrency 1–32 per rank; no no-MTP table. Proves: EP width changes per-GPU throughput with MTP on. Does not prove: the MTP-specific component.
- vLLM V4.1-Flash P/D wide-EP blog (2026-10-23). https://vllm.ai/blog/2026-10-23-deepseek-v41-flash-pd-wide-ep. Quote: "At DEP32, the draft's communication overhead also starts to offset the benefits of wider parallelism"; Figure 2 "DSpark with 3 draft tokens at a fixed 3.25 accepted tokens per step". Proves: the draft's EP comm cost is observed at DEP32. Does not prove: the curve, since no no-draft comparison.
- AMD MI300X MTP blog (ROCm blog, 2026). Quote: 2.11× at c=1 → 1.25× at c=64. Proves: concurrency erosion on AMD. Does not prove: EP.
- Medium post GLM-4.7-Flash EAGLE3 vs MTP (2026-04-21, single H100). Quote: MTP 1.28× at c=32. Low weight.
- (Already ledger: 2609.22156 [L1810], 2610.38981 abs [L1811], SGLang MTP blog [L1816], [L1812]–[L1815].)

### 4. Queries

- Exa: "speculative decoding MoE expert parallel all-to-all draft tokens expert union throughput break-even"
- Exa: "MTP speculative decoding wide EP DEP32 throughput concurrency drop vLLM SGLang 2026"
- gh: none.

### 5. What would change my mind

Toward Survives: confirmed access to an 8-GPU node, plus the expert-union model predicting the DEP32 flip in the vLLM blog within 10%. Toward Kill: a Cohere or vLLM appendix sweeping EP at fixed batch with MTP on/off.

### 6. Compute

- Ideal: 8–32× H100/H200 or GB200, DeepSeek-V3/V4-Flash, vLLM with DSpark/MTP, EP ∈ {2, 4, 8, 16, 32}, batch 8–256; ~200 GPU-hours. Access: none.
- Lower-resource: 4× A100 with Qwen3-30B-A3B MTP, EP ∈ {1, 2, 4}; ~30 GPU-hours. Access: none. Mac/Colab: analytical model only (expert-union counting with real routing traces from a 30B-A3B run at EP1 on Colab), which is a modeling contribution not a measurement.
- Blocker.

---

## C13' Encoder-prefill-decode disaggregation with online offload ratio

### 1. Shortest rejection

Resonator (ISCA 2026) already switches encoder data/tensor-parallel plans at runtime per batch with near-zero overhead, Dynamo's encoder-autoscaling DEP proposes the same T_e(1−hit)/T_p signal, and EAServe states the online windowed-κ extension in one sentence; the measured oracle gap between fixed modes is ~10%, so online s is a control-loop refinement with a 10% ceiling.

### 2. Attacks

- Novelty. Narrow. Online adaptation of encoder placement exists (Resonator, TriInfer "automatically adjust the appropriate disaggregation method based on historical trace", CoEncode per-tenant share). The specific closed-form s* with online κ is EAServe's stated future work.
- Adjacent work. Narrow. HyperFlexis (Huawei/SFU) explicitly does not switch between colocated and disaggregated ("this work does not aim to decide when colocated or disaggregated deployments should be used, nor does it address dynamic switching"), which leaves text-only P/D switching open but that is not C13'.
- Combination. Narrow. s* + deficit routing + per-micro-batch SM re-split under drifting λ is not measured anywhere, but EAServe names it.
- Simplicity. Open. Simplest baseline: pick s once per hour from a λ estimate. Must show drift fast enough that hourly re-pick loses more than the 10% ceiling, which no trace opened here supports.
- Scale. Narrow. Needs ≥ 2 GPUs (encoder vs LLM) for a real split; Colab has one.
- Oracle. Open. ~10% gap between fixed modes [L1817]; NVIDIA blog says homogeneous disaggregated "always underperforms the colocated encoder setup" [L1821]. Ceiling is small.
- Correctness. Survives.
- Feasibility. Narrow. One-GPU emulation with time-sliced encoder is possible but the SM-split mechanism needs MPS or green contexts.
- Relevance. Survives. Dynamo 1.7 ships encode-prefill-decode and image-aware routing; vLLM-Omni active.
- Scoop risk. Narrow. ICT CAS (Resonator), USTC (TriInfer), NVIDIA (Dynamo DEP #8261 + PR #8437 encode planner) are all building this.

### 3. New sources

- Resonator (ISCA 2026 PDF; Li, Zhao et al., ICT CAS). URL as opened pass 1. Quote: "inter GPU parallelism engine selects the encoder's data-parallel and tensor-parallel plan at runtime based on input resolution, batch composition, and a lightweight Performance Atlas, and switches plans with near-zero overhead"; TTFT up to 5.1×, throughput up to 3.4×. Proves: online per-batch encoder plan switching exists. Does not prove: the offload-ratio s formulation.
- TriInfer (MLSys 2026 PDF; Dong et al., USTC / JD). Quote: "automatically adjust the appropriate disaggregation method based on historical trace"; "Under the assumption of a stable workload"; up to 2.4×. Proves: trace-driven mode selection exists, offline. Does not prove: online drift handling (it assumes stable).
- CoEncode (SC26 poster). Quote: "monitors each tenant's visual-token arrival rate… selects the smallest share". Proves: online arrival-rate-driven encoder share allocation exists per tenant.
- Dynamo DEP #8261 encoder autoscaling (open, 2026-04-16) and comment by Spycsh (2026-06-09). https://github.com/ai-dynamo/dynamo/issues/8261 (or enhancements repo as opened). Quote: proposes `r = (T_e * (1 - cache_hit_rate)) / T_p; if r > threshold: scale out`; PR #8437 implements encode planner. Proves: the same ratio signal is in a planner proposal.
- HyperFlexis: Joint Design of Algorithms and Systems for Multi-SLO Serving and Fast Scaling (arXiv 2508.15919; Huawei Canada / SFU). https://arxiv.org/html/2508.15919. Quote: "this work does not aim to decide when colocated or disaggregated deployments should be used, nor does it address dynamic switching between the two." Proves: text P/D dynamic switching is still open. Does not prove: anything about encoders.
- (Already ledger: EAServe [L1820] "in production where λ drifts, κ can be recomputed periodically from a windowed arrival-rate estimate", s* = C_remote/(C_remote+C_local); vLLM EPD blog [L1817]; NVIDIA blog [L1821]; Dynamo encoder docs [L1822]; HydraInfer [L1819]; TaiChi [L1823]; [L1824].)

### 4. Queries

- Exa: "adaptive encoder offload ratio multimodal disaggregated serving online arrival rate"
- Exa: "encoder prefill decode disaggregation dynamic switching vision encoder placement runtime"
- Exa: "HyperFlexis load-driven switching between collocated and disaggregated prefill decode LLM serving paper"
- gh: `gh issue view 8261 --repo ai-dynamo/dynamo` (open).

### 5. What would change my mind

Toward Survives: a real multimodal trace (not synthetic λ steps) where hourly re-pick of s loses > 10% vs per-minute, and 2 GPUs. Toward Kill: Dynamo's encode planner (PR #8437) shipping with a ratio-driven controller and a benchmark.

### 6. Compute

- Ideal: 2–4× A100/H100, Qwen2.5-VL-72B or 7B, vLLM-Omni or Dynamo EPD, trace replay with drifting λ; ~40 GPU-hours.
- Lower-resource: one Colab L4, Qwen2-VL-2B, encoder and LLM time-sliced on the same GPU with the "remote" encoder emulated by a CPU or second process; ~10 GPU-hours. Weak because the SM-share mechanism is faked.
- Blocker for the real test (2 GPUs). Not the rejection; the rejection is the 10% ceiling plus adjacent online adapters.

---

## Ranking (strongest → weakest)

1. C5' Prefix-aware multi-router herding. Combination survives, the empty cell (R routers × prefix affinity × affinity-preserving fix) is documented as a gap by llm-d and Dynamo themselves, and the simulator runs on the Mac. MEASURE-FIRST.
2. C3' Thinking budgets and KV-bound elasticity. Oracle 1.8 vs measured 1.0 is a real open disagreement and runs on Colab in a week; but the mechanism is already published three times as KV compression, so the ceiling is a confirmation chapter. MEASURE-FIRST.
3. C12' Speculation vs EP break-even. Novelty survives (no EP sweep anywhere) and the expert-union model is a real modeling gap, but every measurement needs ≥ 8 GPUs. Blocked.
4. C7' Batch-invariant EP decode. The EP8 single-node answer is published with a 3.2% speedup; residue is TP > 1 and cross-node, both need 8 GPUs. Blocked and mostly answered.
5. C13' Online encoder offload ratio. Resonator, TriInfer, CoEncode and the Dynamo planner proposal already adapt encoder placement online; the fixed-mode oracle gap is ~10%; needs 2 GPUs. Narrow ceiling.
6. C4' Grammar bitmask decomposition. Fully scooped by vLLM maintainers (#49013, #49919 merged, #61456). Kill.
