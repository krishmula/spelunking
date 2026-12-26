# Pass 1, group p1a (C1, C6, C7)

Ledger rows L1501 to L1537 in `p1a.tsv`. All fetched 2026-12-02. Old ledger ids that matter were reopened this session and given new rows (LUMEN L1501, GhostServe L1507, FailSafe L1504, the remote-KV-tier paper L1519, Detent L1525, the vLLM and SGLang trackers L1526 and L1527, LLM-42 L1535).

---

## C1. Keeping in-flight KV through a prefill or decode instance failure in disaggregated serving

**Attacks:**

1. Novelty: Narrows. No opened source evaluates P/D specifically. LUMEN only cites DistServe [L1501], KevlarFlow is pipeline-parallel [L1502], RaidServe/FailSafe is TP [L1503] [L1504], and Tarragon is attention-expert disaggregation [L1508]. But the mechanism (keep a KV copy off the failed worker, restore it instead of re-prefilling, use a load-aware rule) already exists in all of them. DéjàVu combined disaggregation with KV replication in 2024 [L1506]. xLLM claims a production recompute-or-migrate decision for interrupted requests, with no public numbers [L1505]. What remains is the P/D-specific placement of the copy.
2. Adjacent work: Narrows. Checkpoint-or-redo given MTBF, save cost and restore cost is closed-form HPC theory (Young/Daly) [L1514]. Applying it to KV is a parameter fit, not a new primitive.
3. Combination: Narrows. The one new coupling P/D adds is that the prefill instance already holds the prompt KV after transfer. That is not new state to manage. vLLM's prefill holds the blocks under a lease (default 30 s) [L1510] [L1511]. After release, hashed blocks stay in the LRU prefix cache until evicted [L1512].
4. Simplicity: Kills. The candidate's mechanism ("retain transferred KV on the prefill side for a bounded window") is the default behavior: the lease plus the prefix cache [L1510] [L1511] [L1512]. Token-replay migration (Dynamo) [L1509] combined with prefix-aware routing back to that prefill instance turns most of the re-prefill into a cache hit. Only the generated tokens and any evicted prompt blocks get recomputed. How often that routing happens is not measured, so this kill rests on code and docs, not a benchmark.
5. Scale: Kills for goodput. Per-GPU unexpected interruptions are about 2e-5 per GPU-hour (419 in 54 days on up to 16K GPUs [L1516]). That gives one fault per 8-GPU decode instance every ~6,300 h. Infrastructure is the root cause of only ~20% of high-severity inference incidents [L1515]. The phenomenon is real per event but vanishes in steady-state averages.
6. Oracle: Kills (estimate). See the estimate below. The fleet-average goodput saved is under 1e-4 %. Per event, it is at most ~10-20% of one minute of prefill-pool capacity, before prefix-cache hits reduce it further.
7. Correctness: Narrows. The hard parts are ownership and consistency, not moving bytes: committed-token boundary, no duplicate output, lease release, and a stale owner. Dynamo is already specifying these for planned migration [L1517] and recovery policy [L1518].
8. Feasibility: Open (resource blocker). P/D on 2-4 GPUs is unconfirmed, and nothing meaningful runs on the Mac. Missing compute alone does not kill.
9. Relevance: Survives (weakly). Production stacks abort or replay [L1509], and a 2026 survey names the missing recovery model [L1513]. Node faults are a minority of incidents [L1515].
10. Scoop risk: Narrows. Dynamo has open DEPs for KV-preserving decode migration [L1517] and a unified recovery-strategy selector [L1518]. xLLM claims the decision rule already [L1505].

**Queries:**
- KevlarFlow fault tolerant LLM serving KV cache
- RaidServe LLM serving fault tolerance
- xLLM technical report arXiv fault tolerance prefill decode KV recovery
- fault tolerance prefill decode disaggregated serving decode instance failure KV cache retain prefill side recovery 2026 (extended)
- Dynamo OR llm-d OR Mooncake decode worker failure in-flight request KV migration re-prefill issue RFC
- arXiv 2026 resilient disaggregated LLM inference prefill decode failure KV cache backup host memory goodput
- "disaggregated" LLM serving "fault tolerance" decode node failure "prefill" KV preserved arXiv 2026 paper (extended)
- vLLM kv_load_failure_policy recompute KV connector failed load fallback PR
- Young Daly optimal checkpoint interval formula checkpoint restart HPC
- LLM inference serving GPU failure rate production mean time between failures inference cluster 2025 2026
- gh: ai-dynamo/dynamo "migration"; llm-d/llm-d "decode failure in-flight"; vllm "decode instance failure recovery P/D", "fault tolerance disaggregated"; vllm code search `delay_free_blocks`

Full reads: LUMEN (HTML, whole paper), KevlarFlow (HTML, whole paper), FailSafe (the arXiv HTML of RaidServe; RaidServe's own page links only OpenReview), xLLM (HTML, both halves of the 165k-character text). xLLM has no fault-recovery evaluation anywhere in the report.

**Verdict:** Kill. Prefill-side retention for a bounded window is already the default lease plus prefix-cache behavior. Generic KV checkpoint-and-restore is covered by LUMEN, KevlarFlow, FailSafe, Tarragon and GhostServe. At measured failure rates, the oracle goodput gain is negligible.

**Oracle or upside estimate (estimate):**
- Failure rate: 419 / (54 d x 24 h x 16,384 GPUs) ≈ 1.97e-5 per GPU-hour. For an 8-GPU decode instance, MTBF ≈ 6,300 h.
- Re-prefill per failure: batch 128 x 8k context ≈ 1.05M tokens. At an assumed 100k tok/s prefill pool, that is ≈ 10 s of prefill capacity.
- Fleet average: 10 s / 6,300 h ≈ 4e-7 of prefill time. Even at 1,000x that failure rate, it stays under 0.05%.
- Per event: ≈ 10-20% of one minute of prefill capacity. That is near the card's own 10% kill line, before prefix-cache hits on the prefill side remove the prompt portion.
- Reported gains vs recompute when a copy exists: 1.1-1.2x P50/P99 (GhostServe, online) [L1507] and 41.5x state recovery (FailSafe) [L1504].

---

## C6. Many engines sharing one remote KV tier: when to load and when to recompute

**Attacks:**

1. Novelty: Kills. Cake loads from the back and computes from the front of each request. Its merge point "shifts accordingly" whenever I/O or compute availability changes, so it tracks the better of loading and recomputing per request without prediction [L1520]. CacheFlow plans load-vs-recompute jointly across a batch under shared I/O [L1521]. The candidate's rule ("load if predicted load time < recompute time") is a weaker version of Cake.
2. Adjacent work: Kills. KVStream, an HPC group's work, shows uncoordinated per-replica completion-driven adaptation under contention on one shared parallel file system. It stays stable from 16 to 128 GPUs, while a static split raises mean TTFT 3.9x [L1522]. It chooses tiers rather than load vs compute, but the contention-adaptation primitive is the same.
3. Combination: Narrows. The only new constraint at N engines is the fixed per-request overhead T0. Below ~17k tokens, a remote hit loses at any bandwidth [L1519]. Cake still starts computing at once, so T0 only delays the loading half. The remaining question is whether per-engine greedy choices oscillate under shared contention. KVStream's result suggests they do not [L1522].
4. Simplicity: Kills. LMCache is adding a load deadline with recompute fallback for the not-yet-loaded part [L1523] [L1524]. With Cake-style bidirectional loading, that covers the always-load tail collapse without any predictor.
5. Scale: Open. Multi-engine contention on a shared store is "estimated, not measured" [L1519]. Cake simulated its I/O [L1520]. KVStream measured 32 replicas sharing a PFS, but for tier choice [L1522].
6. Oracle: Narrows. Against always-load, the gain can be huge: p99 83.32 s with GPUs 7% busy [L1519]. Against a Cake or deadline baseline, the remaining margin is likely a few percent (estimate, unmeasured).
7. Correctness: Kills. The problem is pure data movement and scheduling. Partial-hit semantics and late-completion cleanup are being handled in LMCache already [L1524].
8. Feasibility: Survives. A throttled store and one Colab GPU can show B versus B* [L1519]. More engines need 2-8 GPUs, which is unconfirmed.
9. Relevance: Survives. Production remote tiers do lose to recompute [L1519], and LMCache users ask for the fallback [L1523].
10. Scoop risk: Narrows. LMCache PR #5255 is open [L1524], and CacheFlow and KVStream appeared in 2026 [L1521] [L1522].

**Queries:**
- Compute or Load KV Cache? Why Not Both? Cake bidirectional prefill
- adaptive load versus recompute KV cache remote storage bandwidth contention multiple engines shared KV pool 2026 arXiv (extended)
- gh: LMCache/LMCache issues "recompute", "load or recompute", "bandwidth aware"; PRs "recompute"
- Reopened [L1519] in full for its policy, limitations and related work. Opened Cake v2, CacheFlow and KVStream (PDF, extracted).

**Verdict:** Kill. Cake's bidirectional loading already is the adaptive per-request load-or-recompute rule. KVStream shows that per-replica adaptation to shared-tier contention works without coordination at 128 GPUs. LMCache is shipping the deadline fallback. What remains, measuring whether these hold with N engines on one store, is a benchmark, not a thesis mechanism.

**Oracle or upside estimate (estimate):**
- Vs always-load: unbounded in the unstable regime (p99 83.32 s vs a stable queue [L1519]). Under ~17k tokens, recompute always wins [L1519].
- Vs Cake plus the LMCache deadline: estimated ≤5% mean TTFT. Neither has been measured with several engines.

---

## C7. What batch invariance costs under expert parallelism

**Attacks:**

1. Novelty: Narrows. Detent evaluates TP only: TP 1-8, and Qwen3-30B-A3B at TP4 runs 1.11x Stock. It has no EP, all-to-all or DeepEP [L1525]. LLM-42 has no MoE or EP [L1535]. SGLang's blog covers dense models only [L1536]. No opened paper or PR measures the cost of deterministic EP. But correctness is done upstream. vLLM made the MoE combine deterministic under DP+EP (fixed-root reduce + scatter, merged 2026-08-21) [L1528], runs DP=4+EP determinism CI on H100 and MI300 [L1529], and reports bitwise-equal GLM-4.5-Air under EP [L1526]. A deterministic EP dispatch/combine megakernel exists for training [L1533]. Remaining: the cost decomposition of deterministic EP decode.
2. Adjacent work: Narrows. Order-independent reproducible summation is an HPC primitive [L1537]. A fixed-order combine is the vLLM fix [L1528]. Porting either is engineering. Only the measurement of cost is open.
3. Combination: Narrows. Detent-style selection pinning plus a fixed combine order is A applied to B. Per-expert token counts depend on batch composition, so grouped-GEMM selection must be pinned, which Detent already does for fused-MoE rows [L1525]. A DeepEP-side comment says forward inference should not need deterministic dispatch [L1532]. That undercuts the card's hypothesis that combine order is the main cost.
4. Simplicity: Narrows. FlashInfer's batch-invariant MoE kernel runs at 0.87-1.03x the best existing backend's speed on one GPU [L1534]. The simple fixed-root reduce + scatter is already merged [L1528]. Whatever cost remains is in the communication path at EP>2 and in DeepEP or all-to-all backends.
5. Scale: Open. Combine nondeterminism appears only at DP/EP > 2; DP ≤ 2 is bit-exact [L1528] [L1530]. Cross-node all-to-all is untested anywhere I opened.
6. Oracle: Open. The best estimate is below. The margin a new mechanism could win over the upstream deterministic mode is likely ≤0.15x step time. This is unmeasured and is the first experiment.
7. Correctness: Survives (partly). Bitwise invariance across DP rank, CUDA graphs, and the topk router is a real consistency problem: router tiers bypassed the invariant path [L1526], and deterministic dispatch is not graph-capturable [L1532]. But upstream is fixing these one by one.
8. Feasibility: Open (resource blocker). The card's cheapest test, EP2 on 2 GPUs, cannot show the combine problem, because DP ≤ 2 is already bit-exact [L1528] [L1530]. The minimum is EP4 on 4 GPUs. Colab's single GPU and the Mac cannot run it.
9. Relevance: Survives. Users hit DP+EP inconsistency [L1530], RL rollout teams build deterministic EP kernels [L1533], and DeepEP is adding deterministic modes [L1531].
10. Scoop risk: Narrows (high). FlashInfer says EP batch invariance is "a later PR" [L1534]. DeepEP deterministic dispatch is in progress [L1531]. vLLM is closing gaps monthly [L1526] [L1529].

**Queries:**
- deterministic inference expert parallelism MoE batch invariant all-to-all combine order 2026 (extended)
- DeepEP combine deterministic batch invariant low latency kernel issue
- batch-invariant deterministic MoE serving expert parallel overhead measured DeepSeek SGLang deterministic inference benchmark 2026 arXiv (extended)
- reproducible floating point summation MPI allreduce bitwise reproducibility overhead ReproBLAS
- gh: deepseek-ai/DeepEP "deterministic"; sglang "deterministic expert parallel", "deterministic deepep"; vllm "batch invariant deepep" (no hits); read vLLM PRs #45683, #52231, issue #30321, FlashInfer PR #9283
- Opened: Detent HTML in full, LLM-42 HTML, the SGLang deterministic blog, and the Cursor MoK post.

**Verdict:** Narrow to "What does batch-invariant decode cost under EP4-EP8 on one node? Split it into grouped-GEMM pinning, fixed-order combine (NCCL reduce+scatter vs DeepEP), and router, against stock and the vLLM deterministic mode." This is MEASURE-FIRST. Correctness is already solved upstream, the cost is unmeasured, the scoop risk is high, and the result is a characterization rather than a new mechanism.

**Oracle or upside estimate (estimate):**
- Grouped-GEMM invariance: 0.87-1.03x the best backend's speed [L1534], and TP-only Detent at 1.11x [L1525].
- Combine: reduce-to-root plus scatter should cost at most ~2x the reduce-scatter time. If combine is 10-20% of an EP decode step (assumption), that adds ≤10-20%.
- Total deterministic-EP cost: ~1.1-1.35x. The room for a new mechanism over upstream is ≤~0.15x of step time. The card's 1.2x target may already be met by upstream defaults.
