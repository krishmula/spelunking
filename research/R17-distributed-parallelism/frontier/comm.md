# Slice comm: communication inside distributed inference

40 records in `comm.jsonl` (15 full, 25 screen). Screen numbers are author claims from abstracts.

## 1. Taxonomy

| Family | Problem | Assumption | Tradeoff | Status |
|---|---|---|---|---|
| Faster small-message collectives (MSCCL++ 2504.09014, SiFAR 2607.08973, GB200 kernels 2607.16100, NVRAR 2511.09557, in-switch SCIN 2603.28239) | Decode all-reduce is 4 KB to 1 MB, so barriers and launch cost dominate | Messages stay small; fixed topology | Bytes unchanged, latency down; needs per-platform kernels or hardware | Mature inside one NVLink domain, emerging across nodes and in-switch |
| Overlap by splitting (ISO 2409.11155, TokenWeave 2505.11329, two-batch style) | All-reduce serializes after the GEMM | Enough tokens to split into two waves | Splits shrink GEMM efficiency; communication SMs steal compute | Mature for prefill, weak for decode |
| Overlap by fusion (FLUX 2406.06858, T3 2401.16677, FuseFlow 2612.16414, Entwine 2609.11562, mKernel 2609.13585) | Chunk-level hiding behind the producer GEMM | Large GEMM tiles; single NVLink domain | Kernel complexity per shape | Emerging; multi-node is the open part (2605.00686) |
| Skip or stale synchronization (Ladder-Residual 2501.06589, SPD 2502.20727, partial sync 2506.19645, Parallel Track 2602.07306, FarSkip 2511.11505, Kraken 2408.07802, DTP 2609.13846) | Remove the all-reduce from the critical path | Model can absorb a changed function | Needs retraining or distillation (except SPD in sensitive-block selection); quality cost | Emerging; no production adoption found |
| Compression of TP traffic (2411.09510, Echo 2610.14277, SCIN, UCCL-Zip 2604.17172, TACO 2604.24088 for training) | Cut bytes | Link is the bottleneck | Quality loss; slower than NVLink uncompressed | Works on PCIe, negative on NVLink |
| Device-initiated and SM-free communication (NCCL GIN 2511.15076, Zero-SM NCCL 2611.18075, GPU-initiated dissection 2610.01380, NCCL EP 2603.13606, one-sided EP 2611.13188) | Issue and sync cost for EP and fused kernels | RDMA or NVLink with device API | Zero-SM trades SM contention for higher per-op latency | Emerging, driven by MoE |
| Non-collective scaling overhead (Albireo 2606.01927) | TP sublinearity from CPU scheduling and sampling | Single node | Not a communication fix | Neglected as a framing |

Evolution: 2024 papers target prefill overlap and GEMM fusion. 2025 moves to decode barriers and architecture changes that remove syncs. 2026 adds hardware-level latency floors, in-switch reduction and device-initiated MoE all-to-all. Abandoned or weak: compression on NVLink boxes (0.56 to 0.70x TTFT, 2411.09510).

## 2. Answers with numbers

**Communication share.** 
- Decode, batch 1, 8xH200 NVLink: all-reduce is 0% of TPOT at TP=1 and 30% at TP=8 (TPOT 2.73 ms to 1.43 ms, Llama-3.1-8B) (2607.08973). 
- Prefill, 8xH100 NVLink+NVLS: all-reduce 9 to 23% of end-to-end latency, RMSNorm another 4 to 9% (2505.11329). 
- Prefill, 8xA100 NVLink, batch 64x2048: all-reduce blocks 20.3% of Llama-3-8B TTFT (2610.14277). 
- H100 gpt-fast, TP=8, batch 4: about 38% of 70B latency, over 50% with P2P disabled (2501.06589). 
- Authors of FuseFlow state up to 20% even with NVLink (2612.16414, abstract only). 
- Dependence on size: Ladder speedup falls from 1.56x at 1B to 1.29x at 70B because larger models have more compute per sync (2501.06589). 
- Dependence on GPU count: TP communication time grew about 1.6x from 8 to 16 GPUs across nodes (2511.09557); QK-Norm sync overhead rose from about 20% to about 30% going from 2 to 4 A100s (2608.09160). 
- Sim only: exposed communication 89.9 to 95.8% of completion time for 4096-token MoE prefill-like runs on 32 ranks, so a topology result, not a measured share (2609.37828, abstract).

**Critical path after overlap.** 
- The RMSNorm that must follow the all-reduce (4 to 9%, 2505.11329) and QK-Norm statistics (2608.09160). 
- Barriers: 32 to 62% of small all-reduce latency (2607.08973). 
- Rank skew: ranks wait for the slowest rank for nearly 40% of TP communication time in an 8-GPU domain, 78% of it from GEMM variation (2608.22503, fine-tuning, not inference). 
- Overlap still pays SM contention: overlapped GEMMs slow 33% under SM-based NCCL, 4% with Zero-SM (2611.18075). 
- Decode-only fusion gave only 1.01 to 1.05x on B200 (2505.11329 appendix); ISO authors state overlap is not beneficial in decode (2409.11155).

**Latency- or bandwidth-bound.** 
- Decode all-reduce is 4 to 8 KB at batch 1 and spends more time at barriers than moving data (2607.08973). 
- 128 KB for Llama 70B at batch 8, up to 1 MB multi-node (2511.09557). 
- Latency-optimized kernels win below roughly 1 MiB (2607.16100). 
- A computed 1.404 µs floor for a 4-GPU GB200 all-reduce versus 11.0 µs for NCCL ring (2607.16100). 
- Prefill messages (131k tokens per set) are bandwidth-bound and are where compression helps (2610.14277). 
- EP all-to-all at small batch is dominated by fixed cost, not bytes (2611.13188).

**Quality loss.** 
- 4-bit TP compression: WikiText PPL 6.07 to 6.36 (Llama-3-8B); GSM8K 49.81 to 46.17 (2610.14277). 
- FP4/FP5 blocks: +0.5 to 3.2% perplexity (2411.09510). 
- Dropping 44 to 84% of attention syncs at about 1% zero-shot loss (2502.20727). 
- Partial sync p=0.5: parity trained from scratch (2506.19645). 
- Architecture changes need training: FarSkip within 1% on Llama 4 Scout after self-distillation (2511.11505); Ladder needs 3B-token retraining for 8B (2501.06589).

**Intra-node only.** 
- Nearly everything: Albireo, SiFAR, SwiftQK, TokenWeave, the GB200 kernels, FLUX (8 GPUs), Echo, partial-sync NVIDIA runs, 2605.19775. 
- Multi-node exceptions: 2511.09557 (Perlmutter), Ladder 405B at TP=16, MSCCL++ SGLang TP=16, SPD 2-node. 
- Authors flag the gap: single-node megakernel wins regress up to 10x on 8 nodes (2605.00686), and fused kernels were largely confined to one NVLink domain (2609.13585).

## 3. Contradictions

- **Compression: win or loss.** 1.8 to 2.1x TTFT on PCIe L4 vs 0.56 to 0.70x on NVLink A100 (2411.09510); Echo gets only 1.09 to 1.16x on NVLink because the all-reduce is 20% of TTFT (2610.14277). Explained by link speed and share of time.
- **Overlap in decode.** ISO says useless in decode (2409.11155); FLUX reports 1.30x decode over vLLM on 8 GPUs (2406.06858, abstract); TokenWeave decode-only fusion 1.01 to 1.05x. Likely batch size and GPU generation differ; no common decode batch sweep exists.
- **Why TP scales sublinearly.** Communication (2501.06589, 2607.08973) vs CPU scheduling and sampling (2606.01927) vs KV capacity (2605.19775: TP gain "arises primarily from released KV capacity"). Setups differ: batch 1 latency vs batch 32 per GPU throughput vs 2K-request reasoning runs.
- **TP vs compression/PP.** TP costs more per token than KV compression in a simulator (1.20 to 2.00x, 2608.23962), but real runs show DP preempts and TP wins above 32B (2605.19775). Simulator vs measurement.
- **PP.** PP8 is 7.6x slower than TP8 for dense 405B but PP4+TP2 beats TP8 for DeepSeek-R1 (2605.19775); at 405B across nodes TP all-reduce suffers (2511.09557).

## 4. Gap leads

1. **Decode communication share vs batch.** Is the all-reduce share at TP=8 flat from batch 1 to 64? Evidence: 2607.08973 (batch 1), 2505.11329 (prefill), 2606.01927 (batch 32 per GPU). Class H. Matters because every overlap paper picks one batch. Closest: 2511.09557 (two batch sizes, one platform). Killed if a sweep shows the share tracks roughly constant.
2. **Rank skew in inference TP.** Does the 40% wait of 2608.22503 appear in inference decode graphs? Class H/B. Fine-tuning data only. Killed if inference wait is under 10%.
3. **Skip-sync on pretrained models without retraining at scale.** SPD is the only retraining-free one found, at 7B to 70B Llama2/OPT. Does it hold on 2026 GQA/MoE models? Evidence 2502.20727 vs 2511.11505. Class F/C. Killed if quality loss beyond 3% at the same drop rate.
4. **Multi-node fused overlap.** Do tile-level fused kernels beat split overlap once RDMA latency enters? Evidence 2605.00686, 2609.13585. Class B/L. Killed if mKernel-style gains persist at 8 nodes.
5. **Zero-SM versus latency kernels in decode.** Zero-SM raises per-op latency (2611.18075); decode needs the lowest latency (2607.16100). Class D. Closest: none read combining both. Killed if copy-engine latency stays under about 5 µs.
6. **Compression on 2026 NVLink-class parts.** Block-FP4 loses on A100 NVLink; does it win at TP across NVL72-sized domains with more GPUs per all-reduce? Class I. Evidence 2411.09510, 2603.28239 (quantized in-switch). Killed if in-switch quantization shows no gain at 8 GPUs.
7. **Non-communication TP tax as a share.** Quantify scheduling and sampling versus all-reduce on one trace. Evidence 2606.01927 vs 2607.08973. Class E. Killed if non-scalable time under 10% of iteration.
8. **EP all-to-all in decode multi-node.** Single-NVLink-domain results (2611.13188) vs 10x regression multi-node (2605.00686). Class B. Killed if a one-sided design shows flat scaling to 8 nodes.
9. **Hybrid CPU-GPU TP.** 2612.28329 hides a 7 to 15 µs per layer all-reduce; only tested on Intel Arc. Class F. Killed if gain vanishes on NVLink GPUs.

## 5. Coverage

- Earlier subagent ran 14 arXiv queries (all-reduce, quantized all-reduce, communication compression, NCCL small messages, one-sided, EP all-to-all, MSCCL++, UCCL, GPU-initiated, overlap decode, synchronization, low-latency decode). I ran none; I mined the 199 logged hits and the cache.
- Not run: web search for engineering blogs, GitHub issues, NCCL release notes. Gaps: production traces of communication share, async TP in vLLM/PyTorch, RCCL and Ascend numbers beyond one paper (2608.00358, not read).
- 2606.01927 and 2605.19775 were read by grep and section, not end to end.
- Unread screen candidates: 2609.37828 (simulation), 2610.16190, 2612.16928, 2608.00358, 2410.00531.
