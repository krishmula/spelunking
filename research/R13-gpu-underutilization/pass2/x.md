Read-only hostile review of C1–C3. Tools listed; `WebSearch` and `WebFetch` were available. `docs.vllm.ai` returned 429; the lease text was opened from the GitHub raw copy. No experiments, writes, or subagents.

---

## C1 · Do larger safe chunks exist beyond a slower one?

**Shortest rejection.** After best direct dispatch, remaining larger-is-faster cliffs are kernel or CUDA-graph bugs; SLOWeave already profiles a P99 table and applies a cumulative maximum, so a disconnected-set scheduler is enumeration plus lookup unless a reversal survives tuned dispatch and still moves mixed-load goodput by 5%.

**Attacks**
1. Novelty — **Narrows.** SLOWeave already selects the largest deadline-safe chunk from a monotone table. No paper found that exploits disconnected safe sets. Remaining: decision-loss of cummax vs exact lookup.
2. Adjacent — **Survives** as measurement. Graph-bucket tuning is the primitive; porting exact lookup is engineering.
3. Combination — **Narrows.** Dispatch cliffs plus deadline chunking is A applied to B unless the feasible set stays non-prefix after tuning.
4. Simplicity — **Open.** Need current MLX main and CUDA graph coverage vs aligned grid, padding, and best dispatch.
5. Scale — **Open.** Mixed decode batches may average the cliff away.
6. Oracle — **Open.** Enumerate legal chunks in recorded states.
7. Correctness — **Open.** Require sequence-level equivalence; M5 batched logits already diverge in a prior report.
8. Feasibility — **Open.** Mac M5 can screen successive work. Fused CUDA mixed execution is a compute blocker, not a kill.
9. Relevance — **Narrows.** Historical M5 cliffs were closed as “not real inference”; later whole-model reports exist, but CUDA cliffs found here are larger-is-slower.
10. Scoop — **Narrows.** MLX #4781 merged 2026-11-01; vLLM capture-size work is active.

**What would reverse.** A current-runtime mixed step where a larger legal chunk is faster than a smaller one after best dispatch, and exact lookup beats a tuned aligned grid plus monotone table by ≥5% goodput without decode-gap harm.

**Compute.** Readiness: blocked on CUDA for the fused claim. Local: M5, 16 GiB, successive prompt/decode screening only. Ideal: one CUDA GPU with mixed prefill+decode, graph capture, and a second decode stream. Lower: M5 quantized matmul plus whole-step M sweep. Estimate: hours locally; CUDA hours unknown. Access: CUDA unconfirmed.

---

## C2 · Can a healthy receiver hold back other receivers?

**Shortest rejection.** RFC #72414 already measures the healthy-skew stall—one live slow decoder pins P, idle D’s prefills wait—and proposes per-decoder pin budgets; unique-byte estimation must beat that budget and early-free, which the RFC’s p2p arm already uses as the relief oracle.

**Attacks**
1. Novelty — **Narrows.** The stall and a per-decoder pin budget are specified in an open RFC, not a paper. Unique-byte vs budget is unshown.
2. Adjacent — **Narrows.** Per-peer credits and receiver-advertised flow control already exist.
3. Combination — **Survives** only if unique bytes beat tuned permits. The RFC already counts pinned blocks per decoder.
4. Simplicity — **Open.** Sweep `kv_pin_budget` and early-free before any estimator.
5. Scale — **Narrows.** 1P:1D shows no throughput loss; the effect needs fan-out. RFC used a shrunk pool and an artificially slow D2.
6. Oracle — **Open.** Relax pin capacity only; p2p early-free is the published relief arm.
7. Correctness — **Survives** as admission. Pull-mode early release needs a revoke fence.
8. Feasibility — **Open.** Needs multi-GPU RDMA and event logs. Local Mac cannot establish the claim.
9. Relevance — **Open.** RFC measurement is real but lab-shrunk; production incidence of healthy skew is unmeasured.
10. Scoop — **Narrows.** RFC open; metrics PRs #77369/#77658 in flight.

**What would reverse.** On a production-size pool, unique-byte pin accounting beats a tuned per-decoder budget and early-free by ≥5% goodput under healthy skew, with no extra stale reads.

**Compute.** Readiness: blocked on multi-GPU RDMA. Local: none that preserves the transfer. Ideal: 1P:2D on H100-class nodes with RoCE. Lower: two GPUs plus one CPU decoder stand-in; cannot support fleet goodput. Estimate: tens of GPU-hours; uncertain. Access: unconfirmed.

---

## C3 · Can faster experts make another rank wait longer?

**Shortest rejection.** Alcor already treats host handoff as a 2.69–3.29× graph-break hazard and preserves replay; Ostinato already removes per-layer host joins with a device mailbox. Remaining launch delay is CPU starvation, fixed by cores, not by a launch-slack controller.

**Attacks**
1. Novelty — **Narrows.** Graph-preserving hybrid handoff exists. Launch-slack disable of assistance was not found.
2. Adjacent — **Narrows.** Core isolation and fine-grain CPU reallocation are the neighboring primitives.
3. Combination — **Survives** only if a faster CPU expert still delays the next GPU launch under graph replay.
4. Simplicity — **Open.** Pin cores, assistance off, graph replay, fixed expert cap.
5. Scale — **Open.** Two ranks vs cross-node barriers.
6. Oracle — **Open.** Remove launch stalls only.
7. Correctness — **Open.** Exactly-once routing and reduction.
8. Feasibility — **Open.** No public Alcor; needs multi-GPU synchronized traces. Local cannot establish. Missing compute is a blocker, not a kill.
9. Relevance — **Open.** CPU-starvation papers show delayed launches, not assistance-induced rank inversion.
10. Scoop — **Narrows.** Alcor Dec 2026, Ostinato Nov 2026, early-reduction Dec 2026.

**What would reverse.** Under matched branch traces, graph replay, and pinned cores, assistance-on still delays another rank’s next launch, and launch-slack disable beats isolation-off by ≥5% compliant completions.

**Compute.** Readiness: blocked on multi-GPU plus a host-assisted MoE stack. Local: cannot establish. Ideal: 8–32 accelerators, dedicated CPUs, synchronized rank traces. Lower: 2 GPUs on one host; cannot support cross-node barriers. Estimate: unknown; Alcor used 8 nodes. Access: unconfirmed. No public Alcor code found.

---

## Decisive new sources (3)

1. **[RFC]: NixlConnector — bound prefiller KV pinning so one backed-up decoder cannot stall a shared prefiller** · 2026-12-07, updated 2026-12-25 · https://github.com/vllm-project/vllm/issues/72414  
   Quote: “a single slow or overloaded decoder fills it with pinned blocks. Prefills for every other decoder queue behind them, even when those decoders are idle.”  
   Proves: C2’s healthy-skew HOL stall is already measured and a per-decoder budget is proposed. Does not prove: the budget is merged, or that unique-byte estimates beat it.

2. **[Metal] Add staged fp_qmm_t_nax with splitk and affine_qmv_nax kernels** · merged 2026-11-01 · https://github.com/ml-explore/mlx/pull/4781  
   Quote: “so 4 rows now cost more than 8.”  
   Proves: the M5 split-K cliff was treated as a kernel bug and partly fixed; a residual larger-is-faster case remains on M5 Ultra. Does not prove: mixed-load goodput, or that a scheduler should keep the slow smaller size.

3. **Ostinato: Low-Latency CPU–GPU MoE Inference for Local Agents** · arXiv 2611.11533v2, 2026-11-25 · https://arxiv.org/abs/2611.11533v2  
   Quote: “splitting adds per-layer CPU–GPU joins in decode.”  
   Proves: hybrid CPU expert work already creates per-layer joins, and a device graph is the published fix. Does not prove: Alcor-style EP rank inversion, or that launch slack predicts when to disable assistance.

---

## Queries

C1: `non-monotonic prefill chunk size latency LLM serving larger chunk faster 2026`; `SLOWeave deadline-aware adaptive prefill chunking monotone`; `site:github.com/ml-explore/mlx qmm_splitk M=33 faster M=32`; `non-monotonic iteration cost prefill chunk kernel dispatch cliff LLM scheduler`; `vLLM CUDA graph capture size prefill chunk dispatch slower larger batch`; `site:github.com/ml-explore/mlx pull 4793 qmm_nax split-K NAX`; `non-monotonic batch size latency CUDA graph padding autotune LLM decode larger batch faster`; `Sarathi-Serve chunked prefill tile quantization non-monotonic iteration time`; `VelServe tail-calibrated scheduling prefill chunk decode jitter`.

C2: `vLLM NIXL KV cache lease healthy decode receiver pin prefill admission`; `disaggregated LLM serving KV transfer source occupancy slow receiver admission control 2026`; `site:github.com/vllm-project/vllm kv_pin_budget NixlConnector pinned blocks decoder`; `Mooncake TENT receiver credits KV transfer slow decode prefill stall`; `SGLang prefill-decode disaggregation KV transfer pin source decoder queue HOL blocking`; `llm-d NIXL pinned KV blocks decoder fairness prefiller`; `Flow-Controlled Scheduling LLM Inference Breakwater credits admission`.

C3: `CPU-assisted MoE expert parallelism GPU rank wait kernel launch delay Alcor`; `CPU offload MoE host launch interference GPU kernel launch delay expert parallelism 2026`; `Apto CPU-GPU hybrid MoE competing CPU work launch delay multi-GPU`; `Alcor CPU-assisted MoE github implementation launch slack`; `site:github.com/vllm-project/vllm issues CPU expert offload kernel launch delay expert parallel`.
