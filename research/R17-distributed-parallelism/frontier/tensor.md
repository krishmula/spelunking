# R17 frontier: tensor / intra-forward-pass splits

16 full and 29 screen records in tensor.jsonl.

## 1. Taxonomy

| Family | Splits | Assumption | Cost | Status |
|---|---|---|---|---|
| 1D TP (Megatron) | weight columns/rows; heads | heads ≥ ranks; fast all-reduce | 2 all-reduces/layer, latency-bound | mature (1909.08053) |
| 2D / 2.5D TP | both weight axes | many ranks | comm ∝ 1/√n (2211.05102) | only 2021-22 training evals found (2104.05343, 2105.14500) |
| Batch-sharded MQA attention | KV by request | one KV head | all-to-all to reshard | 2022 TPU only (2211.05102) |
| Ulysses / head split | heads, via all-to-all | degree ≤ head count | 2 all-to-alls around attention | mature, training-born (2309.14509, 2405.07719) |
| Ring / pass-KV / pass-Q CP | sequence | long prompt; GQA keeps KV small | ring send/recv per layer | mature for prefill (2411.01783) |
| Approximate CP | blockwise sequence | retrieval-style tasks | accuracy loss | emerging (2411.17116, 2502.12085, 2607.20457) |
| Sequence-sharded decode (KVP, tree, Helix) | KV by position, merged by log-sum-exp | long KV | one all-to-all or 3 all-reduces | emerging (2409.17264, 2408.04093, 2507.07120) |
| TP-shardable attention | latent/KV groups | retrain or convert | conversion loss | emerging (2505.21487, 2508.15881, 2603.02188, 2605.15250) |
| Comm hiding | overlap or shorten all-reduce | model change or custom kernel | not drop-in | emerging (2501.06589, 2607.08973, 2611.06634, 2511.09557) |
| Layout switching | per phase or load | cheap switch | scheduler | emerging (2503.06433, 2609.37626, 2612.05145) |
| SSM / linear-attention splits | channels; fixed-size state | recurrence is channel-independent | few all-reduces | neglected for inference (2602.21144; 2502.07563 is training) |

Vocabulary/LM-head: Megatron needs an all-reduce after the sharded input embedding and avoids an all-gather of b×s×v logits only by fusing with the training loss (1909.08053). I found no inference paper measuring LM-head cost by TP degree; the closest is sampling work (2606.01927).

## 2. Answers with numbers

**Collectives per layer.** 1D TP: two all-reduces (1909.08053, 2607.08973). Pope: all-gather plus reduce-scatter, constant in chip count; 2D scales 1/√n (2211.05102). Ulysses: one all-to-all for Q/K/V before and one after attention (2309.14509). Ring pass-KV: N−1 send/recv of KV; pass-Q: ring of Q plus an All2All of partial outputs (2411.01783). Star: one vector and softmax statistic per head to a query host (2411.17116). Tree: three all-reduces (max, numerator, denominator) (2408.04093). Helix: one all-to-all whose volume does not depend on context length (2507.07120). TPLA/GLA: one all-reduce after per-shard attention (2508.15881, 2505.21487). SSM TP: none inside the scan, a few all-reduces outside (2602.21144). Sampling: scatter, all-to-all of vocabulary probabilities, gather (2606.01927).

**GPU-count ceilings.**
- Ulysses degree ≤ head count: 8 for Llama3-8B's 8 KV heads, 1 for MQA (2405.07719).
- TP past the KV-head count duplicates KV, so per-GPU KV stops shrinking (2507.07120). Duplication D = N·g_q/h_q (2505.21487).
- MLA has one latent: any TP>1 replicates it (2505.21487, 2508.15881, 2603.02188). Helix says this makes Medha's tied-TP unsuited to MLA (2507.07120).
- Kernel limits also bind: a 64-head MLA model at TP8 gives 8 heads/GPU, outside the AITER kernel's 16 or 128, so it ran at TP4 on 8 MI325X (2603.10031).
- Pope padded PaLM heads 48→64 (3% MFU cost) for 64 chips (2211.05102).
- TP crossing nodes: CP versus TP gap grows from ~15% at 2 nodes to ~100% at 8 nodes on Llama3 405B prefill (2411.01783). Medha says TP does not scale past 8 GPUs, citing others (2409.17264).

**Small-batch decode versus long prompts.** Decode all-reduce messages are tiny: bandwidth saturates near 150 GB/s, ~25% of NVLink peak, so TP decode is latency-limited (2610.05305). On H200, TP1→8 cuts TPOT only from 2.73 to 1.43 ms while all-reduce reaches 30% (2607.08973). At TP8 batch 4 on a 70B model, communication is 38% of latency (2501.06589). TP wins decode and PP wins prefill on one node (2610.05305, 2610.19405, 2503.06433); TP alone is near-optimal up to 4 NVLink GPUs (2503.06433). For long prompts, CP gives 1M-token Llama3 405B prefill in 77 s on 128 H100 (93% efficiency) (2411.01783), but decode TTIT rises with CP (71 ms at 128K) and with multi-node TP (47 ms) (2411.01783). Sequence-sharded decode does help: KVP=2 cuts 10M-token TPOT ~40% (2409.17264); tree reduction is up to ~8× faster than ring at 128 GPUs and 5.12M tokens, single query (2408.04093). On B200 the best attention layout moves TP (1K) → DP-attention (4K–64K) → CP (64K–128K) → DOP (256K–512K); following it gives 1.3–1.73× (2609.37626).

**Different splits per layer?** Across sublayers and phases, yes; per layer index, not found. Helix uses KVP×TP_A for attention and TP_F×EP for FFN on the same GPUs (2507.07120). Seesaw changes TP/PP between prefill and decode: up to 1.78×, but 13% on 8 NVLink A100 (2503.06433). TPLA uses MLA for prefill and TPLA for decode (2508.15881). Zamba shards SSM channels but uses column-split TP for attention (2602.21144). Ladder-Residual changes only the upper half of Llama-3.1-8B (2501.06589). I found no cost-model search per layer type in a hybrid model.

**Attention variants.** MQA/GQA: KV-head count caps head split; batch or sequence split recovers parallelism (2211.05102, 2507.07120). MLA: caps at one latent; fixes are conversion (TPLA 1.79×/1.93× at 32K on 2 GPUs with MoE removed), retraining (GLA, up to 2×/2.7× throughput on 8 H100), or sequence split. Sparse attention: single-KV-head MSA2 chose CP over KV-replicated TP (2612.07395); Helix leaves sparse attention to future work (2507.07120). Hybrid/linear: LASP-2 needs one all-gather of fixed-size state (training, 2502.07563); GLM-5.3-Flash mixes 11 MLA and 34 KDA layers and SPLASH moves recurrent state during switches (2609.37626).

**Small-scale only.** SSM TP: ≤4 GPUs, ≤1,024 tokens (2602.21144). TPLA speed: 2 GPUs, MoE removed (2508.15881). Helix: simulator (2507.07120). Albireo, Dell: one node (2606.01927, 2610.05305). Star, APB: 8 GPUs (2411.17116, 2502.12085). 2D/2.5D: ≤64 older GPUs (2104.05343, 2105.14500). KVP: degree ≤4 (2409.17264).

## 3. Contradictions

- **All-reduce share of decode:** 11.4% (2611.06634, B300), 30% (2607.08973, H200 megakernel, 8B), 38% (2501.06589, 70B batch 4). Model, kernel stack and batch may explain it; no paper holds them fixed.
- **Is CP useful for decode?** CP raises TTIT (2411.01783, queries padded, batch 1); Medha calls CP ineffective for decode yet KVP helps (2409.17264); Tree and Helix report gains from sequence-sharded decode. Likely cause: padded ring versus merge-based schemes.
- **Star versus APB:** Star reports 97–100% accuracy at up to 11× (2411.17116); APB says Star degrades as hosts grow (2502.12085). Different hosts (8 A100 vs 8 A800), models and tasks.
- **TP scaling:** Dell finds ITL falls to TP8 on one node (2610.05305); multi-node TP stalls beyond 16 GPUs (2511.09557); Albireo's best TP for Qwen-2.5-32B moves from 2 to 4 once CPU-side work is removed (2606.01927). Node boundaries and non-scalable CPU work differ.

## 4. Gap leads

1. **Measured Helix.** Does attention/FFN width decoupling beat TP on real 8–72 GPU NVLink at batch 8–64 and 128K–1M context? Evidence: 2507.07120, 2409.17264. Class G/B. Helix is simulated; Medha measured KVP≤4 with tied TP. Closest: SPLASH (measured, attention only). Killed if gain <1.1× or redundant QKV cost cancels it.
2. **Hybrid-model inference splits.** Which layers dominate comm at TP8 decode in a 3:1 linear-to-full-attention model, and is state sharding needed? Evidence: 2602.21144, 2502.07563, 2609.37626. Class F/B. Closest: SPLASH moves KDA state, not choosing splits. Killed if hybrids need no new constraint beyond 2 all-reduces/layer.
3. **Per-layer-type cost-model search.** Class D. Evidence: 2507.07120, 2501.06589, 2508.15881. Killed if uniform layout is within 3% of the best mix.
4. **LM-head and sampling at decode.** What share of a TP8 step is LM-head plus logits gather at 150K+ vocabulary and batch ≤16? Evidence: 1909.08053, 2606.01927. Class H. Closest: Albireo sampling (6→1.5 ms). Killed if <2% of step.
5. **Controlled all-reduce share.** Class E/H. Evidence: 2607.08973, 2611.06634, 2501.06589. Killed if shares agree within 3 points under one kernel and model.
6. **Exact versus approximate CP on one rig.** Pass-KV, Star, APB, Pulsar at 128K, 8–16 nodes, with multi-hop tasks. Class A/C. Evidence: 2411.01783, 2411.17116, 2502.12085, 2607.20457. Killed if pass-KV TTFT is within 1.3× of APB.
7. **Batched CP decode without padding.** Class L. Evidence: 2411.01783, 2611.04401. Closest: MegaDCP kernels (1.20× decode-only). Killed if TTIT still rises with CP at batch ≥16.
8. **Latent-attention variants versus sequence split.** TPLA, GLA, MLRA, GQLA against Helix-style KVP on one MLA model, TP4–8. Class D. Evidence: 2508.15881, 2505.21487, 2603.02188, 2605.15250, 2507.07120. Killed if one dominates on speed and accuracy.
9. **Sparse attention with sequence-sharded KV.** Where does indexer state live? Class F. Evidence: 2612.07395, 2507.07120, 2611.23512. Closest: MSA2 (training CP). Killed if indexer traffic exceeds KV traffic saved.

## 5. Coverage

About 20 arXiv queries (newest first) on tensor/context/sequence parallelism, ring attention, Star, Medha, Helix, APB, MLA/GQA TP, vocabulary parallelism, latent attention, Seesaw, hybrid SSM TP, sparse-attention CP, ladder-residual. Several returned nothing relevant. Four queries (2D TP, Ulysses inference, TP overlap, linear-attention TP) timed out and were not re-run, so 2D/2.5D inference and gated-delta TP coverage is thin. Web search was not used, so no GitHub issues, blogs or vendor docs were checked. Abstract-level only: LoongServe, Mesh-Attention, TASP, TokenRing. Pope's appendix unread.
