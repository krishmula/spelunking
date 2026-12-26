# R13 pass 2 review of C1–C3 (hostile, read-only)

Tools were available: WebSearch, Exa search and fetch, Firecrawl, and curl. I wrote nothing to the repo. Upstream source and API responses went to `/tmp/r13p2` and `/tmp/sgl_decode.py` and were only grepped. I ran no subagents and no experiments.

**Outcome:** C2 narrows hard and should be rewritten from its smallest remaining core. C3 narrows to a weak residue. C1 survives only as MEASURE-FIRST measurement. None is GO.

## C1 · Disconnected safe chunk sets

**Shortest rejection.** For a fixed state, exact lookup over measured sizes already removes any decision loss. The pass 1 card says so itself. The reversal is an MLX dispatch defect that upstream fixes shape by shape: [L50] was closed on 2026-08-16, and a sibling bug, mlx#4720, is also closed. So it is a kernel bug, not a scheduling problem.

**Attacks**
1. **Novelty: Survives.** Nothing found measures the decision loss from monotone chunk search. SPEAR (new) is a second system that assumes monotonicity, which supports the gap rather than answering it.
2. **Adjacent: Narrows.** Bucket tuning [L58] and SPEAR's profiled table are the primitive. Only "when does monotone search lose" remains.
3. **Combination: Open.** The question only counts if a non-prefix feasible set changes a real decision under [L6] or SPEAR.
4. **Simplicity: Open, leaning Kill.** Sort aligned sizes by tail time and keep the largest feasible size. That costs nothing. Fixing the dispatch, as mlx PR #4237 did narrowly, removes the cause.
5. **Scale: Open.** A batch of mixed decodes may average the cliff away.
6. **Oracle: Open.** The bound is unmeasured, and the 5% margin is a heuristic.
7. **Correctness: Survives as stated.** Sequence-level equivalence [L55] is still owed.
8. **Feasibility: Survives for screening.** The M5 can run it. Proving transfer to CUDA needs a GPU.
9. **Relevance: Narrows.** Upstream treats the reversals as bugs: mlx#4198 closed and #4720 closed. Recurrence across shapes is the only relevance argument left.
10. **Scoop: Low risk.**

**What would reverse this:** reversals that persist after upstream fixes, on two or more backends, and that change a SPEAR- or [L6]-style decision by 5% or more in goodput.

**Compute:** runnable now on the M5 for screening, about 1–2 days. The decisive test needs one CUDA GPU (A100 or H100 class) for roughly 10–30 GPU-hours. That is an estimate. Access is uncertain.

## C2 · Healthy slow receiver holds back others

**Shortest rejection.** SGLang already exposes this exact trade-off as a policy. Its default `early` makes decode reserve KV before prefill runs, so a source cannot pin bytes for a receiver that has no room. The question then reduces to choosing among three existing policies, or picking vLLM's lease design over SGLang's.

**Attacks**
1. **Novelty: Narrows.** SGLang has `disaggregation_decode_allocation_policy` with three values: `early`, `prefill_complete` and `prefill_start`. It also has `optimistic_prefill_attempts`. The remaining question is per-destination adaptive choice between early and deferred reservation under skew.
2. **Adjacent: Narrows.** Receiver-first reservation is credit-based flow control [L602][L810].
3. **Combination: Open.** The gap exists only where the source holds KV through the receiver's queue, as in vLLM's lease design [L37][L47].
4. **Simplicity: Open, leaning Kill.** Run `early` against the deferred policies with tuned permits. This is the first experiment.
5. **Scale: Open.** Needs variable transfer sizes and skew.
6. **Oracle: Open.** Measure the goodput gap between static `early` and the best deferred policy. If it is under 5%, stop.
7. **Correctness: Survives as admission only** [L39].
8. **Feasibility: Open, blocked on compute.** Needs two or more decode instances and real transfers.
9. **Relevance: Open.** [L41] is a failure case. No healthy-skew trace was found.
10. **Scoop: Medium.** Upstream SGLang is actively changing these policies.

**What would reverse this:** a replay or trace in which every static policy (`early`, `prefill_complete`, `prefill_start`, each with tuned permits) loses 5% or more goodput against a per-destination choice.

**Compute:** blocked on compute. The ideal setup is 2 prefill and 2 decode H100s across two nodes with RDMA, roughly 50–150 GPU-hours. That is an estimate. A cheaper option is a single node with 4 GPUs, which loses the network skew. The Mac can only replay logs.

## C3 · CPU expert assist delays another rank

**Shortest rejection.** Alcor records every handoff in one replayed GPU graph with a single host submission. It also caps CPU work to the overlap window with a synchronous fallback. That leaves almost no per-launch slack to predict, and what remains is solved by core pinning or the existing cap.

**Attacks**
1. **Novelty: Narrows.** Alcor [L31] already treats CPU overrun as critical-path risk: *"This fallback exposes the overrun on the decode critical path."* It bounds this with an admission cap. The residue: the CPU polling worker and the rank's submission thread contend on shared host cores, which Alcor does not measure.
2. **Adjacent: Narrows.** Persistent single-kernel MoE (FlashDMoE, in R08's ledger) removes launches entirely.
3. **Combination: Narrows** to host-core contention only.
4. **Simplicity: Open.** Physical core and NUMA isolation [L30] plus Alcor's existing cap.
5. **Scale: Open.** Alcor's testbed shares one CPU across four accelerators. That is the regime where contention could appear.
6. **Oracle: Open.** Remove only the host stalls.
7. **Correctness: Survives.** Alcor computes each token-expert branch exactly once.
8. **Feasibility: Open, blocked.** No public Alcor code was found, and the test needs a multi-node AMX host.
9. **Relevance: Open.**
10. **Scoop: High.** Alcor is from 2026-12-10, and follow-up work is likely.

**What would reverse this:** with pinned cores and the cap set, a measured rank-wait increase caused by a CPU-side expert worker.

**Compute:** blocked on compute and on an implementation. The ideal setup is 2 or more nodes with 4 or more GPUs each, on AMX Xeon hosts. A cheaper option is one node with 4 GPUs sharing one CPU, which keeps the contention phenomenon but loses cross-node barriers. Roughly 50–200 GPU-hours, low confidence.

## New sources (3)

1. **SGLang `arg_groups/fields/disagg.py`**, main at HEAD `e24bf01`, fetched 2026-12-26. https://raw.githubusercontent.com/sgl-project/sglang/main/python/sglang/srt/arg_groups/fields/disagg.py
   - Quote: *"prefill_complete retains KV on prefill until prefill finishes, then admits it on decode … Default: early."*
   - Proves: a configurable decode-first reservation exists in a production engine.
   - Does not prove: the size of the goodput gap between policies.
2. **SGLang `disaggregation/prefill.py`**, same HEAD. https://raw.githubusercontent.com/sgl-project/sglang/main/python/sglang/srt/disaggregation/prefill.py
   - Quote: *"Use the queue to store requests whose bootstrap (handshake and preallocation) has not finished"*.
   - Proves: by default, prefill runs only after decode has preallocated.
   - Boundary: `can_prefill_before_bootstrap` bypasses this for optimistic attempts and deferred policies.
3. **SPEAR**, arXiv 2606.11244, 2026-06-04. https://arxiv.org/abs/2606.11244
   - Quote: *"Since T_S is monotonic, the chunk size is found efficiently using binary search over the calibrated latency table."*
   - Proves: a second deployed design assumes monotone chunk cost over a sparse grid with interpolation.
   - Does not prove: that the reversal exists on its CUDA W4 kernels.

## Queries run

- Non-monotonic prefill chunk size, tile quantization effects.
- Disaggregated prefill/decode head-of-line blocking, pinned KV, backpressure.
- vLLM NIXL prefill blocks waiting on decode pull.
- SGLang PD `PreallocQueue`, decode preallocation.
- MoE expert-parallel CPU launch delay, stragglers, CPU contention 2026.
- CPU-assisted MoE with CUDA graphs and host launch.
- Targeted fetches: Alcor (handoff and resource sections), SPEAR §4.3, PROBE abstract, MFS/Nuska (2603.17456), Dynamo disaggregation docs.
- GitHub API: mlx#4198 and its timeline, PR #4237, issue #4720.

**Gaps:**
- I did not search per candidate for workload studies at realistic scale or for systems in other domains. Those attacks rest on ledger rows and reasoning, so they stay Open.
- The GitHub code-search API needed auth, so I fetched raw files instead.
- PROBE and MFS were opened but are not decisive.
