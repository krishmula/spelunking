# R17 gap inventory

All 71 open gaps from the 13 class passes, and where each went. "Card" ids are in [candidates.md](candidates.md). A gap left out was judged weaker by the lead before review. That is a priority call, not proof that it is answered, unless the row says closed.

| Gap | Topic | Outcome |
|---|---|---|
| A1 | Slow GPU in wide EP | C04 |
| A2 | Live resharding across nodes | Not carded. Mechanism is crowded, and C02 asks first whether switching pays |
| A3 | Sequence-sharded decode with sparse attention and draft heads | Not carded. Feature work until engines support the pair |
| A4 | Topology-aware planners | C11 |
| A5 | Bit-identical quantized MoE | Closed by [L603] |
| A6 | Closed-loop controllers | C02 |
| M1 | Attention and expert split on mixed chips | C16 |
| M2 | Compressing decode collectives on fast links | Not carded. [L53] shows losses on NVLink |
| M3 | 2D and 2.5D TP for decode | Not carded. Decode collectives are limited by latency more than bytes |
| M4 | Erasure-coded weight shards | Not carded. Reloading from host memory is a strong simple baseline |
| M5 | Sharing prefill among models | Not carded. Better suited to the disaggregation record R15 |
| M6 | Per-layer-type layouts | C05 |
| M7 | Long-prompt prefill: chunked pipelines or context parallelism | Held as a spare. Needs eight or more GPUs |
| B1 | Expert parallelism past 32 ranks | C08, C14 |
| B2 | Fused overlap past two nodes | Not carded. Needs a large RDMA cluster and kernel work |
| B3 | Cross-node switching with real dwell times | C02 |
| B4 | Sequence-sharded decode at serving batch | Held as a spare |
| B5 | Distributed speculation at serving batch | C10 |
| B6 | Planner checks on real networks | C11 |
| B7 | Prefix routing with coupled ranks | C12 |
| I1 | Dense TP on NVL72 | Not carded. Needs a rack |
| I2 | Hybrid models | C05 |
| I3 | Precision and communication share | C06 |
| I4 | Reasoning and agent traffic | C01, C02 |
| I5 | Remote weights in decode | C18 |
| I6 | Repaired pipelines | C13 |
| I7 | RDMA TP past two nodes | Not carded. Dense multi-node TP already loses over InfiniBand |
| D1 | Draft branches by expert location | C10 |
| D2 | TP width with adaptive KV precision | C01, C15 |
| D3 | Which ranks to retire by returning prefixes | Not carded. Joins two features still being merged |
| D4 | Sharding with shared prefix reads | Held as a spare |
| E1 | When decode should move expert weights | C08 |
| E2 | Sequence sharding across hosts at batch 1 | Not carded. The time budget leaves 16.9 microseconds per layer |
| E3 | What should override cache affinity | C12 |
| E4 | Separate draft machine on Apple hardware | Not carded. Narrow to models that fit one machine |
| H1 | Predicting recoverable loss | C03 |
| H2 | KV room and TP | C01 |
| H3 | Numerical differences changing the winner | Not carded. [L603] offers a fix, which weakens the motive |
| H4 | Load generator changing the layout choice | Not carded. Used as a control in every plan |
| K1 | Expert kernel tile choice | Not carded. A setting per width already recovers the loss |
| K2 | Remote prefix hit or recompute by width | Held as a spare |
| K3 | How much of the decode floor is serial | Not carded. Method input to C03 |
| K4 | Links past the balance point | Not carded. Needs kernel and link control |
| C1 | Capacity-confounded scaling | C01 |
| C2 | Shared links | C09 |
| C3 | Fail-stop assumption | C04 |
| C4 | Memory cost of elasticity | Held as a spare. Charged as a cost in C02 |
| C5 | Stationary routing | C08 |
| C6 | Numerical equivalence | Closed by [L603], which the class C pass had not found |
| C7 | Host work and dummy passes | C03, C07 |
| L1 | Balancing failures | C08 |
| L2 | Overlap failures at small batch and on fast links | Held as a spare. A batch threshold per machine may be enough |
| L3 | Prefix routing reversal | C12 |
| L4 | Scaling reversals | C11, C14 |
| L5 | Switching losses | C02 |
| L6 | Speculation with MoE and pipelines | C10, C13 |
| F1 | Hybrid models | C05 |
| F2 | Precision | C06 |
| F3 | NVL72 layouts elsewhere | C18 |
| F4 | Uniform benchmarks | Used as a workload rule in C01, C02 |
| F5 | Omni models and multi-LoRA | Not carded. A separate topic |
| G1 | Features that break when combined | Not carded. Testing work, not a parallelism question |
| G2 | Fragile lockstep | C04, C07, C14 |
| G3 | Host-side limits | C03 |
| G4 | Why techniques go unadopted | Reported in `landscape.md` |
| G5 | External or internal prefix routing | C12 |
| J1 | Unequal GPU shares | C17 |
| J2 | Pacing traffic classes | C09 |
| J3 | Hedging stragglers | Not carded. Decode steps are too short for a backup |
| J4 | Break-even control | C02 |
| J5 | Better collective models | C11 |

Two class passes disagreed on numerical equivalence. The class C pass left it open, the class F pass found IsoExec [L603]. The lead opened IsoExec's abstract, which claims bitwise-identical outputs "even with different execution configurations", so both gaps are closed here. The production pass also repeats the 80% figure from [L520]. [synthesis.md](synthesis.md) explains why that is not a share of the scaling loss.
