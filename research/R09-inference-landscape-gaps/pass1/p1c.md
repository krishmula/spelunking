# Pass 1, group p1c (C4, C5, C9)

Ledger rows L1701-L1735 in `p1c.tsv`. L1703, L1727 and L1735 are failed fetches (unverified) and support nothing.

## C4. CPU grammar-mask work as decode steps get shorter

**Attacks:**
1. Novelty: Narrows - Gram2Token (full text) already builds the GPU-resident mask path and shows its gain over parser baselines grows with batch up to B=512 under schema-diverse batching in SGLang; but it never runs an unconstrained baseline, so the share of step time lost to masks is unmeasured, and its XGrammar baseline looks broken (561 grammar updates/s at B=512) [L1701, L1702]. XGrammar-2 measures structured vs unconstrained only up to batch 128 [L1704]. The GPU-path half of the RQ is taken; the measurement half remains.
2. Adjacent work: Survives - the nearest neighbors are overlap of CPU work with GPU forward (TRT-LLM host callbacks in CUDA graphs) and CPU vs GPU trie walks; LEGIT found the GPU walk slower than an overlapped CPU walk on B200 [L1705, L1711]. No neighbor settles when the overlap breaks at large batch.
3. Combination: Survives - the coupling is real: mask work scales with batch and schema count on the host while step time shrinks, and TP multiplies host grammar work per rank [L1709]. This is a new constraint, not A applied to B.
4. Simplicity: Open - overlap plus vLLM's 8-thread parallel fill above 128 requests is the baseline [L1710, L1712]. Estimate from L820's XGrammar number (about 6 us per request per step): batch 512 needs about 3.1 ms on one thread, about 0.4 ms on 8 threads, which a 10 ms step hides. LLGuidance (about 29 us per request) needs about 1.9 ms on 8 threads, still hidden. Mask compute alone likely stays hidden; the measured gaps come from somewhere else (next items). Needs a profile.
5. Scale: Narrows - the hypothesis "hidden below a threshold, sharp above" is not what current data show. XGrammar-2 stays within 6% of unconstrained at batch 128 with 0.6B-8B models on an RTX 5090 (short steps) [L1704]. vLLM 0.23 shows a 1.05-1.27x slowdown already at batch 8 that does not grow by batch 32 [L1706]. The overhead that exists today is not batch-driven mask compute.
6. Oracle: Narrows - the most any fix can recover is the full structured-vs-unconstrained gap: 5-27% in vLLM 0.23 at batch 8-32 [L1706], at most 6% in SGLang+XGrammar-2 at batch up to 128 [L1704]. A 2x production regression came from a 12 MB host allocation per step, not grammar compute [L1707]. Margin is real in vLLM, small in SGLang.
7. Correctness: Survives - a GPU path must match the parser's semantics exactly; Gram2Token only guarantees this over the preprocessed state space and needs a parser fallback [L1701]. Not only data movement.
8. Feasibility: Survives - single GPU, small model, Colab, 5-10 GPU-hours; no blocker beyond host core count, which Colab cannot vary.
9. Relevance: Survives - live performance issues in vLLM (2x regression from bitmask staging, 11x slow forced tool choice) and SGLang (per-rank grammar work under TP) [L1707, L1708, L1709].
10. Scoop risk: Open - XGrammar-2 is integrated into vLLM and SGLang [L1704]; Gram2Token is published [L1701]; vLLM's V2 runner reportedly bypasses the regressed path [L1707]. Risk is high for any "GPU mask path" contribution; lower for a measurement of where the remaining gap comes from.

**Queries:**
- Gram2Token GPU-native grammar-constrained decoding arXiv (then Exa: Gram2Token full text; found PMLR PDF)
- XGrammar-2 structured generation engine
- vLLM structured output performance bitmask overhead large batch issue
- does CPU grammar mask generation overhead grow with batch size constrained decoding TPOT GPU
- GPU token mask generation constrained decoding high concurrency CPU bottleneck 2026 arXiv
- structured outputs benchmark high concurrency vLLM SGLang xgrammar overhead percentage TPOT 2026
- gh search issues vllm-project/vllm: "bitmask"; "structured output" performance; sgl-project/sglang: grammar
- gh api vllm main `vllm/v1/structured_output/__init__.py`

**Verdict:** narrow to: in current vLLM and SGLang, where does the structured-vs-unconstrained TPOT gap (5-27% in vLLM at batch 8-32) come from, split into grammar mask compute, host plumbing (bitmask staging, H2D copy, apply) and synchronization, and does any part grow with batch (8-512), schema count, or TP? The GPU-resident path is Gram2Token's, and the evidence says mask compute is already hidden at batch 128, so the threshold hypothesis is unlikely. MEASURE-FIRST (Simplicity Open). Risk: the answer may be an engineering profile rather than research.

**Oracle or upside estimate:** estimate, at most the measured gap: 5-27% TPOT in vLLM 0.23 at batch 8-32 [L1706], at most 6% in SGLang+XGrammar-2 up to batch 128 [L1704]. Grammar compute alone at batch 512 with 8 threads is about 0.4 ms (XGrammar) to 1.9 ms (LLGuidance), below a 10 ms step (estimate from L820 per-request costs).

## C5. Prefix-aware routing with several router replicas and stale state

**Attacks:**
1. Novelty: Narrows - Dynamo PR 19491 measures herding across synced router replicas (19 frontends, 12 decode workers: 48-74% repeat picks vs 8% chance, ITL 42.7 vs 20.9 ms) and fixes it with power-of-d or router_temperature=0.5, but only for the load-only decode stage; the PR states p2c is wrong where cache overlap decides cost [L1717]. SkyWalker uses several LBs only across regions [L1726]. PARK handles delayed load reports, multi-router unclear from the abstract [L1724]. The prefix-aware stage with several routers is not measured.
2. Adjacent work: Narrows - stale-information herding and its fixes are classical: power-of-two with old information [L1713], age-aware load interpretation [L1714], multi-dispatcher JIQ pathologies [L1716], locality-aware dispatch [L1725]. All assume interchangeable servers. What is not ported is the case where cache affinity shrinks the useful candidate set to the few prefix holders.
3. Combination: Survives - the coupling is new: randomization fixes herding by spreading picks, while prefix affinity rewards concentrating them; a random pair seldom contains the prefix holder [L1717]. The conflict appears only when both meet.
4. Simplicity: Open - candidate simple fixes: router_temperature (softmax over the existing cost, works with prefix terms), sticky consistent hashing at the ingress [L1722], CRDT state sync [L1721], or active-passive (current EPP choice) [L1719, L1720]. None is measured on the prefix stage. A simulator answers this cheaply.
5. Scale: Survives - the effect grows with replica count and with clumped arrivals; 19 frontends already show a 2x ITL penalty in the decode stage [L1717].
6. Oracle: Open - decode-stage herding costs 2x ITL [L1717]; the SGLang gateway docs estimate a 10-20% hit-rate drop without radix sync, unmeasured [L1722]. The prefix-stage loss is not bounded by any source.
7. Correctness: Survives - staleness costs only cache misses, not wrong outputs [L1723]; the hard part is a consistency and decision problem (what each replica sees and when), not byte movement; Dynamo's sync is fire-and-forget and drops events when full [L1715].
8. Feasibility: Survives - a calibrated simulator runs on the Mac; real calibration needs a few GPUs (unconfirmed), but the simulator alone can settle the oracle.
9. Relevance: Survives - Gateway API Inference Extension saw degradation at 3 and 5 EPP replicas and chose active-passive [L1719, L1720]; Dynamo plans replica sync for Global Frontends [L1718]; SGLang's gateway leaves radix trees unsynced [L1722].
10. Scoop risk: Open - Dynamo is actively working on this (PR 19491 opened 2026-11-24, DEP 17639, replica-sync fixes) [L1717, L1718]. High risk for the decode-stage version; moderate for the prefix stage.

**Queries:**
- Mitzenmacher "The Useful of Old Information" load balancing stale information herd
- prefix-aware KV cache routing multiple router replicas stale state herding LLM serving
- Join-Idle-Queue multiple dispatchers load balancing
- consistent hashing with bounded loads cache affinity load balancing
- arXiv 2026 decentralized multiple routers cache-aware LLM request routing stale load information prefix cache hit rate
- sglang model gateway router mesh high availability cache-aware routing multiple router instances
- Scalable content-aware request distribution distributed front-ends LARD
- consistent hashing with bounded loads LLM prefix routing KubeAI PrefixHash multiple load balancer replicas
- gh search ai-dynamo/dynamo: "router replica sync", "multiple router replicas", "replica-sync", PRs "replica sync"; llm-d and gateway-api-inference-extension: replicas, active-active, high availability

**Verdict:** narrow to: in the prefix-aware stage (prefill or aggregated), with R=1-16 router replicas sharing prefix events but best-effort load state, how much hit rate and p99 TTFT does herding onto warm backends cost, and which affinity-preserving randomization (temperature, power-of-d among prefix holders, bounded-load hashing, age-aware load interpretation from Dahlin) recovers it? Two Narrows, so this is a rewritten card that must rerun all attacks. MEASURE-FIRST (Simplicity and Oracle Open). Biggest risk: Dynamo ships a fix for this stage before the thesis does.

**Oracle or upside estimate:** estimate: the decode-stage analogue loses 2x ITL at 19 frontends (42.7 vs 20.9 ms) [L1717]; the SGLang gateway estimates a 10-20% hit-rate drop with unsynced trees (unmeasured) [L1722]. No bound exists for the prefix stage; the simulator's first run gives it.

## C9. Where megakernel gains come from at TP>1 under online load

**Attacks:**
1. Novelty: Narrows - offline TP decomposition exists: MPK ablates compute-comm overlap (1.1x at TP4) and launch cost (0.2 ms/token with CUDA graphs) [L1730]; MegaOps shows separate kernels with tile-level overlap reach 1.11x vLLM at TP8 decode while megakernel compilers trail vLLM [L1729]; residency study finds fused GEMM-AllReduce at TP8 slower than separate at 31 of 48 points [L1728]. Remaining: online arrivals, and MoE models.
2. Adjacent work: Survives - persistent-kernel and overlap work is all in the ML-kernel literature itself; no HPC or OS neighbor provides a ready decomposition method for this case beyond standard ablation.
3. Combination: Narrows - for dense models offline, "megakernel at TP" decomposes into known parts (launch, pipelining, comm overlap) with no new constraint [L1729, L1730]. The coupling that is not yet studied is online continuous batching (varying batch shape, prefill pauses) with in-kernel scheduling at TP; Cohere and the vLLM MonoKernel RFC both run prefill and mixed batches as stock kernels [L1732, L1733].
4. Simplicity: Narrows - for dense models the simple baseline (CUDA graphs plus PDL or tile-level overlap of separate kernels) already matches or beats megakernels offline [L1728, L1729]. Not established for MoE at TP8, where MonoKernels give 1.5-2.3x over graph-mode vLLM [L1733].
5. Scale: Narrows - gains shrink with batch size (MonoKernel 2.31x at batch 1, 1.51x at batch 8) [L1733]; MPK and MegaOps test batch up to 16 [L1729, L1730]. The question lives only at small batch.
6. Oracle: Narrows - dense TP8 decode: the whole separate-kernel overlap gain is about 1.11x over vLLM [L1729], so any decomposition splits about 10%. MoE TP8 small batch: 1.5-2.3x undecomposed [L1733]. Only the MoE part has a margin worth decomposing.
7. Correctness: Survives - ordering and memory-fence costs are a real correctness-performance problem (19-73.5 us per step for required ordering) [L1728], not byte movement.
8. Feasibility: Open - needs 2-8 NVLink GPUs; the live MonoKernel results are on MI350X [L1733]. Multi-GPU access unconfirmed. Resource blocker, not a kill.
9. Relevance: Survives - vLLM is standardizing MonoKernel decode paths at TP4-8 with many model PRs; LMSYS runs a TP8 megakernel on GB300 [L1731, L1733].
10. Scoop risk: Open - very high: AMD, NVIDIA and SGLang contributors are shipping TP8 megakernels; a vendor could publish a breakdown at any time [L1731, L1733]. MPK's vLLM backend RFC went stale [L1734].

**Queries:**
- megakernel tensor parallel online serving continuous batching decomposition launch overhead communication overlap 2026
- where does megakernel speedup come from ablation kernel launch removal vs overlap vs CUDA graphs LLM decode
- vLLM SGLang megakernel RFC Mirage persistent kernel integration tensor parallel 2026
- fused GEMM all-reduce overlap tensor parallel decode TPOT gain small batch Flux TileLink comet 2025 2026
- megakernel LLM serving system online request arrivals multi-GPU persistent kernel scheduler 2026 arXiv evaluation SLO
- gh search vllm-project/vllm and sgl-project/sglang: megakernel

**Verdict:** narrow to: for MoE decode at TP4-8 and batch 1-8 under online arrivals, how much of the MonoKernel gain (1.5-2.3x over graph-mode vLLM) does a separate-kernel engine with PDL and tile-level overlap recover, and what remains? The dense-model question is answered offline (gain about 10%, separate kernels match). Four Narrows mean the original card is too broad; the rewrite must rerun all attacks. Compute-blocked (multi-GPU unconfirmed) and high scoop risk; low priority.

**Oracle or upside estimate:** estimate: dense TP8 decode about 1.11x total over vLLM (MegaOps) [L1729], of which comm overlap about 1.1x at TP4 and launch about 0.2 ms per token with graphs (MPK) [L1730]. MoE TP8 small batch: 1.51-2.31x time per token, 1.68x online time between tokens at 8 users (MonoKernel, MI350X) [L1733], not decomposed.
