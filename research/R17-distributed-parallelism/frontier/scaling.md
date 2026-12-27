# R17 frontier, slice `scaling`: measurement and limits of multi-GPU inference scaling

43 records in [scaling.jsonl](/Users/krishna/dev/spelunking/research/R17-distributed-parallelism/frontier/scaling.jsonl): 17 full, 26 screen. Keys in parentheses. "My arithmetic" marks numbers I computed, not source claims.

## 1. Taxonomy

**Problems.** (a) Where TP, PP, DP or hybrids stop paying, by model size and phase. (b) Which cause eats the loss: collective latency, CPU and host work, pipeline bubbles, stragglers, KV capacity. (c) Distance from the weight-read floor. (d) Energy and cost of layouts. (e) Numeric reproducibility across layouts.

**Families.**
- *Layout sweeps on one node* (mature): 2610.05305, 2610.19405, 2605.19775, 2509.19645, 2506.11309. Assumption: one NVLink node is the unit. Weakness: nearly all stop at 8 GPUs.
- *Multi-node strong scaling* (emerging): 2511.09557, 2507.14392, 2611.20289. Few exist.
- *Loss attribution* (emerging): oracle removal of the all-reduce (2607.08973), per-GPU matmul/other/comm/idle breakdown (2511.09557), kernel buckets (2610.05305), per-iteration task split (2606.01927), CPU-core sweeps (2603.22774).
- *Floors* (neglected): a blog microbenchmark (wayne-is-a-dev-blog-nccl-nvlink-bandwidth), megakernel papers (2606.09682, hazyresearch blog), and SiFAR.
- *Variability and stragglers* (emerging, MoE-centric): 2606.00735, 2605.19945, 2611.17206.
- *Energy* (thin): 2512.03024, 2605.14249, 2603.17280, 2610.28576.
- *Reproducibility across layouts* (growing 2025-26): 2506.09501, 2511.17826, 2611.10611, 2612.11575.
- *Vendor benchmarks* (MLPerf, InferenceX): per-GPU numbers across unequal systems, so not controlled scaling.

## 2. Answers with numbers

**Where does adding GPUs stop helping?** It depends on model size, batch, interconnect and metric.
- TPOT, small batch, int4 weights, 8 H800 (2506.11309 Table 1): 1B flat from 1 GPU; 3B best at 2; 8B best at 2 (3.46 ms, then 3.50 and 3.78); 70B 24.78, 15.90, 11.86, 11.22 ms for 1/2/4/8 GPUs, so 4 to 8 gains 6%.
- Batch 1, Llama 3.1 8B FP8, H200 megakernel: TPOT 2.73 to 1.43 ms from TP1 to TP8, 1.9x for 8x GPUs (2607.08973). All-reduce is 30% of time.
- Model that fits one GPU: 14B on 4 GH200 gains 1.7x; 1.5B is slower on multiple GPUs (2509.19645).
- Multi-node: 70B on A100 improves to about 8 GPUs, then stays flat or rises after 16; 405B from 16 to 128 GPUs is flat or rising (2511.09557). Llama-3.2-3B TP=8 over two nodes has TPOT 11.56 ms vs 0.86 ms at TP=4 (2507.14392; vLLM custom all-reduce disabled).
- TTFT keeps falling longer: 90 to 30 ms at TP=8 over two nodes in 2507.14392; communication is about 40% of TTFT at high TP (2610.05305).
- Throughput per GPU: 70B TP=8 is 21% below 2x TP=4 in vLLM (2606.01927); PCIe A100 QwQ-32B at batch 128: 2300, 2350, 1790 tok/s for TP 2/4/8 (github-com-vllm-project-vllm-issues-16300).

**Attributed separately on the same system?** Partly, one cause at a time.
- 2607.08973 deletes the all-reduce: +18% (TP2) and +43% (TP8) on Llama 8B.
- 2606.01927 splits an iteration: non-scalable work is about 41% for Qwen-32B at TP=4.
- 2603.22774 varies CPU cores: probe TTFT improves 1.47-7.11x.
- 2511.09557 reports idle per GPU but only hypothesizes its cause (pipeline bubbles); its GEMM microbenchmark shows halving M (PP micro-batches) barely helps decode, halving K (TP) does.
- 2610.05305 buckets kernels but leaves "other" unsplit.
- I found no run that separates all-reduce, host work, idle and tile effects in one TP sweep.

**Distance from the floor.** My arithmetic, assuming 4.8 TB/s H200 (stated in 2605.19775) and 8 GB FP8 weights: the floor is 1.7 ms at TP1 and 0.21 ms at TP8. Measured 2.73 and 1.43 ms (2607.08973) are 1.6x and 6.9x above. For int4 70B on H800 (3.35 TB/s is my assumption), 35 GB gives about 10 ms at 1 GPU and 1.3 ms at 8. Measured 24.78 and 11.22 ms (2506.11309) are 2.4x and 8.6x above. A launch-bound all-reduce costs 23.1 us on H100 NCCL, so 160 per token is 3.70 ms (single blog, serial, no overlap). Megakernels cut this: SiFAR reports 4-5 us, and the Hazy post says stock engines used about half of H100 bandwidth at batch 1.

**Capacity vs compute vs bandwidth.**
- 2605.19775: 32B TP=8 beats DP (6.15x vs 4.9x on 8 H200), which they attribute to freed KV capacity. This is inferred from where curves cross, not from a capped-KV run.
- 2606.01927 claims the same cause for superlinear TP but I found no ablation.
- Studies using models that fit one GPU (2509.19645, 2506.11309, 2507.14392) isolate speed from capacity.
- 2611.20289 is the cleanest: it compares splitting with a derived two-replica baseline. Two GPUs give median 1.59x peak throughput with TP, and replicas win at c=64 on 11 of 13 models.

## 3. Contradictions

1. **TP-2 replicas vs DP.** 2606.01927 finds two TP-2 instances beat four single-GPU instances for 13B and 32B. 2605.19775 finds DP=8 best for 14B (332 s vs 1172 s for PP2+TP4). Differences: H100 80 GB with per-GPU batch 32 vs H200 141 GB with long reasoning outputs, which change KV pressure.
2. **PP.** 2610.19405 finds PP8 best for TTFT and tight-SLO goodput at concurrency 128-256 (14B, H200). 2605.19775 finds PP=8 7.6x slower than TP=8 for 405B; 2507.14392 and 2511.09557 find PP poor for decode. Difference: concurrency fills the pipeline.
3. **TP past 8.** 2610.05305 sees TTFT and ITL fall through TP8 (A100 NVLink); 2606.01927, 2506.11309 and vLLM #16300 see plateaus or drops. Differences: batch, int4 vs FP16, PCIe vs NVLink, host work.
4. **Cross-node TP.** 2511.09557: plateau. 2507.14392: 13x worse TPOT. 2611.20289: TP lost to PP over TCP but won over RDMA (8 KiB all-reduce 143 us to 27 us). Differences: model size, link, custom all-reduce.
5. **Energy vs latency.** TP16 PP1 had the lowest J/token for 405B on 16 H100 (2512.03024), while latency plateaus past 16 GPUs in 2511.09557. Metrics and loads differ.
6. **Cost of determinism.** 1.04-1.17x TPOT (2611.10611, batch invariance) vs 22-63% (2511.17826, TP-size invariance) vs 19-40% (2612.11575, cross-GPU).

## 4. Gap leads

1. **Full attribution (H).** Can one TP 1-8 sweep, batch 1-64, split step time into matmul, attention, all-reduce, host, sampling and idle, using oracle ablations? Evidence: 2607.08973, 2606.01927, 2610.05305, 2511.09557. Closest: each covers one cause. Dies if removing three causes leaves under 10%.
2. **Capacity ablation (C).** Does TP beat DP at equal GPUs when the KV pool is capped at the DP size? Evidence: 2605.19775, 2606.01927, 2611.20289. Dies if the 6x gap stays.
3. **Phase diagram for contradiction 1 (E).** Sweep GPU memory, per-GPU batch and output length against best TP degree. Evidence: 2606.01927, 2605.19775. Dies if batch alone explains it.
4. **Floor fraction by TP degree (K).** Fraction of weight-read floor across vLLM, SGLang, TRT-LLM and a megakernel. Evidence: 2607.08973, 2506.11309, wayne blog. Closest: none gives engine-by-TP fractions. Dies if all engines are within 20% of one curve.
5. **Dense-model stragglers (L).** Does per-GPU speed spread (7% MoE kernel, up to 22% cited) cost TP decode? Evidence: 2606.00735, 2611.17206, 2603.22774. Closest: MoE-only (2605.19945). Dies if under 1% of step.
6. **Reproducible low-latency all-reduce (D).** Evidence: 2511.17826, 2607.08973, vLLM #51290. Dies if fixed-order one-shot reduction is already bit-stable across TP.
7. **Controlled per-GPU scaling in MLPerf/InferenceX (G).** Per-GPU is "not a primary metric" (NVIDIA blog) and compares 8 vs 72 GPUs. Evidence: inferencex GB200 blog, CoreWeave page. Dies if the dashboard publishes same-recipe scale tables.
8. **Dense TP on a 72-GPU domain (I).** Does the 16-GPU plateau move? Evidence: 2511.09557, inferencex GB200 blog (MoE only). Dies if 405B TP scales at 72.
9. **Cost and energy at fixed SLO vs GPU count (H).** Evidence: 2512.03024, 2509.19645, 2605.14249. Dies if a tabulated TCO-per-token curve exists.
10. **Numerics in scaling claims (H).** Speedups across TP sizes compare different functions (2506.09501: up to 9% accuracy shift; 2 and 4 GPUs only). Dies if accuracy matches across TP at the same speed.

## 5. Coverage

- **arXiv queries (15):** TP decode latency characterization; "scaling efficiency" (0 hits); TP scaling inference; multi-GPU characterization; strong scaling; MLPerf; InferenceMAX (0); straggler; nondeterminism; TP reproducibility; all-reduce small message (0); Amdahl; roofline TP; weak scaling; does not scale.
- **Web searches:** InferenceMAX/InferenceX, MLPerf, GPU variability, determinism, energy, megakernels, vLLM issues, 405B multi-node.
- **Saturation:** the last four arXiv queries returned nothing new.
- **Not opened:** MLCommons result tables, the InferenceX live dashboard (JS), Crusoe's page (navigation text only), Helix and EnergyLens methods (abstract only), vLLM issue #8089.
- **Concerns:** several Dell-authored results (2610.19405, 2610.05305) share one engine version. Single-author blogs and issues are marked `engineering` or `secondary`.
