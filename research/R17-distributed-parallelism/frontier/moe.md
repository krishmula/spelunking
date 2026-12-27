# MoE distributed inference: frontier notes (slice `moe`)

Record: 19 full, 29 screen, in `moe.jsonl`. Web-source aliases are listed under Coverage.

## 1. Taxonomy

**Mature.** Wide EP with DP attention, prefill/decode split, two-micro-batch overlap, and EPLB-style redundant experts. DeepSeek runs prefill EP32 and decode EP144 to EP320 (dsov, 2412.19437). SGLang, TRT-LLM, vLLM and CloudMatrix384 reproduce it (sglang-ep, trt-ep1, vllm-wide, 2506.12708). Assumption: a large global batch fills each expert, and the network hides A2A. Cost: lockstep barriers twice per layer.

**Skew fixes.** (a) Periodic placement plus replicas (EPLB; 2603.28768, 2502.06643). (b) Dispatch-time routing among replicas (sgl-waterfill, 2606.04101, trt-iser). (c) Replica-free: cross-layer (2608.07964), CPU offload (2612.16088), remote-weight fetch with no collectives (2604.01621). (d) Routing that changes the model's output for balance (2503.05066, 2611.33542, 2511.11505). Trend: from token-balanced static plans toward latency-priced (2612.37069, 2608.13057) and activated-expert-priced (2512.09277) plans, and toward per-step or per-layer plans on NVL72-class fabrics.

**DP side.** Dummy passes keep idle ranks in lockstep (vllm-dp). KV and batch imbalance produce stragglers independent of expert skew (2605.21100, trt-adp, 2606.22541).

**Emerging.** Attention-FFN disaggregation (2504.02263, 2512.13525, 2611.07149); fault tolerance and elastic EP (2605.10670, 2610.18451); EP on PCIe boxes (2609.40093, 2610.09424).

**Neglected.** Decode-scale skew above 32 ranks, drift models, dummy-pass cost, quality cost of routing changes on long generations.

## 2. Answers

**Step time lost to skew, A2A and sync.** No source splits all three in one setup.
- Skew: TRT-LLM's MegaMoE fit is 513+1051R µs per layer (R = max/mean rank load, EP8, 8,192 tokens/rank, trt-iser). Per-iteration R is 1.44 at EP8 and 2.24 at EP24, so layer time is 1.30x and 1.83x the balanced time (my arithmetic). UltraEP reaches 94.3% of ideal and gains 1.49x, so unbalanced runs sit near 63% of ideal (2606.04101, prefill and training). SGLang: EPLB gives 1.49x prefill and 2.54x decode on 96 H100 (sglang-ep). Dispatch-time balancing on top of EPLB adds only +0.8 to 7.3% (sgl-waterfill).
- A2A: dispatch is about 0.17 ms per layer in both DeepSeek and SGLang (sglang-ep). Exposed comm is about 30% of a decode layer and about 60% of a prefill layer on RTX 5090s (my arithmetic from 2609.40093). A 32-token-per-device step costs 121 µs over 400G IB versus 6.7 µs on an ideal NVL72 (2505.09343). Overlap gains 25 to 35% on H100 IB but 5.8 to 9.4% on UB (sglang-ep, 2506.12708).
- Sync: DP sequence-length CV of 20% costs about 12% (2604.01621; the blog says 10%). Mixed prefill and decode ranks sit 35% below speed-of-light (25,664 vs 39,552 tokens/s, trt-adp). A straggler hit 1020.6 µs against a 354.7 µs mean (2605.21100).

**Batch per rank and rank count.** Imbalance rises with ranks: R goes 1.20, 1.44, 1.84, 2.24 at EP4, 8, 16, 24 (trt-iser). Rank-load excess is about 1.26·CV·e(N), with e(N) = 1.03, 1.42, 1.77 at N = 4, 8, 16 (2612.28236). Balancedness falls from 6 to 12 nodes (2603.28768). Decode R is 1.43 to 2.28 at EP8 (2602.00509). Small batches change which objective matters. Below about 64 tokens per GPU decode is memory-bound, and EPLB at 1.5x replication raised activated experts 30%, decode latency 14% and cut throughput 10% (2512.09277). EPLB with 32 replicas cut max-to-mean from 2.15 to 1.22 yet lowered throughput 4.61% (2612.16088). TBO needs more than 64 to 128 tokens per device (-27% at 32; sglang-ep). CloudMatrix throughput per NPU falls 1,943, 974, 538 tokens/s as batch drops 96, 24, 8 (2506.12708).

**Drift and rebalancing cost.**
- Hot-set overlap is 87% at lag 1, 64 to 68% at lag 100 and 45 to 50% at lag 500 steps. The median hot spell is one pass and P99 is 133 to 140 passes (2612.16088). Cadences in use: every ~1,000 passes (2612.16088), every 10 minutes (2412.19437), a 20-minute window in tests (2603.28768).
- Timescales: step, one request lifetime, hours to days (2612.37069). Decode load is stable across batches but prefill load is not (2504.02263).
- Cost: moving all FP4 experts of DeepSeek-R1 is 348 GiB. A bulk move stalls 0.5 to 1 s; a layer-wise move from Grace memory covers up to about 300 experts per GPU per 50 ms step (trt-ep1). Replicas shrink KV capacity 19 to 75% (2603.28768) or 6.6 to 27% (2612.16088). Drift-triggered warm starts move 49% less weight at 5.75% lower step latency (2612.37069).

**Only at 64+ ranks.** Few sources go there: 48 to 96 A100 (2603.28768), EP72 and EP32 (sglang-ep), EP64 prefill (2606.04101), EP144 to EP320 (dsov, 2506.12708). Seen there: experts per rank near 1, so hot and cold experts cannot share a GPU and replication replaces placement (2603.28768); TRT-LLM speed-up fades from EP18 to EP72 (trt-ep1); the centralized scheduler needs 119.5 ms at 32 logical nodes (2605.21100); one failed rank forces a 348 s restart (2605.10670). At EP72 SGLang's combine ran 2x slower than DeepSeek's because short attention left comm kernels busy-waiting, so rank skew shows up as comm time (sglang-ep). RouteSizer did not time 32 ranks (2612.28236).

## 3. Contradictions

- **Does decode skew matter?** UltraEP says compute imbalance is diluted by memory latency (2606.04101). PROBE finds IR up to 2.28 and +26% decode throughput over one-shot EPLB (2602.00509); SGLang finds 2.54x from EPLB (sglang-ep). METRO and Alcor find token balancing lowers throughput (2512.09277, 2612.16088). Candidate causes: objective (tokens vs activated experts), replica count, tokens per rank, in-distribution EPLB statistics (sglang-ep).
- **Overlap gain** is 25 to 35% (sglang-ep), 5.8 to 9.4% (2506.12708), none in PCIe decode (2609.40093); fabric latency and tokens per rank differ.
- **AFD** gains 1.9x against whole-model baselines (2504.02263) and 1.17x against tuned wide EP (2611.07149).
- **Sync cost** 12% (2604.01621) vs 10% (blog, same CV).
- **Hot-expert persistence.** Median hot spell is one pass (2612.16088), yet hot sets recur for tens to hundreds of steps (trt-ep1) and 74 to 78% of selections recur next iteration (trt-iser). Definitions differ: unbroken hot run versus set overlap.
- **DeepSeek decode shape** is EP320/DP80 (2412.19437) vs EP144/DP144 (dsov); dates differ.

## 4. Gap leads

1. **Same-setup decomposition.** Per step, how much is skew, A2A, DP sync and idle at EP8 to 144 across per-rank batch sizes? Evidence: 2606.04101, 2602.00509, trt-iser, 2612.28236. Class H. Closest: ISER fit (prefill, EP8), RouteSizer (untimed above 8). Killed if skew is under 5% everywhere.
2. **Where token-balanced EPLB hurts decode.** Crossover versus tokens per rank, replicas and hardware. Evidence: 2512.09277, 2612.16088, 2608.13057, sglang-ep. Class E. Closest: METRO (EP8 A100), TEMPO (model-scored). Killed if the crossover does not move with hardware.
3. **Rebalance period rule.** Combine hot-set decay (2612.16088) with migration cost (trt-ep1) to pick a period per EP width. Class C. Closest: 2612.28236 lacks the period; 2612.37069 is trigger-based. Killed if gain is flat across 10x periods.
4. **Decode imbalance growth at 64 to 320 ranks.** Measure R versus N with one expert per rank. Evidence: 2612.28236, trt-iser, 2603.28768. Class B. Closest: DeepSeek reports no R. Killed if R saturates near N=32.
5. **Do DP-KV and expert stragglers add or overlap?** Two barriers per layer. Evidence: 2605.21100, 2604.01621, 2612.37069. Class D. Closest: 2612.37069 (compute hotspots reappear as comm waits). Killed if the larger always dominates.
6. **Asynchronous DWDP in decode.** Evidence: 2604.01621 (context only, TTFT up 1.3 to 3.7x), 2606.22541. Class F. Killed if per-step weight pulls exceed A2A.
7. **EP versus TP on commodity boxes at decode batches.** Evidence: 2609.40093, 2610.09424, 2612.17570. Class C. Closest: none comparing both on one box. Killed if EP wins at all batches.
8. **Quality cost of balance routing on long reasoning at EP16+.** Evidence: 2503.05066 (prefill-size batch), 2611.33542 (EP at most 16). Class K. Killed if loss exceeds 1 point.
9. **Dummy-pass cost.** Share of steps where DP ranks idle (vllm-dp, dsov); I found no measurement in the sources read. Class G. Killed if under 1%.
10. **Fabric versus overlap gain.** Relate A2A latency to TBO gain (2506.12708, sglang-ep, sglang-gb200). Class I. Closest: 2611.11857 (EP at most 8). Killed if the gain is fabric-independent.

## 5. Coverage

arXiv queries: 18, above the 15 budget (expert parallelism/placement/replication/load, wide EP, CloudMatrix384, MegaScale-Infer, all-to-all, rebalancing); the "OR" query returned noise. New hits stopped by the fourth batch. Five web searches. Aliases: dsov = DeepSeek open-infra overview; sglang-ep, sglang-gb200 = LMSYS 2025-05-05 and 2025-09-25 posts; sgl-waterfill = LMSYS 2026-06-26; trt-ep1, trt-adp, trt-iser = TRT-LLM blogs 04, 10, 32; vllm-wide = vLLM 2025-12-17 blog; vllm-dp = vLLM data-parallel docs (long keys in jsonl). Unopened: Tarragon 2601.01310, XShare 2602.07265, AFORE 2610.03203, MegaFlux 2610.00671, vLLM elastic-EP posts, NVIDIA NVL72 blog, EPLB/LPLB/DeepEP repos. Accelerators were unnamed in 2612.16088. Shared page-cache files from other slices were reused.
