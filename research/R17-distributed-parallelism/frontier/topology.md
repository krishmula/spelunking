# Topology and co-design slice (R17 frontier)

Records: 16 full and 34 screen in [topology.jsonl](/Users/krishna/dev/spelunking/research/R17-distributed-parallelism/frontier/topology.jsonl). Keys in parentheses are arXiv ids. Most 2026 sources are single-system preprints and several are simulations; I flag which.

## 1. Taxonomy

**Problem A: decode all-to-all and all-reduce are small and latency-bound.** Families:
- *Bigger flat scale-up domains*: NVL72/576, CloudMatrix384 (2506.12708, 2508.02520), TPU pods (2608.00897). Assumes any-to-any bandwidth. Mature in production, but 2607.06202 measures a 3-tier latency hierarchy inside CM384.
- *Cheaper switchless topologies*: 3D torus, full-mesh, UB-Mesh (2503.20377, training only), modeled for MoE decode in 2605.00254. Emerging, no measured inference deployment found.
- *Optical/photonic fabrics*: OCS for decode (2611.05104), photonic prefill (2609.01821), Opus (2602.12521, training). All modeled or emulated.
- *Software on commodity fabric*: AFD on rail-optimized RoCE (2507.19427), PCIe-aware AlltoAllv (2609.34340), topology-aware placement (2508.09229). Emerging, measured.

**Problem B: capacity (KV, weights) outgrows HBM.** Families: peer-GPU pooling in a scale-up domain (2612.35240, DWDP 2604.01621), CXL pools (TraCT 2512.18194, Beluga 2511.20172, SAC 2606.19746, photonic-CXL 2607.27187), PIM/PNM (2502.07578, 2511.00321), wafer SRAM (WaferLLM 2502.04563, MeshRT 2611.08508, Ouroboros 2603.02737). CXL is real hardware but small-scale. PIM is mostly simulation.

**Problem C: traffic classes share links** (collectives, KV transfer, weight load). Families: separate planes (CM384 puts KV on RDMA, 2506.12708), deadline-aware chunking (2612.35240), hardware wishes for traffic classes (2505.09343). Neglected: almost no measured tail-latency study.

**Co-design in the model:** node-limited routing and MLA (2505.09343), MFA plus AFD (2507.19427), activation compression for EP (2611.22215, screen).

**Abandoned or fading:** pure TP over slow links. 2612.03838 measures TP below PP on TB4/GigE; 2609.37828 simulates TP16EP2 at 3.7 to 4.4x the time of TP2EP16 on PCIe.

## 2. Answers with numbers

**When does scale-up bandwidth stop mattering?** Modeled evidence says it saturates early at decode batch sizes.
- On 64 H100-class XPUs with DeepSeek-V3, 150 GB/s links with dual-batch overlap nearly match 450 GB/s above 60 ms TPOT; at TPOT 20 ms or less with 512 context the two are nearly identical; cutting links to the sweet spot raises throughput per cost 6 to 27% (2605.00254). At TPOT 15 ms, scale-up still wins.
- At batch 1 to 16 and up to 5M context, decode is latency-bound; the OCS saving falls from 34% to 7% of step time as attention grows from 0.53 to 8.3 ms (2611.05104).
- Measured on CM384, microbatch overlap gains only 5.8 to 9.4%, versus 35% cited for H100 RDMA, because dispatch/combine stalls are already small (2506.12708).
- Prefill is the opposite: 2.1 to 5.8x modeled gains from 4x bandwidth, but a serving simulation shrinks that to p99 TTFT minus 12 to 20% and 1 to 4% throughput because decode saturates (2609.01821).
- Author arithmetic only: 50 to 900 GB/s moves the EP bound from 14.76 ms to 0.82 ms TPOT, flagged as theoretical (2505.09343).

**Tightly connected GPUs only vs Ethernet/PCIe.**
- NVL72/GB200/GB300 only: DWDP (2604.01621), StarInfer (2612.35240). UB/CM384 only: 2506.12708, 2607.06202, 2612.31925, 2612.05370. Analytical only: TopKV (2607.28633).
- Ethernet/PCIe measured: AFD on rail-optimized RoCE with 32 Hopper GPUs (2507.19427); AlltoAllv on RTX 5080/5090/L20 up to 256 GPUs (2609.34340); two A6000 plus 100G NIC (2512.18194); 7 Mac minis on TB4/GigE (2612.03838).
- Simulated PCIe/RoCE: 2609.37828.

**How accurately do planners model topology?** Alpha-beta fits are decent on Clos/NVLink: 7.97 to 10.82% mean error on NCCL, under 9.6% and 7.5% end-to-end vs two real systems (2605.00254). ASTRA-sim was within 4.9% on one 2 GB all-to-all (2609.37828). The weak spots I found are non-flat structure: CM384's 218/929/2,500 ns distance classes break DeepEP-like uniform scheduling (2607.06202), and placement ILPs set intra-server distance to zero (2508.09229). I did not find a validation of a planner's TP/EP ranking on a PCIe-switch cluster.

**What does contention do to tail latency?**
- Fixed 256 MiB chunks give 2.3 to 4.1x higher p99 all-reduce than deadline-aware chunking; TMA copies slow concurrent all-reduce up to 1.5x; a copy engine queues KV behind weights (2612.35240).
- Naive remote-weight pulls serialize at the source copy engine (2604.01621).
- DeepSeek states KV loads can saturate PCIe and cause EP latency spikes, no measurement (2505.09343).
- Simulated DCQCN is 23.8 to 35.7% slower than HPCC on a single switch with synthetic bursts (2609.37828).
- CXL pooling cut p99 TTFT up to 6.2x, mostly from prefix reuse on a lightly loaded two-node setup (2512.18194).
- UBEP reduces p99 TPOT up to 11.1% by removing barriers and distance-agnostic scheduling (2607.06202).

## 3. Contradictions

1. **Overprovisioned vs transformative bandwidth.** 2605.00254 says 450 GB/s is past the cost sweet spot; 2505.09343 and 2609.01821 show large bandwidth gains. Setup differences: SLO regime (40 ms or more with DBO and speculation vs strict 15 ms), batch size, decode vs bulk prefill, and 2505.09343 being a bound with no latency term.
2. **Flat fabric.** 2506.12708 reports under 3% bandwidth loss and under 1 us extra latency across the supernode; 2607.06202 measures 4.3x and 11.5x latency for one- and two-hop access. Both are Huawei; sample sizes and what 'latency' means (switch hop vs memory access) differ.
3. **Wafer-scale speedup.** WaferLLM claims 10 to 20x over A100 clusters (2502.04563); MeshRT on WSE-3 gets 4.5 to 7.0x lower latency than a single H200 instance, and 0.58x throughput on one model under ideal GPU scaling (2611.08508). Baseline generation, per-request vs power-matched comparison and projections explain most of the gap.
4. **CXL vs RDMA.** Beluga's 89.6% TTFT cut vs Mooncake is a cache-hit case; the cache-populate case gives 12.4% (2511.20172). TraCT without caching only matches RDMA throughput (2512.18194). Capacity and transport are confounded.
5. **Congestion control.** AFD runs with PFC only and no congestion control and reports jitter still being reduced (2507.19427); simulation prefers HPCC to DCQCN (2609.37828). Different fabrics and objectives.

## 4. Gap leads

1. **Mixed-traffic tail.** Does concurrent KV, weight or cold-start traffic inflate p99 EP all-to-all on NVLink, PCIe and RoCE nodes, and how much does traffic-class separation recover? Evidence: 2612.35240, 2505.09343, 2506.12708, 2608.08482. Class H/L. Matters because the field cites contention but measures only microbenchmarks. Closest: 2612.35240 (all-reduce p99 only, NVLink). Killed if p99 inflation stays under about 5% at realistic overlap.
2. **Same technique at 1/8 the bandwidth.** DWDP-style weight prefetch and cross-replica KV pooling on PCIe or RoCE racks. Evidence: 2604.01621, 2612.35240, 2609.34340. Class F/C. Closest: none found using these two ideas on PCIe/Ethernet (searched 'PCIe tensor parallelism', 'Ethernet expert parallelism'). Killed if gains survive at 50 GB/s.
3. **Measured scale-up knee.** Throttle NVLink lanes or compare NVLink vs PCIe on the same GPUs across batch, context and TPOT to test the modeled knee. Evidence: 2605.00254, 2611.05104, 2506.12708. Class B/H. Killed if measured knee is within about 15% of the model.
4. **Planner ranking on PCIe topologies.** Do alpha-beta planners pick the same TP/EP split as real runs when GPUs share PCIe switches and NICs? Evidence: 2609.37828, 2609.34340, 2605.00254. Class H/C. Killed if ranks agree on three topologies.
5. **Non-uniform superpods.** Expert placement and EP scheduling with measured per-distance latency, not hop count or traffic. Evidence: 2607.06202, 2508.09229. Class I/D. Closest: UBEP (scheduling, not placement). Killed if placement adds under 3% TPOT beyond load balancing.
6. **Transport vs capacity in CXL KV pools.** Equal-capacity RDMA vs CXL comparison with 400G NICs and 70B models. Evidence: 2512.18194, 2511.20172. Class H/E. Killed if CXL's edge vanishes at equal capacity.
7. **Prefill fabric gains vs serving.** Joint sizing of prefill bandwidth and decode capacity. Evidence: 2609.01821, 2604.01621. Class D. Killed if serving gain tracks the bulk multiplier.
8. **Wafer/SRAM power-matched measurement.** A measured multi-GPU baseline against multi-wafer. Evidence: 2611.08508, 2502.04563. Class K/H. Killed if the GPU cluster wins at equal power.
9. **Is node-limited routing still worth the quality cost on 72-GPU domains?** Evidence: 2505.09343, 2604.01621. Class C/I. Killed if EP quality is unchanged by routing limits at that scale.

## 5. Coverage

About 30 arXiv queries (more than the suggested 15, because three batches stalled and were re-run): NVL72, superpod, CloudMatrix, scale-up interconnect, photonic, UB-Mesh, wafer-scale, CXL, rail-optimized, network contention, topology-aware, PCIe tensor parallelism, SRAM multi-chip, PIM, Ethernet expert parallelism, OCS, Cerebras, scale-up/scale-out, DeepSeek co-design, MI300X, TPU ICI, Groq/LPU, plus two web searches (PCIe vs NVLink blogs, Groq). New hits stopped appearing for NVL72/superpod/CXL/photonic. Terms with thin or no returns: 'in-network' (hyphen query matched noise, so in-network computing is **not covered**), TPU ICI, MI300X. SambaNova and d-Matrix were not queried by name. Not opened: Splitwise, Mooncake, MegaScale-Infer, Vidur and planner papers (other slices); production blogs on NVL72 beyond NVIDIA's Groq 3 LPX post (marketing-level, screen only). The PCIe vs NVLink blog results were not fetched and are not used as evidence. All fetched pages opened.
