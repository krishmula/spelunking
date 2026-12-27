# R17 cross-paper synthesis

This step looks for gaps no single paper states, by laying the same quantities side by side. It is separate from the per-class gap passes in `gaps/`. Every empty cell below means "not found by our search", and each table says why filling it would or would not matter.

## Table 1. Who measured which cause of TP scaling loss

Yes = measured on real hardware. Part = measured for one configuration or without separating it from others. Blank = not found in the source.

| Source | All-reduce | Slowest-rank wait | Host CPU | Lower matmul efficiency | Idle | KV room | Phase, scale |
|---|---|---|---|---|---|---|---|
| [L56] | Yes, by removing it | Part (barriers) | | | | | Decode, batch 1, 8 H200 |
| [L87] | Part | | Yes | | | Claimed | Serving, 1 to 8 H100 |
| [L588] | Yes, transfer estimated apart from wait | Yes | Yes, host stalls | Yes, padding and router | | | gpt-oss-120b, 8 MI355X, not additive |
| [L520] | Yes, profiler | | Part (remainder) | Part (remainder) | | Part, separate test | Decode heavy, 4 A5000 over pair bridges |
| [L55] | Yes | | | Yes, microbenchmark | Yes, cause guessed | | Offline, 4 to 128 A100 |
| [L257] | Yes | | | Kernel buckets | Part | | 8 A100 |
| [L58] | Yes | Yes, about 40% of communication time | | | | | Fine-tuning only |
| [L88] | | | | | | Inferred from curves | Reasoning, 8 H200 |
| [L337] | | | Yes, by varying cores | | | | Serving |
| [L220] | Yes | Yes | | | | | MoE prefill, GB200 |

**What this shows.** Every cause has been named as the main one by someone, in a different setup. Splitting the loss into several causes on one machine is no longer missing: [L588] does it on one eight-GPU MI355X node with gpt-oss-120b. There, time the trace booked as all-reduce was mostly waiting for a late rank (7.81 ms of stagger against 0.16 to 0.26 ms of estimated transfer), and the remaining cost was small-shard padding, a replicated router and an extra collective stage. The MoE block got about 2.4% slower from TP4 to TP8. Its authors say their stage chart is not an additive breakdown of throughput.

**Correction.** An earlier version of this page said [L520] puts four fifths of the scaling loss on coordination. That is wrong. Its denominator is the improvement over one GPU (21.82 - 14.61 = 7.21 ms), not the shortfall against perfect scaling (14.61 - 21.82/4 = 9.16 ms). By our arithmetic the same 5.77 ms is 63% of the shortfall, and even that is a ratio, not a causal share.

**What is left** is a prediction question: can a breakdown tell you, before you try it, which fix recovers the most time at a TP width you have not measured?

**Why the empty cells matter.** The fixes are different products: faster collectives, more CPU or async scheduling, fewer larger replicas, or more HBM. A team choosing one needs to know which cause leads in its regime.

## Table 2. More memory, more bandwidth, or more compute?

| Evidence | GPUs added | Did the model already fit? | KV room held fixed? | What it can say |
|---|---|---|---|---|
| [L88] 32B, TP8 6.15x against DP8 4.9x | 8 | Yes, but weights take about 64 of 141 GB | No | Consistent with a capacity effect, not proof |
| [L87] TP2 replicas beat DP at 13B and 32B; rule t = 4M/C | up to 8 | Yes | No | A rule using only memory sizes |
| [L341] replica baseline, 13 models, 2 nodes | 2 | Yes | No, but no preemption was seen | Speed effect: 1.59x median, replicas win at high load |
| [L166], [L56] | 8 | Yes, batch 1 | Does not matter at batch 1 | Speed effect only |
| [L181] RL rollouts | 32 | Yes | No | Credits capacity |
| [L75] | 8 | Varies | Yes | Simulated only |
| [L138] KV split over ranks | 8 | Yes | No | 3.27x, credited to KV room |
| [L537] | 1 to 8 | Offloaded | Trades weights for KV | Shows KV starvation, not GPU count |

**What this shows.** The claim that TP throughput gains come "primarily from released KV capacity" rests on where curves cross. The control is cheap: cap the KV pool at the replica value and rerun. If the TP advantage survives the cap, the published explanation and the t = 4M/C rule are both wrong for that regime. If it vanishes, KV compression, offload or bigger HBM would buy the same gain with fewer GPUs.

## Table 3. Contradictions, and what would settle them

| Question | One side | Other side | Differences between setups | Settling test |
|---|---|---|---|---|
| Is DP or TP2 best for models that fit? | TP2 replicas [L87] | DP [L88] at 14B, [L341] at batch 64 | GPU memory, batch, output length | Sweep output length and KV cap on one node |
| Does balancing expert tokens help decode? | 2.54x [L215] | -10% [L218], -4.6% [L216] | Tokens per rank, replica count, objective | Sweep tokens per rank with fixed replicas |
| Is overlap useful in decode? | 1.30x [L72] | About none [L49][L51] | Batch, baseline | Batch sweep on one engine |
| Does scale-up bandwidth matter? | 1.5x or more [L232] | Not at decode sizes [L520][L426] | EP against TP, payload size | Payload-matched test on the same GPUs |
| Is TP useful over slow links? | Yes [L96] | No [L89][L102] | Collective latency from microseconds to 150 ms | Plot against collective latency divided by step time |
| Is AFD worth it? | 1.9x [L133] | At most 1.17x [L141] | Fabric, tuned baseline | Closed for uniform racks |
| How wide should EP be? | 48 to 72 [L143] | 16 to 32 [L141] | Batch, tuning, SLO | Same rack, same total GPUs |
| Does cache-aware routing help? | Large TTFT gain [L511] | p99 66% worse [L392] | Independent replicas against lockstep ranks | Explained by the setup |

## Table 4. Design space: when can a decision be changed?

| Decision | At launch | Between batches | Per step | Under failure |
|---|---|---|---|---|
| TP degree | Planners [L291][L370] | [L546][L381] | | [L5] |
| TP or EP | Planners | [L3] | | |
| TP or sequence split | | | [L379] | |
| EP width | [L141] | [L1][L23] | Not possible today | [L22][L24] |
| Expert placement | [L215] | [L211] | [L539][L225] | Replicas |
| PP split | [L162] | [L103] | | [L4] |
| Layout per layer type | | | | |
| Weight replication for dense TP | | | | |

Two rows are nearly empty.

- **Layout per layer type.** It matters only if layers differ, which hybrid linear-attention models now make true. The first review found [L109], which sets a layout per operator group at launch. The at-launch cell is therefore filled. Changing it while serving stays empty, and arithmetic in `pass1/R4.md` suggests little is left to gain inside one group.
- **Weight replication for dense TP.** It cuts bytes, but small-batch decode is bound by latency, not bytes. The empty row is probably empty for a good reason at small batch. It could matter only for large batch or prefill on 16 or more GPUs, where spare memory is scarcer.

## Table 5. Assumptions many papers share

Counts are keyword matches over the deep reads (`tools/tally.py`), so treat them as rough.

| Assumption | How common | When it fails |
|---|---|---|
| One NVLink node is the unit | Most measured TP work | Multi-node: megakernels regress up to 10x [L79] |
| The model is dense, or MoE with uniform layers | Hybrid models appear in few deep reads | Hybrid models ship in 2026 [L137][L487] |
| Failure means the rank is dead | All repair papers opened | A slow rank paces all others |
| Topology and contention can be left out | Named as a limit by [L363] and [L370] | Fixed large chunks raise p99 collectives 2.3 to 4.1x over paced ones [L431] |
| Average error is the right score for a planner | All planner papers opened | Error and rank order diverge [L371] |
| The two layouts compared compute the same function | Unstated | Outputs differ across TP sizes [L340][L176] |

## Combinations our searches found no test of

The first review removed one row: repaired PP against TP is tested in [L341].

| Combination | Why it might matter | Why it might not |
|---|---|---|
| Elastic EP repair [L22] plus KV backup [L5][L16] | Repair fails in-flight requests; backup could keep them | Re-running a prefill may be cheap when prefixes are cached |
| Rank-stepped DP attention plus prefix pooling [L431][L392] | Pooling removes the reason to route unevenly | Needs a rack fabric |
| Draft and target on separate GPUs [L166] plus MoE target | The verify step changes cost shape | Native MTP heads need no draft GPUs |
| Zero-SM collectives [L76] plus latency kernels [L57] in decode | They pull in opposite directions | Payloads may be too small for either |

## Gap types

| Type | Strongest instance | Why it is worth filling |
|---|---|---|
| Published evidence | The most that switching layouts could win on real traces (C02''') | Decides whether switching systems are worth building |
| Understanding | Which cause of TP loss leads in which regime | Explains five conflicting papers |
| System capability | Keeping in-flight requests when an EP rank dies | Current engines drop them |
| New mechanism | Shifting expert load off a GPU that slows mid-service | Engines either wait for it or eject it |
| Measurement method | Scoring planners by regret, not error | A planner can be accurate and still pick wrong |
| Hardware and software | How much scale-up bandwidth decode needs | Rack cost; only modelled so far [L426] |

## After the reviews

Three of these gaps survived: the switching bound (C02'''), the cost of separate KV pools (C01''', from Table 2) and layout choice across nodes (C11''', from Table 5). C02 and C01 share a question: does a simple fixed setup with good routing already get most of the gain? One replay can start both. [L627] suggests that routing among fixed layouts takes part of what switching was credited with.

## What not to chase

- AFD on uniform racks, dense TP across InfiniBand nodes, and default two-batch overlap on NVL72 have measured answers (see `gaps/BI.md`).
- Live TP changes inside one node are done [L546][L3][L381].
- Latency-aware expert placement on 8 GPUs is crowded: [L218], [L228], [L211], [L216] all appeared within 13 months.
