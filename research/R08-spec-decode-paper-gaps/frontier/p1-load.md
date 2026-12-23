# Pass 1 threat search: C1, C2, C7, C10

Fetched 2026-12-02. New rows L200 to L220 are in `p1-load.tsv`. Existing ledger ids are cited where they settle an attack.

## C1. Is speculation's high-concurrency loss at long context set by memory, not compute?

- 1 Novelty: Kills. [L211] already splits the crossover into admitted-sessions ratio times TPOT ratio at 100K context (140 vs 208 sessions at C256, predicts 0.96x vs 1.00x measured). [L200] models drafter KV in max concurrency, and [L208] publishes DFlash drafter KV per token.
- 2 Adjacent work: Survives, but moot. Admission-control work exists. The kill comes from direct speculation papers, not from a port.
- 4 Simplicity: Kills. The card's cheapest decisive test (draft KV bytes per token from configs) is already [L208] Table 1: +14% dense, +37% to +80% hybrid. [L209] gives 7.7 to 11% at 1M for MTP. Simple fixes exist: removing draft KV [L208], a ring buffer [L209], a dedicated pool [L212], and quantization [L210].
- 5 Scale: Narrows. The share is small for dense targets (+14%) and large for hybrid targets (+37 to +80%) [L208]. On vLLM hybrids, the dominant loss is a 3.2x to 11x pool-bookkeeping bug [L212], which is engineering.
- 6 Oracle: Kills. Removing drafter KV completely gives 5 to 17% peak throughput [L208]. That is already measured and claimed.
- 10 Scoop: Kills. [L211] (Oct 2026), [L208] (Sep 2026), [L200] (Nov 2026) and an open vLLM RFC [L212].
- Verdict: **KILL**. Published work already makes the memory-versus-step-time attribution [L211] and measures the drafter-memory bound [L208] [L209]. The hybrid-target case is an engine bug with a POC fix [L212].

## C2. Batch-aware block size for block-diffusion drafters

- 1 Novelty: Kills. D-cut [L202] [L203] picks DFlash verify depth per batch size from a profiled cost table. RecGuide [L201] picks block size from {8,16,32} against profiled cost at load C. Equivalent engine PRs exist [L204] [L205] [L206] [L207]. DScale [L22] and SpecSearch per-batch k for DFlash [L200] also cover it.
- 4 Simplicity: Kills. DFlash drafts the whole block in one pass, so cutting the verify prefix gets the verify-side benefit of a smaller block. It gives +19% at bs 32 [L204], and 0.98x to 1.35x on Qwen3-4B at c32 [L203].
- 5 Scale: Narrows. At c32, a hybrid target still trails MTP after D-cut (Qwen3.5-27B 1.25x vs 1.31x [L203]; [L155]). The remainder is C10's verify path, not block size.
- 6 Oracle: Kills. Beyond verify truncation, a smaller block saves only drafter compute, and draft cost is a single pass. [L208] shows draft-side injection cost grows with concurrency, but no source puts it near the 5% margin. Measuring it would only re-confirm D-cut.
- 10 Scoop: Kills. Four engine PRs are open or closed in 2026 [L203] to [L207].
- Verdict: **KILL**. Load-aware verify length for DFlash is published [L202] [L201] and in open vLLM and SGLang PRs [L203] [L206].

## C7. Predicting the speculation crossover across GPUs from microbenchmarks

- 1 Novelty: Kills. SpecSearch [L200] derives a critical batch B* from the GPU compute-to-bandwidth ratio and adds a memory model. It picks configs on held-out GPUs without calibration, using DFlash on Qwen3-4B across RTX 5090, H100, L40 and MI300X. MagicDec [L13] and MoESD [L18] already tie the transition to hardware FLOP-to-bandwidth ratios.
- 4 Simplicity: Kills. The simple baseline is on-device calibration at startup. Twig calibrates in at most 2.9% of startup time [L214], and D-cut uses a warmup cost table [L202] [L203].
- 5 Scale: Narrows. Cost transfer across A40 and H200 holds at batch 1 to 4 and breaks at batch 16 [L218]. Prediction is hardest exactly where the crossover lies, and a cheap refit removes the need.
- 6 Oracle: Kills. The most a perfect cross-GPU predictor saves is one short warmup profile ([L214] [L203]). No throughput is at stake.
- 10 Scoop: Kills. [L200] (2026-11-17) and [L218] (2026-12-01).
- Verdict: **KILL**. [L200] already does roofline-parameterized, held-out-GPU decisions for DFlash, and startup calibration makes the remaining prediction worth little.

## C10. Why verification is expensive on hybrid linear-attention targets

- 1 Novelty: Kills. HybridSpec [L132] measured verify-time growth of 71% (length 4 to 16) on a GDN-MoE target vs 4 to 6% on dense Qwen3-4B, located in GDN and MoE layers. The SGLang kernel PR [L215] benchmarks the GDN verify kernel at batch 1 to 64: at batch 32 it grows from 94 us to 308 us per call from T=4 to T=16, because each program walks tokens sequentially. Twig [L214] measures serial GDN verify at 822 us per layer at B=16.
- 2 Adjacent work: Kills. The fix is the chunkwise (WY or triangular-solve) form from linear-attention training kernels, already ported to verify [L132] [L213] [L214] [L131].
- 4 Simplicity: Kills. Block-parallel kernels give 1.54x to 4.04x [L132] and 3.4x to 7.7x [L214]. Launch tuning [L215] and copy removal [L216] [L217] are merged or open.
- 5 Scale: Narrows. Launch tuning gains shrink to about 2% at batch 32 [L215], and D-cut still leaves Qwen3.5-27B DFlash below MTP at c32 [L203]. The open remainder is whether block-parallel GDN kernels keep their gain for 16-token chains at batch 32. HybridSpec is single-request, and Twig tests trees at B up to 16.
- 6 Oracle: Open. No fetched source gives the whole-step share of GDN verify at batch 32 on Qwen3.5-4B. Next action: a profile of [L155]'s setup with the [L132] or [L214] kernel.
- 10 Scoop: Kills. Kernel work is active in SGLang, vLLM and FLA-derived code [L215] [L216] [L217], plus three 2026 papers [L132] [L213] [L214].
- Verdict: **KILL** as a research question. The cost and its location are measured [L132] [L215] [L214], and fixes are published. The only remainder, chunked chain verify at batch 32, is engineering on top of HybridSpec and Twig.

## Queries run (Exa web search, then fetched pages)

1. speculative decoding draft model KV cache memory overhead reduces batch size long context serving throughput
2. adaptive block size DFlash block diffusion drafter batch size load-aware speculative decoding
3. performance model predicts speculative decoding speedup across GPU hardware roofline verification cost batch size
4. gated delta net speculative decoding verification kernel multi-token chunked verify cost Qwen3-Next MTP
5. hybrid linear attention target speculative decoding verification cost per token versus dense transformer at batch size, profiling GDN layers
6. speculative decoding long context agentic workload throughput loss at high concurrency drafter KV cache capacity limits concurrent users
7. vLLM or SGLang pull request DFlash dynamic block size or verify length depending on batch size
8. transfer speculative decoding latency model from one GPU to another without recalibration, predict when speculation stops paying

Fetched in full or in part: arXiv 2611.22296, 2609.34388, 2607.14647, 2609.24197v1, 2607.21535, 2608.20961v2, 2610.13708, 2608.01651, 2610.40287, 2611.20565, 2612.00644; sglang PR 41486; vllm PR 54612, 61855, 47131; vllm issue 59117. The other PRs (vllm 44885, 43522; sglang 36136, 34171) and the epyc-root wiki were read from the page text in the search results.

Dropped because not opened: sglang PR 46190 (seen only through a mirror domain), DSpark, the Bole SGLang tree-verify work cited in TreeWY, and BASTION.
