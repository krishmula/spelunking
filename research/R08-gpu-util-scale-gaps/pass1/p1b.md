# Pass 1 kill-search: p1b (C4, C5, C6, C7)

Sources: new rows L651-L668 in `p1b.tsv`; existing ledger rows cited by id.

## C4. Intra-GPU prefill/decode splitting vs a ratio-tuned disaggregated pool behind a router

1. Novelty: Survives. Every intra-GPU split paper I opened compares against a fixed-ratio pool on one node: MuxWise (ASPLOS '26) uses fixed 1:1 SGLang-PD at TP4 per instance [L651]; ConfluxServe sweeps P/D splits but on 4-8 H100s only 1:1 is feasible, and it runs one instance with no router [L652]; Nexus reports one vLLM-P/D comparison [L110]. None uses an adaptive xP+yD pool behind a router. [L651] [L652] [L110]
2. Adjacent work: Survives. Ratio adaptation exists for disaggregated pools (Dynamo Planner [L124], SGLang live role switching [L654]), and Moreh measures ratio sensitivity across 5 nodes [L653]. None puts an intra-GPU split on the other side of the comparison. [L124] [L654] [L653]
3. Combination: Survives. A new coupling appears only at pool scale: a router chooses between instances that have elastic internal SM splits and a pool whose ratio adapts between instances. The two control loops can work against each other. Argument only, no source.
4. Simplicity: Open. The simple baseline is a static xP+yD tuned offline per workload. Moreh shows the ratio choice changes throughput by only about 3% between 2P3D and 1P4D on 1K/8K [L653], so a tuned static pool may already close most of the gap. No published number pits it against SM splitting. Next action is the cheapest decisive test.
5. Scale: Open. At 8 GPUs a TP-matched pool has few feasible ratios; ConfluxServe ends at 1:1 [L652]. The card's own scale risk stands. The test needs 16+ GPUs, or TP=1 instances of a small model, so that 8 GPUs allow 1:7 through 7:1.
6. Oracle: Open. Published gaps against fixed 1:1 are large (1.3-1.6x goodput [L651]), but against a tuned pool the margin is unknown. Moreh's ratio sensitivity is single-digit percent [L653], close to the 10% threshold.
7. Correctness: Survives. The hard part is joint control and KV placement, not only data movement. Weak; argument only.
8. Feasibility: Open (resource blocker). It needs 8-16 H100 or A100. A lower-resource option is 8 GPUs with TP=1 instances of an 8B model, giving fine ratio granularity.
9. Relevance: Survives. Production gateways tune xP+yD ratios (llm-d guide, Dynamo Planner [L124]), and SGLang adds live role switching because operators rebalance ratios [L654].
10. Scoop: Narrows. SGLang now has live P/D role switching (#28403, June 2026) [L654], and the LMSYS PD-mux post names integration with PD-disaggregation as future work [L123]. Someone running SGLang may soon compare the two. Contribution: the comparison methodology and the crossover regime, not a system.

Queries: "intra-GPU prefill decode SM partitioning compared against disaggregated serving with tuned prefill/decode ratio, multi-node cluster, router"; "MuxWise ... baselines ... prefill decode ratio"; "when does prefill-decode disaggregation beat colocation ... cluster scale with trace replay"; "SGLang PD multiplexing green context with router multiple instances github issue roadmap 2026". Opened: MuxWise html, ConfluxServe abs+html, Moreh report, SGLang #21703. MLSys 2026 "Pragmatic exploration of PD disaggregation" PDF fetch timed out (arXiv version is L119).

Verdict: SURVIVES, MEASURE-FIRST. Simplicity, Scale and Oracle are Open. First, measure the best static xP+yD at TP=1 on 8 GPUs against PD-mux under BurstGPT replay.

## C5. RL post-training speedups measured as wall-clock time to target reward

1. Novelty: Kills. Several sources already measure wall-clock or GPU-hours to a fixed reward for sync vs async across staleness bounds. A Berkeley CS262a report sweeps max staleness 1-8 on 8 H100 with Qwen3-1.7B/4B and reports time to reward (up to 2.59x) [L655]. PACE matches sync accuracy with 47.1% less GPU time [L656]. VCPO reports GPU-hours to matched accuracy [L657]. Async RLHF reports about 70% faster at matched accuracy [L658]. [L655] [L656] [L657] [L658]
2. Adjacent work: Kills. Pollux's goodput is this template [L302], and the RL papers above already apply it.
3. Combination: Narrows. Staleness × replica count is the only axis not covered. L655 fixes 4 train/4 gen GPUs and varies concurrency instead. The remaining question is whether the time-to-reward advantage changes with rollout replica count at fixed staleness.
4. Simplicity: Narrows. VCPO finds async "already achieves its full speedups at <10-steps off-policy" [L657]. A simple bounded-staleness setting (k≈2-8) gets most of the benefit.
5. Scale: Open. All sources use 1 node, 1.5B-8B. Multi-node results are not in what I opened.
6. Oracle: Survives. Reported gains of 1.4-2.6x exceed the 20% threshold [L655] [L657].
7. Correctness: Survives (not the crux). This is a measurement question.
8. Feasibility: Open (resource blocker, 200+ GPU-hours with seeds).
9. Relevance: Survives. Async RL is in active use [L310] [L312].
10. Scoop: Kills under Novelty already; more 2026 staleness-control papers (PACE, D-ARL [L659]) keep appearing.

Queries: "asynchronous RL for LLM reasoning wall-clock time to reach target accuracy versus synchronous training, staleness ablation, number of rollout GPUs". Opened: Berkeley report PDF (pages 1-6), PACE abs, VCPO README, D-ARL PMLR page, Async RLHF html.

Verdict: KILL. Published work already fills the metric gap. The only remaining piece (replica-count scaling of time-to-reward) is thin, and two attacks Narrow. Do not rewrite unless a multi-node angle appears.

## C6. Pipeline bubble filling on modern hardware and schedules

1. Novelty: Survives (narrowly). PipeFill is V100 with a simulated interleaved schedule [L660]. FreeRide uses 4 GPUs [L321], and Thunder uses 4 A100 [L664]. No real-Hopper filling under interleaved or ZB schedules appears in my search. BubbleTea fills EP bubbles in serving, which is a different problem [L322].
2. Adjacent work: Narrows. Thunder fills PP bubbles with inference and finds the PP case "relatively marginal" [L664]. Generic opportunistic colocation already exists.
3. Combination: Survives. Interleaved and ZB schedules fragment bubbles into short non-contiguous gaps, a constraint PipeFill does not fill [L304] [L660]. Real, but it points toward smaller gains.
4. Simplicity: Narrows. The simple baseline is to switch the schedule (ZB-V or ZB-2p), which removes most bubbles: ZB-2p reaches 0.1-4.3% at PP=8 [L661]. torchtitan ships interleaved ZB [L663].
5. Scale: Narrows. Large bubbles appear only at low microbatch count (strong scaling across thousands of GPUs) [L660], or with heterogeneous hybrid models (53.8% max bubble on 4 H800 under 1F1B [L662]). Neither is reachable on one node with a dense model.
6. Oracle: Kills (for the stated RQ). At PP=8 with interleaved 1F1B the bubble is 3.2-10.6% of time (m=24-64, profiled A100) [L661]. PipeFill fills only about 68% of a bubble before main-job overhead exceeds 2%, and interleaving recovers 10-30% less [L660]. The ceiling is about 0.68 × 10.6% ≈ 7% at best, below the 10% threshold.
7. Correctness: Survives. Memory and timing isolation are hard, but PipeFill solves them.
8. Feasibility: Open (resource blocker); the meaningful regime needs many nodes.
9. Relevance: Narrows. Production uses interleaved or ZB schedules [L663], which shrink the target.
10. Scoop: Survives. Megatron and torchtitan issues show schedule work, not bubble filling [L663].

Queries: "filling pipeline parallel bubbles with other work on H100 GPUs, interleaved 1F1B or zero bubble schedule, measured bubble durations"; "measured pipeline bubble ratio on H100 cluster with interleaved 1F1B and zero bubble ZB-V schedule"; "co-locating inference or fine-tuning jobs in training pipeline bubbles 2025 2026 ... H100 or H800"; "pipeline bubble filling torchtitan Megatron-LM github issue". Opened: PipeFill MLSys PDF (text extracted), ZB html and abs, OctoPipe html, torchtitan #773, Thunder html.

Verdict: KILL for PP=8 dense training under modern schedules (Oracle). A possible NARROW to "bubble filling for heterogeneous or hybrid models where OctoPipe-style scheduling leaves large bubbles" would be a new card. It is weak because OctoPipe already attacks those bubbles directly.

## C7. What GPU utilization counters say under tensor-parallel decode

1. Novelty: Narrows. Mannepalli already answers the GPU_UTIL half. Mannepalli measures GPU_UTIL saturating (88.6% to 99.2%) while the queue grows from 0 to 86, and argues for queue and KV signals, but only at TP=1 on 2 A100. It explicitly did not evaluate SM_ACTIVE or DRAM_ACTIVE [L665]. The Hopper dissection is TP=1 [L412]. Remaining: profiling counters (SM_ACTIVE, PIPE_TENSOR_ACTIVE, DRAM_ACTIVE) vs step time at TP=2/4.
2. Adjacent work: Narrows. DCGM docs already say SM activity "does not necessarily mean a warp is actively computing" and advise correlating with throughput [L419]. NVIDIA documents the counter semantics.
3. Combination: Survives. TP adds all-reduce time that counts as SM-active (NCCL kernels) but not tensor-active. That coupling is specific to TP and not measured in what I opened. [L417]
4. Simplicity: Kills (autoscaler framing). AWS EKS, llm-d and Mannepalli all say to autoscale on queue depth, KV occupancy or TTFT, not GPU counters [L666] [L667] [L665]. The simple baseline is the documented default, so "counter-driven autoscaler misallocates" fights a configuration that guidance already rejects.
5. Scale: Survives. The effect should grow with TP degree [L417].
6. Oracle: Open. Unknown whether profiling counters misrank load at TP≥2. An offline screen on LLM-PowerTrace H100/H200 TP2/4 runs could bound it at no compute cost [L668].
7. Correctness: Survives (measurement).
8. Feasibility: Survives for the offline screen. LLM-PowerTrace records SM, tensor-core and DRAM activity plus NVLink at 100 ms on H100/H200 at TP 1/2/4, with BurstGPT replay on H200 and request timelines [L668]. Caveats: no counters in the concurrency sweep, and per-step times are not confirmed (per-request only).
9. Relevance: Kills (autoscaler framing). Production stacks (llm-d, EKS) do not scale on GPU counters [L666] [L667]. Counters remain relevant for fleet-efficiency dashboards and chargeback, which is a weaker motive.
10. Scoop: Survives. I found no vLLM, Dynamo or llm-d work on profiling counters under TP.

Queries: "autoscaling LLM inference on GPU utilization metric DCGM_FI_DEV_GPU_UTIL is misleading, KEDA HPA ..."; "DCGM SM_ACTIVE tensor pipe activity versus throughput under tensor parallelism LLM inference ...". Opened: Mannepalli JAIGS, AWS EKS docs, llm-d autoscaling docs, LLM-PowerTrace html (first 100K chars, plus targeted questions). GKE best-practices page redirected and was not read.

Verdict: KILL the autoscaler question. NARROW to "Do DCGM profiling counters (SM_ACTIVE, PIPE_TENSOR_ACTIVE, DRAM_ACTIVE) track decode step time at TP=2/4, or does NCCL time inflate them?" This is a characterization question with weak relevance. The next action is a zero-compute check: download the LLM-PowerTrace H100/H200 TP sweep and test whether the counter fields and per-request timings exist.
