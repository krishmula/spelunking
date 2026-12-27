# Hardware-gap slice (fillhw): in-network, non-NVIDIA, non-NVLink

Records: 11 full and 15 screen in [fillhw.jsonl](/Users/krishna/dev/spelunking/research/R17-distributed-parallelism/frontier/fillhw.jsonl). Keys in parentheses are arXiv ids. Most hardware-specific parallelism results come from vendor-affiliated authors on one node. Topology-slice sources are not repeated.

## 1. Taxonomy

**A. In-network computing.** Switch-side multicast and reduction (NVLink SHARP/NVLS). Only one inference paper found: ISER-MoE replicates hot experts with NVLS multicast in prefill (2611.09008). Assumption: one NVLink domain, fixed multicast groups. Tradeoff: end-to-end gain is small (1.4 to 1.9% output throughput on a GB300 NVL72 rack). Emerging. Programmable-switch (P4) or Ethernet in-network reduction for LLM inference: no results found.

**B. Chiplet and partitioned GPUs (AMD).** The package is itself a topology: MI300X xGMI is about 50 GB/s per link, 1% of HBM bandwidth (2612.39729), and on-package links are 10x faster than inter-die (2611.15951). Families: partition-aware TP kernels (Starscream), transport and placement for KV movement (2612.39729). Emerging, kernel-level or single-node.

**C. Dataflow, wafer and SRAM chips (SambaNova, Cerebras, Groq, Tenstorrent).** Assumption: layer fusion and chip-to-chip P2P make allreduce a dataflow operator (2410.23668). Tradeoff: software maturity (2604.10852). Mature only in vendor clouds.

**D. TPU slices.** ICI 2D torus, 8-chip slices for inference, Pathways for multi-host (Google v6e docs). Measured LLM evidence is thin: one 31B dense study (2605.25645).

**E. PCIe-only and consumer GPUs.** Families: host-hub routing (2610.09424), heterogeneous modality-level splits that avoid KV transfer (2603.12707), multi-instance instead of sharding (2607.11368). Emerging, measured.

**F. Heterogeneous and mixed-vendor.** GPU+FPGA/Trainium disaggregation (2612.15731), mixed-vendor collectives (2605.31000, training only), simulators (2511.07229). Early.

**Neglected:** measured MI350/Helios scale-up fabrics, Trainium multi-chip TP, d-Matrix, FPGA clusters for inference, Ethernet-based in-network reduction.

## 2. Answers with numbers

**Which parallelism results change on non-NVLink hardware?**
- *EP all-to-all:* on 8x RTX 5090 over PCIe with no P2P, communication is 81.6% of execution time and latency is up to 1.97x that of 8x A800 NVLink; host-hub routing gives up to 1.46x over SGLang's NCCL all-to-all and reaches 85 to 90% of the best A800 (DeepEP) throughput (2610.09424).
- *TP:* a PCIe-only 8x RTX PRO 6000 server spends half its decode step in collectives at TP8, and one chip loses to one GPU but 8 chips of an Ethernet-linked pool reach 1.54x tokens per dollar (2611.02975). With the same chips and TCP-class links, throughput falls 23.5 to 67.4% and every cost win disappears.
- *Mixed link:* 4x A5000 as two NVLink pairs, 4-way TP does not come near 2x; about 80% of the per-token shortfall is shard coordination, and an NVLink vs PCIe control on the same cards showed similar realized bandwidth at decode payloads (2607.11368). For the 70B-class model, two paired instances beat 4-way sharding on every workload.
- *Vendor view:* NVIDIA says NVSwitch gives up to 1.5x throughput over 128 GB/s point-to-point links for Llama 3.1 70B at TP2 (vendor blog, screen). No neutral same-GPU NVLink-vs-PCIe TP sweep found.
- *Kernel-level on chiplets:* Starscream gets up to 4x decode attention and 1.43x fused GEMM vs chiplet-oblivious sharding, and naive 64-way partitioned TP does worse than unpartitioned and runs out of memory from KV replication (2611.15951). Kernels only.

**Is decode bandwidth-bound or latency-bound on the fast fabric?** Measured on 8x A100 NVLink: decode all-reduce saturates near 150 GB/s of 600 GB/s (25%), prefill near 250 GB/s (2610.05305). Simulated on MI325x: P2P at one fifth of link speed adds under 0.5% to TTFT in PP8, and doubling TP8 link speed cuts TTFT 34% (2603.05692).

**What is measured vs modeled?**
- Measured: 2610.09424, 2611.02975, 2612.39729, 2607.11368, 2610.05305, 2605.25645, 2410.23668, ISER-MoE hardware runs.
- Modeled or simulated: 2603.05692 (in-house simulator, 17.25% mean prefill error on 8-GPU MI325x TP8), ISER-MoE replay and peak-rate model, scale-out Pareto points in 2604.10852 (explicit optimistic and realistic variants).

**TPU and others.** On TPU v6e-8 (TP=8) vs 2xH100 (TP=2), the GPU is ahead by about 6% peak throughput up to 2048-token inputs; the TPU has 66% more throughput and TTFT 61 ms vs 1,443 ms at 4096 inputs (2605.25645). This compares 8 chips with 2 GPUs and fp8 vs bf16 KV, so it does not isolate ICI. Gemma 4 31B caps TP at 4 because it has 4 global KV heads. Dataflow: SN40L-16 reaches up to 3.7x over an 8xH100 TensorRT-LLM node at decode, but SN40L-8 has half the H100 node's HBM bandwidth and still gets up to 2x (2410.23668, vendor). Gaudi: better use of its matrix units on thin GEMMs than H100/H200 per device (2502.01070, screen), no multi-chip result.

## 3. Contradictions

1. **Does NVLink bandwidth matter?** 2610.09424 and NVIDIA's blog show large gaps (1.97x latency, 1.5x throughput); 2607.11368 finds similar realized bandwidth on NVLink and PCIe on the same A5000s and a coordination-bound shortfall; 2610.05305 finds decode uses 25% of NVLink. Setup differences: payload size (decode tokens vs batched EP dispatch), model size (8B vs MoE), EP all-to-all vs TP all-reduce, and NVLink bridge vs SXM.
2. **Pool beats single server (2611.02975) vs sharding does not scale (2607.11368).** Different regimes: 32 chips over Ethernet cores with overlapped collectives and capacity gain, vs 4 cards with NCCL.
3. **Dataflow decode speedups.** 2410.23668 gets 2x on half the bandwidth; 2604.10852 finds Pareto leaders change with batch, and Cerebras falls off at higher batch. Vendor stack maturity vs independent measurement.

## 4. Gap leads

1. **Same-GPU NVLink vs PCIe for TP and EP, decode and prefill, by payload.** Evidence: 2607.11368, 2610.09424, 2610.05305. Class H/E. Matters because the field cites either a 1.5x vendor figure or a null result. Closest: 2607.11368 (A5000 pairs, decode). Killed if throughput gap stays under about 10% across batch, context and model size on H100 PCIe vs SXM.
2. **In-switch multicast beyond MoE prefill: KV and weight broadcast in decode and disaggregated serving.** Evidence: 2611.09008 (only expert weights in prefill). Class F/G. Searched: 'in-switch', 'in-network aggregation LLM', 'programmable switch LLM' (no relevant arXiv hits). Killed if NVLS multicast gain over unicast stays under 2% outside prefill.
3. **Host-hub or multicast routing for EP on PCIe servers vs a tuned PCIe all-to-all.** Evidence: 2610.09424, topology slice's VarioPath (2609.34340, not read here). Class D. Killed if the gain over a tuned all-to-all is under 10%.
4. **Coordination-bound TP.** Does the 80% coordination share (2607.11368) hold on H100 or MI300X with CUDA/HIP graphs and fused all-reduce? Class H/L. Killed if shortfall under 20% with fused collectives.
5. **Chiplet-aware serving end to end.** Starscream is kernel-only, 2612.39729 is disaggregated serving on one node; no study combines TP partitioning with serving SLOs. Class D. Killed if end-to-end gain under 5%.
6. **TPU ICI vs NVLink at equal chip count and KV dtype.** Evidence: 2605.25645 (8 vs 2 devices, fp8 vs bf16). Class H. Searched: 'TPU inference sharding', 'TPU LLM serving' (no equal-chip study). Killed if the long-context gap closes when KV dtype and chip count are matched.
7. **TP degree capped by KV heads on 8-chip slices.** Evidence: 2605.25645. Class C. What do KV-head-limited models do on TPU v6e-8 (replicate KV, or use DP-attention)? Killed if replication costs under 5% throughput.
8. **Interconnect-dependence of pooled economical accelerators.** 2611.02975 emulates TCP only on its own chips; a real 400G RoCE GPU pool is untested. Class F. Killed if GPU pool keeps its cost per token over 400G RDMA.
9. **Mixed-vendor TP inference (HetCCL).** Evidence: 2605.31000 (training). Class J. Killed if mixed-vendor all-reduce overhead exceeds 30% at decode payloads.

## 5. Coverage

arXiv queries run (about 14 new, plus the logged hits): "in-network" inference, SHARP all-reduce, "programmable switch" LLM (0 results), ISER-MoE, TPU inference sharding, PCIe NVLink inference, Trainium inference, "in-switch", "in-network aggregation" LLM, MI300X TP, Gaudi TP (0), TPU LLM serving, SambaNova/d-Matrix/Tenstorrent, FPGA cluster LLM. Three web searches (NVLink vs PCIe, TPU ICI/JetStream/Pathways, Trainium). Hyphenated and short terms returned unrelated noise (SHARP, in-switch), so in-network coverage is weak.

**Not covered:** SHARP for NCCL on InfiniBand in inference, Pathways and JetStream papers (no arXiv paper found; only Google docs), MI350/MI355X scale-up and AMD Helios racks (only Starscream's MI355X kernel numbers), Trainium multi-chip TP (only single-chip NeuronMLP found), d-Matrix, Gaudi multi-chip TP, FPGA clusters. Not opened: SemiAnalysis Trainium2 pages (paywall risk), other web blog results for PCIe vs NVLink (used only as pointers, not evidence). One 3090 NVLink claim (50% for 2 GPUs, 10% for 4) came from a secondhand blog and is not used.
