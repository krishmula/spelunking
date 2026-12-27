# R17 production slice: what inference engines actually ship

Key aliases (all resolve to records in production.jsonl): `vllm#N`, `sglang#N`, `trtllm#N` = github-com-<org>-<repo>-issues-N (`vllm#34883` is a PR); `lmsys-ep` = lmsys-org-blog-2025-05-05-large-scale-ep; `deepseek-d6` = DeepSeek open-infra day 6; `vllm-wideEP` = blog.vllm.ai 2025-12-17; `vllm-par-doc`, `vllm-cp-doc`, `vllm-dp-doc`, `vllm-ep-doc` = docs.vllm.ai parallelism-scaling, context-, data-, expert-parallel pages; `trt-helixdoc` = TRT-LLM features/helix.md; `trt-helix`, `trt-adp`, `trt-dwdp` = TRT-LLM blogs 22, 10, 19; `trt-matrix` = feature-combination-matrix.md; `trt-relnotes` = release-notes.md; `lplb` = lmsys 2026-06-26 post; `aic` = 2601.06288; `mooncake` = 2407.00079. 18 full, 46 screen.

## 1. Taxonomy

| Problem | Family | Assumption | Cost | Status |
|---|---|---|---|---|
| Model too big | TP in node, PP across nodes (vllm-par-doc) | NVLink in node | PP bubbles, host sync | mature, buggy corners |
| MLA/MoE KV duplication under TP | DP attention + EP ("wide-EP") (lmsys-ep, deepseek-d6, vllm-wideEP) | lockstep ranks, fast fabric | idle ranks run dummy passes; slowest rank sets pace | mature, now default for DeepSeek-class |
| Expert skew | EPLB with redundant experts; dispatch-time LPLB/Waterfill; scheduler waits (trt-adp) | calibration data matches traffic | memory, migration traffic | emerging |
| Comm exposed | TBO/DBO microbatching | batch large enough | breaks at small batch | mature, fragile |
| Long-context KV reads | DCP, PCP, Helix (trt-helix) | MLA, Blackwell | many "Limited" cells | emerging |
| Prefill/decode interference | P/D disaggregation | fast KV transfer | rate matching | mature |
| Weight/KV capacity split | AFD (sglang#45568), DWDP (trt-dwdp) | peer bandwidth | engineering | emerging |
| Capacity change | Elastic EP (vllm#42515) | orchestrator | rank-failure paths | emerging |
| Config choice | `aic` search | measured op database | 25% MAPE in worst case | maintenance-only |

Abandoned or pruned: TRT-LLM 1.3 removed AutoDeploy, Star Attention, the WIDEEP backend and the TensorRT-engine path, whose `trtllm-build` carried the old `--auto_parallel` planner (trt-relnotes; reasons not given). Layer-split RPC/MLX remain small-cluster tools (llama.cpp RPC README: "fragile and insecure"; MLX needs RDMA over Thunderbolt for TP).

## 2. Answers

**Features that exist.** vLLM: TP, PP, DP, EP, DCP, PCP, Ray/mp executors, elastic EP, DBO, EPLB (vllm-dp-doc, vllm-cp-doc). SGLang: DP attention, TBO, EPLB, LPLB, PP prefill, AFD (in review). TRT-LLM: TP/PP/EP/ADP/Helix/DWDP/disagg (trt-matrix).

**Unsupported or broken combinations.**
- PP + any speculative decoding is "No" in trt-matrix; SGLang still gates PP and speculative decoding against each other, and allows PP only on the disaggregated prefill role (sglang#39634). LoRA with EP, Helix, attention DP and disagg is "Untested"; attention DP + Helix is "Known issues" (trt-matrix).
- vLLM: PCP unsupported with LoRA and DBO; PCP+DCP unsupported for dense MLA; EAGLE/EAGLE3 not with PCP (vllm-cp-doc). DCP+MTP gave NaN logits in 13/192 structured requests at DCP=2, 0/192 at DCP=1 (vllm#72719). TP2xPP4+DCP2+fp8 KV crashes 3/3 (vllm#74664). Elastic EP + EAGLE3 crashes (vllm#58479); draft EPLB rejected under elastic EP (vllm#77765, vllm-ep-doc). EPLB + MTP fails at startup for Nemotron-H (vllm#70145).
- DWDP: no TP>1, EPLB or overlap scheduler (trt-dwdp). Helix doc lists MLA only (trt-helixdoc).

**Recurring problems.**
- Hangs/desync: dummy-batch loop hung 5/15 ten-minute windows on ROCm (vllm#71863); no barrier between warmup stages (vllm#51340); 5/7 Ray TP8 startups wedged while /v1/models returned 200 (vllm#53157); rank-local early return around a collective deadlocks attention-DP (trtllm#17095, trtllm#24487); idle-rank SIGFPE leaves peers in NCCL (sglang#59908).
- Idle ranks: each dummy pass costs one slowest-rank step, 27.8 ms vs 2.7 ms idle (vllm#71863 comment); one idle rank's padded prefill graph allocated 6.14 GiB logits and OOMed (sglang#61326); one under-filled rank re-armed prefills, ITL p99 7.5 s (sglang#56820).
- Multi-node startup: DP=2 over two nodes JIT-looped >50 min vs ~3 min single node (vllm#54866); first dummy batch 10 s (vllm#57133).
- PP bubbles: host-synchronized PP prefill; decoupling gave beat 203.0→183.0 ms, +14.7% prefill tokens/s, bottleneck stage 95%→99.6% busy; 5.5-6.1% remains from whole-layer granularity (sglang#52619). Async scheduling + PP leaked context between users (vllm#38903).
- Memory imbalance: one redundant expert per EP rank ≈2.4 GB on DeepSeek-V3 (vllm-ep-doc); stage headroom "a few GB" (sglang#52619).
- EPLB cost: shared-expert overlap was disabled under EPLB by an unrooted guard; the reporter measured +9% to +14% decode and EPLB overhead 13-14%→2-3% after removing it (vllm#76075). Default policy rewrites 56-82% of slots with no workload change (vllm#71632).

**Published ideas not adopted, and why (as stated).**
- AFD: vLLM RFC auto-closed stale 2026-05-31 (vllm#22799); TRT-LLM pointed to Helix instead (trtllm#7253); SGLang has a full PR in review (sglang#45568). No stated technical rejection.
- Ring/sequence parallelism: Mooncake rejects it for worse MFU than single-node TP and added complexity, using chunked PP instead (mooncake §5.1). vLLM's ring RFC went stale (vllm#26133).
- Helix: vLLM took only the all-to-all+LSE backend for DCP (vllm#34883, correctness tests only); no attention/FFN layout switch.
- LPLB/METRO: unanswered in vLLM (vllm#67929); SGLang shipped LPLB, +0.84% to +7.34% with redundancy, -0.95% to -1.61% without (lplb).
- Prefix-affinity DP routing: four open PRs and one closed PR where review preferred an external router (vllm#75426). Built-in LB: P90 TTFT 9.21 s vs 0.71 s with client pinning at 192 agents.

**Missing, per developers.** Latency (TTFT 2-5 s, ITL ~100 ms; lmsys-ep); MTP with DP attention; flexible dense-FFN TP (lmsys-ep); KV-aware internal DP balancing (vllm-dp-doc); external-orchestrator scaling and rank-failure handling (vllm#42515, sglang#56988); cross-node DWDP (trt-dwdp); multi-node RDMA for MoRI EPv2 (vllm-ep-doc).

## 3. Contradictions
- vllm#71863: reporter blames unbounded host run-ahead; a commenter shows 5/15 vs 0/20 hangs by changing a ROCm queue-interception variable. Setup differs (cross-node DEP8 vs one node).
- trt-helix claims MLA, GQA and MHA and "decode-only, disaggregated"; the later Helix doc lists MLA only and adds aggregated Helix.
- TBO: -27% at 32 tokens/device, +25.5% at 256 (lmsys-ep) vs a flat DBO credit (vllm-wideEP); batch size explains it.
- DeepSeek 14.8k output tok/s/node (production average, deepseek-d6) vs SGLang 22.3k (peak, closed-loop, lmsys-ep).
- `aic`: TPOT MAPE 7.8% single node vs 25.49% throughput on two-node DeepSeek-V3.
- vllm#43420 first blamed shm_broadcast, then retracted it as a symptom.

## 4. Gap leads
1. **D.** Which parallelism x feature combinations fail? Evidence: trt-matrix, vllm#74664, vllm#72719, vllm#58479, vllm#70145, sglang#39634. Searched GitHub issues only. Kill: a randomized grid passes.
2. **L.** How much decode time under DP+EP goes to dummy passes at realistic arrivals, and can KV-waiting ranks skip collectives? Evidence: vllm#71863, vllm-dp-doc, sglang#56820. Closest: trt-dwdp (removes sync), vLLM prefill hold. Kill: <2% of step time.
3. **E.** Where does TBO/DBO break even by batch, EP width and attention time? Evidence: lmsys-ep, vllm-wideEP, vllm#57177.
4. **C.** EPLB assumes calibration matches traffic. How do EPLB, LPLB and Waterfill behave on drifting mixed traffic and what does migration cost? Evidence: lplb (benchmark prompt sets only), vllm#71632, lmsys-ep.
5. **M/E.** Is chunked PP (Mooncake) better than PCP/ring prefill, head to head? Evidence: mooncake, vllm#25749, vllm#26133. Kill: PCP matches MFU.
6. **F.** Does Helix-style attention/FFN re-layout help GQA models on 8-GPU Hopper at 128K? Evidence: trt-helix (vendor-only, MLA, GB300), vllm#34883.
7. **D/G.** AFD vs Helix vs wide-EP head to head: three stacks chose different answers; no open comparison found. Evidence: vllm#22799, trtllm#7253, sglang#45568.
8. **L.** Rank-failure behavior of DP attention + EP (dead rank freezes dispatcher, elastic scale-down). Evidence: sglang#56988, vllm#42515.
9. **H.** Config-search accuracy on wide-EP: `aic`'s listed validation sweeps stop at TP/EP 8 and it is now maintenance-only. Evidence: aic.

## 5. Coverage
About 70 `gh search issues` queries (vllm, sglang, TensorRT-LLM, dynamo, DeepSpeed) and about 30 page fetches; no web-search tool calls, no search.py queries (two arXiv fetches). New results dried up on feature-composition and DP/EP hang terms. Not opened: vLLM pipeline_parallelism and elastic_ep doc pages (fetch failed), AsyncPP design doc, DWDP arXiv 2604.01621, SGLang GB200 posts, Meta/Google/ByteDance/Alibaba posts, TGI, DeepSpeed multi-node material. Issue claims are single-reporter unless a fix PR is cited.
