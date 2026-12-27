# R17 slice `select`: choosing the parallelism configuration

Records: 41 sources in [select.jsonl](/Users/krishna/dev/spelunking/research/R17-distributed-parallelism/frontier/select.jsonl), 17 full and 24 screen. Keys are arXiv ids. Page numbers are PDF pages.

## 1. Taxonomy

**Problem.** Pick TP, PP, DP, EP degrees, batch caps, replica counts and the prefill/decode split for a model, GPU budget and SLO.

| Family | Assumption | Tradeoff | Status |
|---|---|---|---|
| Training auto-parallelism (Alpa 2201.12023) | static graph, profiled stages | no KV cache or decode loop | ancestor; inherited by AlpaServe 2302.11665, which covers one-pass models only |
| Simulator-guided search (AlpaServe, DistServe 2401.09670) | workload distribution known, execution predictable | fidelity only checked at deployed configs | mature |
| Profiled iteration-level simulators (Vidur 2405.05465, APEX 2411.17651, LLMServingSim 2408.05499, 2602.23036, Splitwise-sim 2311.18677) | profile per model and GPU | in-regime accuracy, no transfer | mature; breaks on MoE, chunked prefill, new engine versions |
| Operator-database estimators (AIConfigurator 2601.06288) | steady state, fixed concurrency | fast (1.5 ms per config), no queueing | emerging |
| Roofline-plus-fit simulators (BestServe 2506.05871, BLIS 2610.14255, ROSS 2611.34978, Frontier 2605.21312) | physics terms plus fitted scalars, or real scheduler code in the loop | generalise to new GPUs and models, miss contention | emerging; 2026 is the fast-moving year |
| Hardware design models (LLMCompass 2312.03134) | tile-level model | design space, not deployment | niche |
| Runtime switching (Seesaw 2503.06433, Shift 2509.16495, Nitsum 2605.05467, Flying Serving 2602.22593, ReMP 2606.18741, HAP 2508.19373) | switch cost is small | needs a trigger rule | emerging; mostly threshold rules, not predictors |
| Heterogeneous and cost search (Helix 2406.01566, 2502.00722, Mélange 2404.14527) | MILP over profiles | picks GPU types as much as parallelism | adjacent |

Neglected: rank-level validation, multi-node and PP, topology and contention, CPU overhead.

## 2. Answers

**Accuracy and held-out conditions.**
- Seen configs: Vidur under 9% (2405.05465). BLIS median E2E 6.7% over 36 vLLM runs, fit on H100 only (2610.14255). ROSS 5.3% E2E, 4.5% TPOT (2611.34978). AIConfigurator TPOT 7.8%, TTFT 16.9–22.1%, DeepSeek-V3 two-node throughput 25.5% (2601.06288). DistServe and AlpaServe SLO attainment within 2% (2401.09670, 2302.11665).
- Held-out hardware: BLIS 15.7% on A100 and 13.3% on L40S against 5.5% on H100. Held-out models: six unseen in BLIS, three in ROSS. LEDGE 7.44% zero-shot across model families on edge devices (2611.24085). Most others are profiled on the target.
- Load: BLIS 25% on a reasoning workload. BestServe 8.6–12.1% but 30.1% for long generation (2506.05871).
- Independent tests disagree with authors. 0.95% in-regime (2602.23036) against 17–619% across simulators in BLIS's runs. AIConfigurator makespan error up to 170% on vLLM/H800 (2605.21312).

**Ranking or absolute fit.** No source reports a rank correlation over parallelism configs.
- Closest: ROSS ran its 9 predicted-frontier configs and the top predicted one was also the top measured (8.2% error). AIConfigurator confirmed one global optimum (TP2, batch 8) by exhaustive run. BLIS's 4-GPU pick met the SLO at 96–112 ms measured against 46 ms predicted: right on feasibility, 2x off on time.
- Failures: APEX predicted EP faster than TP for Mixtral-8x22B but measured TP won (2411.17651). AIConfigurator's 4-GPU pick measured 732 ms against 188 predicted (2610.14255). An APEX pick left the SLA (+17.5 ms TTFT) on real vLLM (2605.21312).
- Single-GPU case: a weights-over-bandwidth roofline had 29.6% error but GPU rank tau 0.88, while a learned model had 8.5% error and tau 0.78 on an unseen GPU (2607.02391). Absolute error and rank quality are separate properties.

**What predictors omit.**
- Contention: BLIS error 2.5% at TP1 and 15.5% at TP2 (2610.14255). Measured NVLink all-reduce plateaus near 250 GB/s (prefill) and 150 GB/s (decode) of 600 peak (2610.05305).
- Topology: BLIS cannot see it. A simulated TP16EP2 takes 3.7–4.4x TP2EP16 (2609.37828, simulation only).
- Skew and stragglers: LLM-Optimizer treats MoE as dense, about 90% error (2610.14255). PP bubbles from uneven batches (2504.14775). Per-rank MoE stragglers (2605.21312).
- CPU and runtime: CUDA graphs cut TPOT 32–47% and KV-budget error reaches 27% (2605.21312). A detokenizer bottleneck was found only through a sim-versus-real gap, worth 35.8% (2611.34978). BestServe argues decode is dispatch-bound.
- Memory: BestServe ignores it. Most others prune OOM configs only.

**Loss from a wrong or fixed choice.**
- Hardware sweeps against the best static layout: Seesaw 1.45x on A10 and 1.29x on L4 (PCIe), 13% on 8xA100 NVLink, near zero at four NVLink GPUs (2503.06433). Shift: TP-only gives up a third of high-load throughput; DP-only is 2x slower at low load (2509.16495).
- Uniform TP on heterogeneous replicas: -33% on average (2502.00722).
- Simulated: best config for another trace costs up to 2x, and a 20 ms TBT SLO change moves cost 1.85x (2405.05465). ROSS's pick is 34.3% above a TP8-only search.
- DistServe: re-tuning parallelism on a colocated engine gained nothing, so its gain is credited to disaggregation, not search.

**Capacity versus compute.** Few papers separate them, and none on hardware.
- 2608.23962 (simulated): 8x GPUs raise capacity per dollar only 21%. TP2 to TP4 on a 70B model gives 3.38x throughput for 2x GPUs because TP2 is "capacity-starved", and TP8 scales at 31.9%.
- Seesaw: TP and PP grow KV space super-linearly, DP linearly. APEX picks 4-way DP on H200 (more memory, same compute) versus 2-way on H100, simulated only.
- LLMCompass: 6.4x memory gives over 12x batch but 1.42x throughput as KV reads bind.
- AlpaServe: no model-parallel gain once all models fit in memory.
- AIConfigurator's 2x disaggregation gain and DistServe's headline numbers do not split capacity from interference removal.

## 3. Contradictions
- 0.95% (2602.23036) versus 17–619% (2610.14255): own profiled hardware and 300 requests against a third party's setup and a 1,000-request subset.
- Prefill: DistServe says tighter SLO favours intra-op; Dell says tight TTFT favours PP8 (2610.19405). DistServe's rule holds at low rate. Dell's SLO is 5–10 s at concurrency 256, a saturated regime where pipelines win on throughput.
- Disaggregation: 2x (AIConfigurator), 2.0–4.6x (DistServe), versus Seesaw's 6x prefill/decode mismatch on 8x40GB and Frontier's PDD/AFD flip at TTFT 500 ms against 3000 ms.
- BestServe's abstract says 20% error; its body says 30.1%.
- TP scaling: 31.9% efficiency at TP8 but 169% from TP2 to TP4 in one simulator (2608.23962). Explained by capacity starvation.

## 4. Gap leads

1. **Do any predictors rank parallelism configs correctly over a full grid on an unseen GPU?** H. Evidence: 2607.02391, 2611.34978, 2610.14255. Why: selection needs ordering, not MAPE. Closest: single-GPU tau (2607.02391), nine-config top-1 (2611.34978). Killed if a simulator hits tau>=0.9 and low regret on an unseen GPU.
2. **Does a fitted effective-bandwidth term remove the TP-degree bias in predictors?** C, H. Evidence: 2610.05305, 2610.14255. Why: peak-bandwidth models bias against higher TP at decode. Closest: RAPID-LLM (2512.19606), mixed training and inference. Killed if a fitted term removes the TP-degree trend in error.
3. **On hardware, how much of the gain from more GPUs comes from KV capacity rather than compute?** D. Evidence: 2608.23962, 2503.06433, 2411.17651. Why: it decides whether more GPUs, more HBM or smaller KV is the lever. Closest: simulated only. Killed if the TP2-to-TP4 superlinearity vanishes with KV memory held fixed.
4. **How large is the hindsight regret of the best fixed config over production traces?** G. Evidence: 2605.05467, 2509.16495, 2605.21312. Why: sets the ceiling for switching systems. Closest: oracle on one A100 trace. Killed if best-fixed is within 5% of per-window oracle after switch cost.
5. **How much predictor error flips the chosen config?** E, K. Evidence: 2604.07472, 2605.21312. Why: tells what MAPE is enough. Closest: a 1.5x delay stress test. Killed if picks are stable up to 30% error.
6. **Do different prefill and decode layouts pay under online SLOs with chunked prefill?** D. Evidence: 2503.06433 (offline), 2605.05467. Closest: DistServe-style disaggregation. Killed if colocated best-fixed matches prefill/decode-split.
7. **Do per-module (attention versus expert) layouts pay beyond four PCIe GPUs?** F. Evidence: 2508.19373. Killed if per-module gains vanish on NVLink nodes.
8. **Do measured EP versus TP orderings match simulation across topologies and skew?** L. Evidence: 2411.17651, 2609.37828. Closest: simulation only. Killed if measured order matches the simulator across topologies.
9. **What is the absolute error for PP and multi-node configs?** B. Evidence: 2610.14255, 2601.06288, 2405.05465. Killed if two-node errors match single-node.
10. **Does CPU overhead flip TP-degree rankings for small models?** I. Evidence: 2506.05871, 2611.34978, 2605.21312. Killed if GPU-only models keep the ranking with CUDA graphs on.

## 5. Coverage
- 16 arXiv title/abstract searches (simulators, config search, auto-parallelism, disaggregation, re-sharding, heterogeneous, adaptive, MoE, LLMCompass, AlpaServe, APEX). Last queries returned nothing new except 2609.37828 and 2508.19373. Two web searches (ranking accuracy; Mélange) found 2607.02391 and 2608.23962. Reference lists of 2610.19405 and 2610.14255 were mined.
- Not opened: Unity/FlexFlow, HexGen-2, SimAI, TokenSim, InferSim, llm-optimizer, Mooncake, Sarathi-Serve. BLIS appendices A-H and figure-only numbers (APEX Fig 6, BestServe Fig 11, ROSS Fig 10) were not read. AlpaServe, Splitwise, LLMCompass and HAP were read selectively.
- Section labels inside prose fields are approximate; the `loc` fields and quotes are machine-checked (0 problems).
