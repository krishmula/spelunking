# R17 frontier: heterogeneous and constrained environments

Records: 18 full, 25 screen ([hetero.jsonl](/Users/krishna/dev/spelunking/research/R17-distributed-parallelism/frontier/hetero.jsonl)). Most hardware results are single-request decode on 2-24 nodes.

## 1. Taxonomy

Problems: the model fits no device; devices differ in speed and memory; links are slow; devices and load change.

- **Uneven layer pipelines** (Petals 2209.01188, EdgeShard 2405.14371, Helix 2406.01566, prima.cpp 2504.08791, Parallax 2509.26182). Assume profiled, stable speeds and small activations; cost is one hop per stage per token. Planners evolved from greedy block choice (Petals) to DP (EdgeShard), MILP and max-flow (Helix), ILP (prima.cpp), DP plus water-filling (Parallax). Mature.
- **Asymmetric TP inside PP groups** (HexGen 2311.11514): TP stays on fast links, slow links carry only activations. Mature in cloud, rare on the edge.
- **Cross-device tensor parallel** (TPI-LLM 2410.00531, exo/MLX on RDMA 2609.19169). Needs collectives in microseconds to ~1 ms. Emerging on Thunderbolt 5 RDMA, weak on Wi-Fi. distributed-llama accepts only 2^n nodes.
- **Phase and role assignment** (Cronus 2509.17357, HexGen-2 2502.07903, LLM-PQ 2403.01136): memory-rich GPU decodes, compute-rich GPU prefills. Evidence is datacenter GPUs on fast links only.
- **Offload inside the ring** (prima.cpp, LOIP 2512.21835, TPI-LLM): disk or host RAM is a third memory tier. Emerging, fast moving.
- **CPU+GPU co-execution on one box** (KTransformers page, Apto 2611.01859): split by measured speed; Apto steals work from a shared queue where KTransformers fixes the split.
- **Live reconfiguration and churn** (Petals, Parallax, PipeLive 2604.12171): mechanisms exist, measurements are thin (see 2.4). Neglected.
- **Models**: makespan bound 2610.21815, edge simulator LEDGE 2611.24085.
- **Declining**: memory-proportional layer splits (exo's rule; up to 31x slower than prima.cpp's ILP, 2504.08791); ring or tree all-reduce over Wi-Fi.

## 2. Answers with numbers

**2.1 Can unequal devices avoid running at the slowest pace?** In a pipeline, steady-state rate is 1/slowest-stage time; overlapped link delay adds a constant (2610.21815, theory preprint, no real pipeline run). So the split must equalize stage times.
- Uneven layers: prima.cpp's ILP gives 674 ms/token for 70B Q4K versus 20,848 ms for a memory-proportional split and 10,120 ms on the best single device (2504.08791).
- Fewer devices: 3 devices beat 6 (2504.08791). Removing a 1080 Ti node moved 156±7 to 146±5 ms because the node adds one Wi-Fi RTT per token. Parallax minimizes stage count (2509.26182).
- Not pooling is a valid answer. Helix equals separate per-type pipelines (+4% offline, +14% online) when each GPU type can hold LLaMA-30B (2406.01566). Cronus's maximum throughput is within 6% of a 3:1 weighted DP baseline (higher in 2 of 4 setups); its win is P99 TTFT -55% and P99 TBT -63% versus DP (2509.17357).
- Uneven tensor split: HexGen's 48/20/12 layers at TP 4/2/2 ran 2x and 19x faster than two symmetric layouts (2311.11514). I found no real-hardware measurement of head-proportional TP across unequal devices on slow links; LEDGE simulates 1:1.5:2:1.5 splits (2611.24085). STeP splits FFN channels between GPU and CPU on one box (2612.27245, screen).
- Phase and role: Cronus puts the first prompt chunk on an A10 and everything else on an A100 (2509.17357); HexGen-2 uses TP for prefill and hybrid parallelism for decode (2502.07903).

**2.2 How much of the gain is added memory?**
- Capacity-driven: EdgeShard's 70B runs only sharded (1.25 tok/s) while all baselines OOM (2405.14371). Helix beats separate pipelines 1.86x on 70B where one GPU type cannot hold a replica (2406.01566). Petals' 3 A100 give 1.71 steps/s versus a computed offload bound of 0.18 (2209.01188).
- Speed-driven, model already fits: two M4 Pro minis on TB5 RDMA gain 1.28-1.37x decode with TP, while pipeline over TCP drops to 0.80-0.84x (2609.19169). exo reports 21.1, 27.8, 32.5 tok/s on 1, 2, 4 Macs over RDMA and flat 14.8, 16.0, 14.6 for llama.cpp over TCP (exolabs FAQ, vendor).
- Mixed: KTransformers on 8 GPUs gives +26% at one request and +264% at 8 concurrent, attributed to holding more experts in VRAM (lmsys blog).
- Confounded: HexGen-2's 1.3x average is price-matched, not memory-matched (2502.07903). LLM-PQ's 2.88x includes lower precision (2403.01136), and on homogeneous 4xT4 FlexGen-int8 offload (10.21 tok/s) beat it (7.85).

**2.3 Where does each method stop helping?**
- Pipeline: insensitive to bandwidth above ~50 Mbps; RTT 100 to 200 ms raises TPOT 68% (2504.08791). Petals: 100 ms RTT cuts 3-server inference 1.66 to 1.23 steps/s, 12 servers 1.24 to 0.57 (2209.01188).
- Source-to-cloud link at 1 Mbps: EdgeShard's best plan is local; gains appear at 10 Mbps (2405.14371).
- TP: dllama measured ~150 ms per all-reduce on Wi-Fi, 24 s/token at 70B (2504.08791). LOIP's pipeline beats TP baselines 2.2-20.9x at 100-200 Mbps (2512.21835). LEDGE (simulated) flips from TP4 at 1 Gbps/0.05 ms to PP2 at 10 Mbps/2 ms, 26.4x lower latency; over a shared switch uplink 8 workers take 30.9 s and 64 take 61.1 s (2611.24085).
- Thunderbolt 4 multi-hop forwarding falls from 11.01 Gbps to 424-186 Mbps, below GigE; naive TP x PP then runs 2.03 versus 3.14 tok/s for PP (2612.03838).
- EP: DBRX over 10 GbE has expert compute about equal to communication, a few ms per layer (2506.23635). On TB4/GigE, EP decode moves 91.8x PP's bytes (2612.03838).

**2.4 Changing load and membership?**
- Petals: periodic rebalancing, client replay after failure, no churn throughput reported (2209.01188). Parallax: join, leave, rebalance rules; evaluation reports only scheduler time (0.10 to 8.55 ms for 4 to 256 GPUs) (2509.26182).
- prima.cpp re-runs its ILP when the queue is empty; co-running apps raise TPOT 5-18%, a 3D game 66% (2504.08791).
- Measured adaptation: LOIP under random 50-250 Mbps switching stays 1.7-21.3x ahead (2512.21835). Apto keeps CPU/GPU balance 0.79-0.89 under CPU contention while HybriMoE falls from 0.80 to 0.48 (2611.01859). PipeLive moves layers live in ~10 ms, best split shifting 36/44 to 52/28 with workload, but its switch points come from offline profiling (2604.12171).
- HexGen credits a static plan for beating Petals' elastic swarm 3.5x (2311.11514).

## 3. Contradictions

1. **TP versus PP at the edge.** TPI-LLM finds TP beats layer-wise MP (2410.00531); prima.cpp, LOIP and LEDGE find PP wins (2504.08791, 2512.21835, 2611.24085); SiliconBench finds TP wins on RDMA (2609.19169). Likely cause: per-collective latency (1 ms emulated, ~150 ms measured Wi-Fi, microseconds RDMA) and per-token compute (seconds for FP32 CPU, milliseconds on GPU).
2. **Static versus dynamic.** HexGen's static plan beats Petals (2311.11514); PipeLive gains 3.5-14.7% on mean latency from an offline oracle (2604.12171); Parallax claims dynamic placement beats HexGen (2509.26182). Different baselines and no common churn trace.
3. **More devices.** prima.cpp removes devices (2504.08791); EdgeShard, MiniMesh and Mac Studio EP need more devices for capacity (2405.14371, 2612.03838, 2506.23635).
4. **Speculative decoding.** It more than doubles multi-node PP on M4 minis (2612.03838) yet lowers single-machine Apple throughput (2610.31479).

## 4. Gap leads

1. **Churn cost.** What throughput and recovery time follow a node leaving mid-decode in a heterogeneous pipeline? Keys 2509.26182, 2209.01188, 2604.12171, 2601.22438. Class A. Closest: KevlarFlow and LUMEN (homogeneous clusters). Killed if a churn trace shows under 5% loss.
2. **Capacity versus speed control.** Same fitting model, N devices over Wi-Fi, 10 GbE and RDMA with TP, PP, ring. Keys 2609.19169, exolabs FAQ, 2504.08791. Class H. Closest: SiliconBench (two nodes). Killed if the curve already exists beyond 2 nodes.
3. **TP/PP crossover.** Where does it sit in (collective latency, step time)? Keys 2410.00531, 2504.08791, 2611.24085. Class E. Closest: LEDGE (simulated, 4 environments). Killed if the crossover follows the makespan formula's slack rule.
4. **Real uneven tensor split.** Head-proportional TP over unequal devices. Keys 2311.11514, 2611.24085, distributed-llama README. Class C. Closest: Galaxy (abstract only). Killed if TP gain under 10% versus layer split.
5. **Online split controller.** Combine PipeLive's live moves with Halda or Apto-style adaptation under co-tenant load. Keys 2604.12171, 2504.08791, 2611.01859. Class D. Killed if oracle gain stays 3-15%.
6. **Memory-matched price comparisons.** Keys 2502.07903, 2311.11514. Class H. Killed if equal-memory controls keep the 1.3x.
7. **Speculation as RTT amortizer.** Verified tokens per round versus hops at 100 ms RTT. Keys 2612.03838, 2504.08791, 2610.31479. Class D. Closest: Jupiter (screen). Killed if verification compute dominates on weak nodes.
8. **Numerics across topologies.** MiniMesh reports greedy outputs match across topologies on only 21/40 public prompts (2612.03838). Class H. Closest: Canonifier (2612.08359, title only seen). Killed if FP32 reduction removes divergence cheaply.
9. **Phase split on consumer links.** My arithmetic: Llama-3-8B KV is about 128 KB per token, so 1k tokens is ~1 s at 1 Gbps. Keys 2509.17357, 2502.07903. Class F. Killed if KV transfer exceeds prefill saved.

## 5. Coverage

arXiv queries (17): heterogeneous GPU, edge devices distributed, edge pipeline, Petals (two), Apple silicon (two), commodity Ethernet, EdgeShard, prima.cpp, home cluster, KTransformers, CPU-GPU hybrid MoE, distributed-llama, Thunderbolt, consumer GPUs (0 hits). Six web searches (prima.cpp, EdgeShard, KTransformers, exo, non-uniform TP, churn). Edge pipelines and Apple clusters stopped returning new work; hybrid CPU-GPU MoE kept returning more (7 recorded).

Not opened: Hepti and HeteGen (no arXiv copy found), Canonifier 2612.08359, AIvailable, the KTransformers full paper (publication-page abstract only), Apple's MLX distributed post, Geerling's measurements (cited via exo's FAQ), HexGen-2 appendices. Screen records rest on abstracts or short excerpts.
