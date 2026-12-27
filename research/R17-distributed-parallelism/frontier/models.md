# R17 frontier: how other techniques and model types interact with distribution (slice `models`)

Records: [models.jsonl](/Users/krishna/dev/spelunking/research/R17-distributed-parallelism/frontier/models.jsonl) (18 full, 33 screen). Keys in parentheses.

## 1. Taxonomy

| Area | Problem | Families | Assumption | Status |
|---|---|---|---|---|
| Speculative decoding (SD) + TP | Draft wants TP 1 to 2, target wants TP 8, so ranks idle while drafting | Dedicated draft GPU group with async trees (2506.11309); layer-parallel drafting on idle ranks (2502.02493); pipeline filled with speculative tokens (2504.04104, 2507.02620, 2509.19368); batch-level draft/verify overlap (2603.18016) | Batch 1 to 8, verify is memory-bound | Emerging; one node only |
| SD + MoE/EP | Verifying K+1 tokens may load more experts | Expert budgeting (2602.16052); measurement of target efficiency (2610.38981); SD with attention-FFN disaggregation (2611.07149) | Expert bytes set verify cost | Contested |
| Quantization + TP | Weights shrink, activations in the all-reduce stay 16-bit | Compress the all-reduce (2411.09510, 2411.07942, 2610.14277); TP-aware dequant layouts (2402.04925) | Link-bound | Thin evidence |
| Multimodal | Encoder interferes with prefill, TP-sharded ViTs pay all-reduces | Encoder pool (E/P/D) (2501.05460, 2609.31551, 2612.15515); encoder data parallelism inside TP (ROCm blog); PP plus encode/prefill overlap (2509.24381) | Encoder cost is large | Shipping as flags in vLLM and SGLang |
| DiT / diffusion | Quadratic attention at one request | Patch parallel (2402.19481), patch-pipeline (2405.14430), hybrids (2411.01738), residual compression (2507.17511), topology-aware SP (2601.20273, 2604.14561) | Many steps, similar activations between steps | Mature for DiT; neglected for diffusion LLMs |
| Omni | Several models per request | Stage graph and replicas (2602.02204, Qwen3-Omni blog) | Stages saturate unequally | Emerging |
| LoRA, prefix cache | Adapter and cache state must follow the layout | BD-LoRA (2510.23346); cache-aware DP routing (SGLang guide, 2612.22988); hybrid-state checkpoints (2611.26020, 2608.30386) | Shared prefixes or adapters | Active |
| RL rollout | Rollout layout differs from trainer layout | Bitwise consistency (2511.17826, vLLM blog, 2611.10611); elastic TP/DP (2612.05145) | Same weights must give same logprobs | Emerging |

## 2. Answers with numbers

**Measured pairs with parallelism.**
- SD+TP, 8xH800, int4 AWQ, batch 1: separate draft group (2 GPUs for draft, 6 for target) gave 1.43x average over serial tree SD; draft 3.72 to 3.25 ms, target 10.34 to 10.48 ms; parallel drafting cost 9% compression ratio (2506.11309). Baseline fits on one GPU in int4, so TP is for latency; my reading is the gain comes from overlap and fewer idle ranks.
- SD+TP, 8xA100, draft TP1 and base TP8: layer-parallel drafting sped drafting up to 1.62x and total up to 4.17x over vanilla, at up to 7% lower acceptance (2502.02493).
- TP on reasoning workloads, 4xGH200, vLLM 0.7.3: 14B got 1.7x at 4 GPUs; 1.5B was slower than one GPU (2509.19645). Baselines fit on one GPU, so TP adds bandwidth and compute only.
- Multimodal: encoder pool cut TTFT 32.8% to 71.9% vs DistServe (2501.05460). Qwen2.5-VL-72B on 4xH100 NVLink, TP4 had up to 3.77x higher TTFT than chunked PP (2509.24381). Encoder data parallelism under TP on 8xMI300X: -1.5% to +44.9% per config, mean +6.2% (0.4B ViT) to +17.7% (5.5B ViT) (ROCm blog).
- DiT, 8xL40 PCIe: PipeFusion 1.16x to 1.55x over best SP (2405.14430). Two nodes over Ethernet: single methods were several times slower on 16 GPUs than on 8; CFG-parallel hybrids reached 13.29x (2411.01738). DistriFusion needs NVLink (2402.19481).
- LoRA, 8xA100 NVLink: block-diagonal adapters 1.79x end to end for 70B, 1.63x for 8B; 1.36x on 8xA10G PCIe (2510.23346).
- RL: tree-reduction determinism across TP sizes costs 22% to 63% (2511.17826). DeepSeek-V4-Flash recipe holds 91.3% rollout throughput by using TP=1 with EP (vLLM blog). Layout switching gave up to 1.46x over vLLM on 32 H100; gain comes from freed KV memory (capacity) under TP (2612.05145).
- Prefix cache: cache-aware routing over 8 DP replicas raised throughput 82,665 to 158,596 tok/s (SGLang guide, older benchmark).

**Which pairs undermine or amplify.**
- Undermine: quantized all-reduce on NVLink (0.56x to 0.70x on 4xA100, 1.8x to 2.1x on 8xL4 PCIe) (2411.09510); TP for small reasoning models (2509.19645); determinism and TP (2511.17826); E/PD at light load adds TTFT (2612.15515).
- Amplify: FP8 plus TP raise SD target efficiency on Qwen3-30B 0.630 to 0.860 (2610.38981); SD adds 8% to AFD over wide EP (2611.07149); DP encoder on 5B ViTs.

**Does quantization shift the bottleneck to communication?** No source I read measures comm share across precisions on one model. Indirect evidence: int4 AWQ models stop gaining from TP early (3B draft 2.61 ms at 2 GPUs, 2.80 ms at 4; 70B 15.90 to 11.86 ms) (2506.11309). TP all-reduce already costs about 20% on NVLink in 2505.11329 (model types and precision not checked). Not shown for FP8 or MoE.

**Dense conclusions that fail elsewhere.**
- "SD is weak on MoE at low batch" fails for several fine-grained MoEs among 10 tested (speedup peaks at or near batch 1) (2610.38981).
- "TP everywhere" fails for 0.2% to 2.3% ViTs, MLA (one KV head duplicates KV under TP; SGLang guide), and SSM mixers needing custom partitioning (2602.21144).
- Prefix caching needs recurrent-state checkpoints for hybrids (2611.26020), balanced across TP ranks (2608.30386).
- xInfer states its evaluation is dense-only; TBIK tested only dense models.

## 3. Contradictions

1. MoE + SD. 2610.38981 finds batch-1 peaks with K=3 chains on H100/B200 vLLM. 2602.16052 finds a 127-token tree touches 54 of 64 experts (OLMoE, one A100). Likely cause: tree size, expert size and L2 residency; batch 1 in both.
2. PP vs TP. 2509.24381 favors PP for multimodal prefill (TTFT, 4xH100). 2612.05145 finds TP wins once KV growth shrinks decode batches. Prefill vs decode and load differ.
3. Disaggregation. 2501.05460 reports large gains; 2603.26498 reports GPU underuse at moderate scale; 2612.15515 shows no light-load gain. Request rate and GPU count differ.
4. Comm compression. 2411.09510 slows A100 NVLink runs; 2610.14277 reports 1.16x TTFT on idle A100. Kernel overhead and message size differ.
5. The ROCm blog lists 63 step3 all-reduces in text and 126 in its table.

## 4. Gap leads

1. Can a draft/verify GPU split (2506.11309) survive batch above 8 or MoE targets with EP? Evidence 2506.11309, 2610.38981, 2611.07149. Class D. Matters because only AFD pairs SD with EP. Closest: MineDraft (2603.18016), FastAFD. Killed if co-located SD within 5% across batch 1 to 64.
2. Does int4/FP8 raise the communication share at fixed model and TP degree? Evidence 2506.11309, 2505.11329, 2411.09510. Class H. Closest: none found in queries. Killed if share moves under 3 points.
3. Can TP-size-invariant determinism cover FP8 and MoE rollouts? Evidence 2511.17826, 2611.10611, vLLM blog. Class F. Closest: Detent (abstract only). Killed if Detent-style selection stays within 5% at changed TP.
4. Head-to-head encoder DP-in-TP, encoder pool, PP encoder on one model and rig. Evidence ROCm blog, 2501.05460, 2509.24381. Class D. Killed if gaps under 5%.
5. Do diffusion LLMs have any TP/PP/SP results? Evidence 2606.29094 only. Class M. Killed if existing TP engines already report scaling.
6. Hybrid prefix-cache placement under TP and DP routing. Evidence 2608.30386, 2611.26020, 2602.21144. Class F. Killed if state size is negligible per rank.
7. Elastic TP/DP for MoE long-tail rollouts. Evidence 2612.05145 (dense only), vLLM blog. Class F. Killed if EP already removes the batch-starvation effect.
8. Reasoning-length TP/SD/DP trade-off with current kernels. Evidence 2509.19645 (vLLM 0.7.3). Class I. Killed if TP2 gives at least 1.5x on 1.5B.
9. Many-adapter LoRA under TP with MoE bases. Evidence 2510.23346 (mostly one adapter), 2311.03285. Class F. Killed if adapter paging dominates over communication.
10. Omni: TP/EP of Thinker vs stage replication, per GPU. Evidence Qwen3-Omni blog, 2602.02204. Class D. Killed if replicas win at equal GPUs.

## 5. Coverage

arXiv queries: about 19, six returned zero (two from my wording; cause unknown for the last four). Topics: SD with TP, EP, PP; quantization with TP; multimodal encoder; PipeFusion/xDiT; diffusion SP; diffusion LLM serving; LoRA TP; prefix caching TP; RL rollout; omni; early exit. Nine web searches added vLLM/SGLang docs, blogs, hybrid-cache papers. Diffusion SP, multimodal and speculative decoding kept yielding new papers; omni, LoRA and prefix caching returned few arXiv hits, so they lean on web sources. Not opened: vLLM-Omni technical report (2610.09307), llm-d pages, PipeAxes (2611.34615), batch-vs-prefix homogeneity (2605.06046), MonoMoE, Episod body, vLLM PR 23909 beyond a snippet. Screened records are abstract-level only.
