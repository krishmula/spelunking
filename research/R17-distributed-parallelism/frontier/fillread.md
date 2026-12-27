# fillread: do the flagged-but-unopened sources answer our questions?

Questions: Q1 loss from adding GPUs split into communication, host CPU, slowest-rank wait, idle, matmul efficiency on one system. Q2 KV memory benefit separated from compute and bandwidth on real hardware. Q3 measured break-even for switching parallelism under a real trace. Q4 predictor ranks layouts correctly on unseen hardware or topology. Q5 where token-balanced expert placement hurts decode. Q6 in-flight loss and recovery time when an EP rank dies. 24 sources read in full text (24 `full` records). None answers a question completely.

**2608.13499 OpScale.** Q1 partly: operator transfer overhead up to 20% of compute (p19, Takeaway 9), no CPU, straggler or idle split. Q3 partly: online TP resharding costs 11x replica scaling, P99 1.15 s (p13), but no trace break-even. Q2, Q4, Q5, Q6 not addressed.

**2610.40305 Rimuru.** Q2 partly: on 1 to 8 consumer GPUs, a too-large expert cache starves KV capacity and throughput collapses; about ten more offloaded experts gives the peak (p11-12, Fig 10, 13). It trades two memory uses at fixed GPU count, not capacity vs compute vs bandwidth. Others not addressed.

**2509.16495 Shift Parallelism.** Q3 partly: per-iteration TP/SP switch by a fixed token threshold (p6) on Azure Code and Mooncake traces, 8xH200 (p9-10): median TTFT 148 ms vs 1,355 (DP) and 3,930 (TP). No threshold sweep, switch cost or break-even. Q2 touches: SP "enlarges KV cache" (p5), not separated. MoE only partly (p12). Q1, Q4, Q5, Q6 not addressed.

**2507.11830 Arctic Inference.** Same claims as Shift Parallelism in vendor form (p2, p7). Does not address any question beyond Q3 in summary.

**2612.26616 TriShard.** Q2 partly: CP adds compute but replicates KV, so logical capacity does not grow (p1-2); capacity 338.7K to 2.26M tokens by sharding (p5-6). Fig 1c gives a compute-only control by weight sharing (p4). No capped-pool control. Q1 partly: kernel replay speedups (Fig 1b) and gather at 10-18% of layer compute up to 128K, 60-70% at 256K-512K untested (p30). Others not addressed.

**2612.16928 Dual-Column TP.** Q5 does not address: routing was approximately uniform, busiest GPU +4.4% (p12). Balance is structural (p8). Decode step -8.1% mean vs EP at 8 Blackwell (p9). Q1 touches only per-kernel overlap (Fig 4).

**2609.37828 Topology study.** Q1 partly, simulation only: exposed communication 89.9-95.8% of completion (p1). Q4 partly: ASTRA-sim within 4.9% on one 2-GB all-to-all (p14), no layout ranking check on hardware. Authors say expert imbalance, skew, KV are not modelled (p33), so Q5 not addressed.

**2611.29104 When Does Decomposition Help.** Real 4xA100-40GB, Qwen3-8B, 150 conditions. Replicas beat TP4 and static TP2+TP2 split; PP4 cuts 32K TTFT 58-59% (p1, p4-5). Q2 partly only as replicas vs TP (model fits one GPU). Q1 not split (only queue and GPU use). Others not addressed.

**2608.15943 KV-Pipe.** Training PP study on Ascend (3.1-9.2% MFU, p7); inference is a decode-throughput case study (p6-7, Table 13). Does not address Q1-Q6.

**2601.01310 Tarragon.** Q6 partly, best match: SIGINT of one worker on 16 H200 (Mixtral-8x7B, 50 RPS) stalls a restart-all baseline about 64 s vs 0.4 s (AW) and 0.3 s (EW) (p10, Fig 9). It is attention/expert disaggregated, not colocated EP, and gives no count of lost in-flight requests. No multi-fault test. Others not addressed.

**2610.00671 MegaFlux.** Q5 partly: captured skew makes fixed placement 7.3-41.0% slower than an equal-token route at 8K-16K tokens per rank (p4, Fig 1); replication regresses to 0.91x on small skewed backward runs (p7). Smallest size 1K tokens per rank, no decode. Single NVLink domain (p9). Q1 touches: pipelining hides 56-76% of replica transfer.

**2610.03203 AFORE.** Q5 partly, decode metric: skew cuts throughput 20.1% under AFD vs 11.9% monolithic (p2); imbalance 1.42x to 1.10x gives only +7.1% throughput and -3.0% ITL until migration is overlapped (p6), so exposed migration cost offsets balance. 16 A100, one model, EP8. No small-batch crossover. Others not addressed.

**2604.01621 DWDP.** Q1 partly, best measured split: context-phase DEP4 on GB200 shows synchronization 161.85 us (12.26%), all-to-all 126.74 us, attention, GEMMs and others in a 1319.85 us iteration (p5, Table 1); sync 12% at 20% length CV (p2). No host CPU, no decode, no scaling curve over GPU count. Q5 touches: expert skew named as imbalance source (p1). Others not addressed.

**2610.21500 Remote KV tiers.** Q3 does not address parallelism, but gives a measured break-even for a cache tier: B* = s*R = 2.53 GB/s, hit 0.88 s vs 0.31 s recompute, 124x p99 gain on production replay, single runs (p1, p10). Q2 not addressed.

**2605.18815 DynaTrain.** Q3 partly, training only: reconfiguration 109.9-143.0x faster than checkpoint restart, 70B under 2 s at 128 A800 (p13). No break-even, no trace of benefit. Others not addressed.

**2410.00531 TPI-LLM.** Q1 partly: 4 laptops, 178 Mbps: communication 2% in pipeline with idle bubbles, 70% in TP (p2); link latency not bandwidth (p1, p8). Edge CPUs, batch one. Others not addressed.

**2612.08359 Canonifier.** Does not address Q1-Q6. Relevant fact: batching, prefix caching and TP change summation order, divergence after 46-169 tokens (p3).

**2404.09526 LoongServe.** Q3 partly: per-iteration elastic SP degree vs static TP=8, TP2xSP4, 4xTP2, P90 goodput 2.33x, 1.98x, 1.53x (p12, Fig 12). Switch cost designed near zero, so no break-even. Q4 partly: latency model under 10% deviation (p13, Fig 15), same A800 hardware as fitted. Q2 touches: unified KV pool. Others not addressed.

**2503.08415 TokenSim.** Q4 partly: under 1% error vs vLLM/DistServe on A100, bandwidth measured and fed in (p4-5, p9); no unseen hardware. Q2 partly, simulated: prefill GPU insensitive to 1/4x-4x capacity and 1/8x-4x bandwidth, sensitive to compute (p8, Fig 15). Not real hardware. Others not addressed.

**2502.07903 HexGen-2.** Q4 does not address: no cost-model accuracy study found (searched simulator, error, deviation); end-to-end gains on five RunPod heterogeneous setups, up to 2.0x at equal $/h (p1, p7). Others not addressed.

**Unity (OSDI 2022).** Q4 does not address: cost model only on Summit V100; "we have not noticed any issues caused by inaccuracies" (§5). Training only. Others not addressed.

**2605.00831 GhostServe.** Q6 partly, TP not EP: erasure-coded KV parity, recovery 2.1x faster, EITR above 90% at 5-15% failure rate, 8xH200 (p9-10). Fault is simulated by flushing memory and hanging peers; failed GPU assumed to rejoin; NCCL re-establishment excluded (p7-8). No in-flight loss count.

**2606.23521 Concordia.** Q6 partly, mechanism only: detect in 10 ms, bypass at 300 ms, about 1.5 s recovery on two GPUs, Qwen3-0.6B (p8, p1). No EP, no trace, no in-flight count.

**SimAI (NSDI 2025).** Q4 partly, training: collective deviation 3.9% (A100) and 2.3% (H100), kernel totals 0.5-3.1% when measured on target GPU, 13-15% when predicted from A100 (p9). Simulated and real topologies identical (p9); no layout-ranking test. Q6 not addressed; fault simulation is future work (p13).

## What this changes

- Q1: only DWDP (2604.01621) and TPI-LLM measure a split on real hardware, and neither covers decode on GPUs with host CPU time.
- Q2: no source caps the KV pool on fixed GPUs; Rimuru and TriShard are the nearest.
- Q3: Shift Parallelism and LoongServe show wins under real traces; no one prices the switch as a break-even.
- Q4: no ranking accuracy on unseen hardware found; SimAI and TokenSim validate on the hardware they were fitted to.
- Q5: no result at decode batch sizes; MegaFlux and AFORE are closest.
- Q6: Tarragon is the only real failover on EP-style hardware; no in-flight loss count anywhere.
