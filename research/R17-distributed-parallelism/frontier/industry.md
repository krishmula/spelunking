# R17 industry slice: engineering posts, docs and industry papers

38 records in [industry.jsonl](/Users/krishna/dev/spelunking/research/R17-distributed-parallelism/frontier/industry.jsonl) (14 full, 24 screen). Keys are arXiv ids or these aliases: `meta-mlsys` = MLSys 2026 Meta deployment paper; `aws-pt2` = AWS "Where to split" part 2; `semi-gb200` = SemiAnalysis GB200 vs B200; `google-ironwood` = Google GLM-5.3 Ironwood post; `vllm-dcp`, `vllm-eep2` = vLLM 2026-08 and 2026-10 posts; `lmsys-eep` = SGLang Elastic EP; `lmsys-gb200-1/-2`, `lmsys-gb300`; `amd-wideep` (MI300X, Nov 2025), `amd-glm53`, `amd-mi355`; `nv-wideEP`, `nv-dynamo-moe`; `baseten-mn`; `kimi-guide`. Production.md sources are not repeated.

## 1. Taxonomy

| Problem | Layout family | Assumption | Cost | Status |
|---|---|---|---|---|
| MoE decode too memory-bound at small per-expert batch | Wide EP with DP attention, one or few experts per device (2506.12708, 2508.02520, lmsys-gb200-2, semi-gb200) | Fabric much faster than IB | Fault radius, imbalance, all-to-all latency | Mature on NVL72 and CloudMatrix; capped at EP8 on B200/RoCE |
| Attention and FFN want different batch | AFD / MoE-attention disaggregation (2504.02263, 2508.02520, 2611.07149) | Fast cross-node hop every layer | GPUs spent on experts | Contested: 1.90x (Ampere) vs at most 1.17x (NVL72) |
| Model does not fit one node | PP across nodes, TP inside (aws-pt2, kimi-guide, meta-mlsys) | Node fabric is the fast one | Bubbles | Mature |
| Long-context KV capacity | DCP (vllm-dcp, google-ironwood), CP ring (2411.01783) | MLA or GQA, fast links | Decode latency up under CP | Emerging |
| Prefill vs decode mismatch | Phase-specific layouts: PP or small EP for prefill, TP or wide EP for decode (meta-mlsys, google-ironwood, 2506.12708) | Disaggregation | KV transfer, ratio tuning | Mature, but Baseten lists it "limited-availability" |
| Fault radius | Small EP groups (amd-wideep) or elastic EP (lmsys-eep, vllm-eep2) | Redundant experts | Memory | Emerging |

Dropped or reversed: TBO/DBO on NVL72 (lmsys-gb200-1, lmsys-gb300); attention-DP and multi-host TP16 at 1M context (google-ironwood); wide EP beyond EP32 on one rack (2611.07149). Neglected: GPU-side idle accounting; no 2025-26 post found with an idle-rank breakdown.

## 2. Answers with numbers

**Which layouts operators deploy, per phase.**
- Huawei: decode EP320 with DP320 attention on 160 NPUs, prefill EP32 on 16 NPUs with SP-TP-SP MLA (2506.12708). Production colocated DP288+EP288; MoE-attention variant 480 attention dies (TP=1, 3 DP domains) + 288 EP dies (2508.02520).
- SGLang GB200: decode 48 EP ranks, prefill instances of 2-4 ranks (lmsys-gb200-2).
- SemiAnalysis/Dynamo-TRT on GB200: prefill TP=4 (4 GPUs), decode EP=8 at low load, EP=32 at 100-175 tok/s/user, EP=4 with prefill TP=12 at the highest concurrency; B200 stays EP=8 (semi-gb200).
- Meta: online 70B prefill PP4-TP2, decode TP8; offline 405B prefill PP8, decode PP32; Maverick best layout TP4DP4-TP4EP4, 899 vs 618 for TP8 (meta-mlsys).
- Google TPU: prefill PP8, decode TP8/EP1 with 8-way DCP (google-ironwood).
- AMD: DP8+EP8 per node, EP16 in four-node 2P2D instances (amd-glm53, amd-wideep). Moonshot: smallest unit 16 GPUs, TP16 or DP16+EP (kimi-guide). Baseten: 16xH100, TP or EP (baseten-mn).
- Not found: Fireworks, Groq, Character.AI, Together layouts, TGI multi-node.

**What limits scaling.**
- Fabric: EP all-to-all falls from 900 to about 50 GB/s per GPU off the NVLink island, 18x (semi-gb200). DeepSeek's ceiling is 14.76 ms TPOT on IB vs 0.82 ms at 900 GB/s (2505.09343).
- KV capacity: DCP lifts a B200 node from 1,863 to 6,091 tok/s/GPU (vllm-dcp). AMD's two-node EP16 beats two single nodes by 1.10-1.30x only once a node runs out of KV (amd-glm53). Both are capacity gains, not compute.
- Fault radius: 2-3 minute restart vs 6-7 s with elastic EP (lmsys-eep); vLLM 197 s restart vs 0.82 s (vllm-eep2).
- Host idle: 15.7-20.4 ms TPU bubbles per batch change, 60% of decode idle (google-ironwood).
- Cross-node TP: Maverick TP8 to TP16 618 to 329 (meta-mlsys); DeepSeek-V3 TP16 585 vs TP8 704 tok/s (aws-pt2); CP vs TP16 gap 15% at 2 nodes, 100% at 8 (2411.01783).

**Tried and dropped.** Two-batch overlap off on NVL72 (lmsys-gb200-1) in favor of single-batch overlap (lmsys-gb300). Attention-DP2 lost 26% throughput and had 2.4x worse interactivity at 1M context; PP4xTP2 and PP2xTP4 lost 23-50% to PP8; chunk 8192 cut prefill 55% (google-ironwood). "Kill-P-to-preserve-D" was an early failure policy (2508.02520). Wide EP peaks at EP16-EP32, not EP64 (2611.07149).

**Numbers that separate communication, imbalance and idle.**
- Communication: dispatch+combine 36% of a 93 ms step; attention 21.8% (2508.02520). Two nodes cost 16 ms vs 4 ms per step of expert communication before overlap at 128 tokens (aws-pt2, arithmetic from measured 3.4-3.9x).
- Imbalance: dispatch/combine max latency up to 10x min (2508.02520); default EPLB 5,655 vs perfect-EPLB 6,688 tok/s/NPU, an 18% gap (2506.12708); prefill length skew under DP32 attention leaves short-sequence dies idle, fixed by SP packing (2506.12708).
- Idle: google-ironwood (99.7% busy in steady steps). No GPU wide-EP idle fraction was published in this slice; production.md has the dummy-pass numbers.

**Vendor-measured only.** GB200/GB300 NVL72 results (lmsys-gb200-1/-2, lmsys-gb300, nv-wideEP, semi-gb200: InferenceMAX asks vendors to submit best-practice configurations); nv-dynamo-moe 6x and 3x are simulator output; Huawei, Google TPU and AMD numbers are vendor runs. Less vendor-bound: aws-pt2 (H200, EFA), meta-mlsys (anonymized hardware), 2611.07149 (academic, one rack).

## 3. Contradictions

- Baseten says VRAM bandwidth, not interconnect, bounds inter-token latency (baseten-mn); DeepSeek and SemiAnalysis say all-to-all bandwidth sets the ceiling (2505.09343, semi-gb200). Batch and layout differ: TP on 16 H100 vs one expert per device at about 32 tokens each.
- DeepSeek-V4 reports communication time below computation per MoE layer, so lower bandwidth suffices (2606.19348); SemiAnalysis finds decode "network-bound" at 75-175 tok/s/user. Regimes differ: fused-wave kernels at large tokens vs small batches.
- AFD: 1.90x per GPU (2504.02263, Ampere, vLLM/TRT-LLM baselines the authors say hit multi-node limits) vs at most 1.17x and a tie on NVL72 against tuned wide EP (2611.07149).
- Small-radius EP16 (amd-wideep) vs EP48-72 (lmsys-gb200-2, production.md) vs the EP16-32 peak on one rack (2611.07149): fabric and failure model differ.
- TBO: required at H100 (production.md lmsys-ep), disabled on NVL72 (lmsys-gb200-1); Perplexity finds dual-batch overlap only modest on EFA (2510.27656).
- 25x GB300 claim uses an H200 point at 50 tok/s/user that the authors chose (lmsys-gb300).

## 4. Gap leads

1. **H.** What fraction of a wide-EP GPU decode step is exposed communication, imbalance wait and idle at production arrivals? Evidence: 2508.02520, 2506.12708, semi-gb200, google-ironwood. Closest: xDeepServe Fig. 20 (NPU, closed loop). Kill: all three under 5% on GPUs.
2. **E.** Where does EP width peak per fabric (EP16-32 in 2611.07149 vs EP48-72 in lmsys-gb200-2)? Same model, rack, SLO sweep. Kill: EP72 wins at matched SLO.
3. **C.** Attention-DP loses below live batch about 96-128 per worker (google-ironwood). Does that crossover hold on GPUs with DeepSeek-V4/Kimi long-context agent traces? Evidence: vllm-dcp, google-ironwood. Kill: DP wins at batch 2-29 on B200.
4. **I.** Map TBO/DBO break-even by link bandwidth and tokens per device. Evidence: lmsys-gb200-1, lmsys-gb300, 2510.27656, amd-wideep. Closest: production.md lead 3. Kill: overlap helps on NVL72 at some batch.
5. **L.** Goodput curve vs EP width including failures: amd-wideep argues small radius, lmsys-eep argues elasticity, nobody publishes the availability trade. Kill: restart cost negligible against batch gain.
6. **B.** Beyond 72 GPUs on GPU fabrics: B200 caps at EP8 over RoCE (semi-gb200), Huawei runs EP320 on a 384-NPU pod. Is a multi-rack GPU EP above 72 ever beating EP32 plus replicas? Kill: EP32 replicas match.
7. **D.** Phase-specific search accuracy: Meta's simulator is within +/-5% on single-host and few-host layouts (meta-mlsys), but production.md's `aic` reports 25% MAPE on two-node DeepSeek. Does the Meta method hold at EP32+? Kill: error under 10% there.
8. **F.** PP prefill for MoE on GPUs: Google PP8 avoids per-layer all-reduce and expert imbalance; Meta uses PP4-TP2 and PP8; GPU EP prefill dominates posts. Head-to-head on NVL72? Kill: EP prefill wins at equal TTFT.
9. **J.** Heterogeneous AFD (H20+L40S 1.7x per cost in 2504.02263; Trainium+CS-3; Groq LPX in 2611.07149, ideal 2.48x). Any measured result outside vendor posts? Kill: no cost gain after link costs.
10. **K.** DeepSeek-V4's rule C/B <= 6,144 FLOPs/byte (2606.19348) as a predictor of the EP width limit on H100, B200, Ascend. Kill: measured peak diverges from prediction.

## 5. Coverage

23 web searches (xDeepServe, CloudMatrix, SGLang/LMSYS GB200/GB300, Dynamo, DeepSeek hardware paper, vLLM blog, Meta CP, MegaScale-Infer, Google TPU/Pathways, AMD, Perplexity, Character.AI, Together/Fireworks/Baseten, Alibaba, Cerebras/Groq, TGI/Intel, Moonshot, DeepSeek-V4, Meta Llama serving, Groq, Intel, Meta production) and about 50 fetches; no `search.py` queries were run. New layout facts stopped appearing after the AMD, Google, Meta and AWS posts.

Not opened or thin: Perplexity multi-node DeepSeek blog and Intel Llama 4 article (fetch failed); Fireworks (one search hit, not read); Groq (only secondary articles, no first-party parallelism source); Alibaba (search returned only academic papers: Moebius 2606.26607, ELDR 2607.00466, not fetched); Character.AI (post has no parallelism content); TGI multi-node (only HF Transformers docs); TRT-LLM DeepSeek-V4 blog and vLLM DeepSeek-V4 blog (not read for layouts); DeepSeek open-infra posts were already in production.md. Screen records were checked for the quoted sentence and the setup lines I read, not full text.
