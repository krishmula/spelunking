# Slice `adjacent`: adjacent fields and abandoned directions

38 records (14 full, 24 screen). About two thirds are primary adjacent-field sources. Page numbers are PDF pages. "Not found" means not found by the queries listed under Coverage.

## 1. Taxonomy

| Adjacent field | Inference problem it matches | Already moved to LLM inference? | Assumption that breaks | New question |
|---|---|---|---|---|
| HPC communication avoidance (2.5D matmul `EECS-2011-10`; 2D/3D tensor parallel `2104.05343`, `2105.14450`, `2105.14500`) | Per-layer all-reduce in tensor parallelism | Trained-layer tests only. Tesseract's "inference" is a forward pass of one random-input layer. No decode or serving trace found | Replication (the "c" copies) spends HBM that serving gives to KV cache. Layer shape is fixed; decode has tiny messages | When does spare HBM, spent as weight replicas to cut communication, beat spending it on KV cache? |
| HPC noise and LogP (`hoefler-noise-sim`, `ppopp93`, `2505.23523`) | Straggler-induced wait at every layer's barrier | Partly: StragglAR (`2505.23523`) names TP inference, measures only fine-tuning | Noise absorbed in long compute phases; decode steps are tens of microseconds per layer | Is rank arrival skew in a decode step large enough to hide a ReduceScatter? |
| Parallel-job scheduling theory (`2011.09676`, `2205.00518`, `2404.00346`) | Choosing TP degree and GPU share per replica or phase | Not found as a model. Practical analogues: `2606.26607`, `2511.14116` | Closed forms assume speedup `k^p`, known sizes, free reallocation | What is the measured speedup curve of a decode step vs TP degree, and is it concave enough that mixed degrees win? |
| Dataflow and databases (`SkewTune`, `Tail at Scale`, `EC-Cache`, MapReduce LATE) | Hot experts, slow replica, hot prefix | Yes for experts: replication `2603.28768`, `2606.04101`, `2605.11537`, cross-layer `2608.07964`. Hedging/backup tasks: not found for decode | Backup tasks need re-executable, idempotent, splittable work; decode is stateful on one replica's KV cache | Can a hedged request reuse a replica's prefix cache, or is the duplicate prefill too expensive? |
| Networking (Varys coflow, incast `p303`, in-network aggregation `1903.06701`) | All-to-all, KV transfer and TP traffic sharing fabric | Coflow idea in `2612.15709` (agentic traffic) | Non-blocking fabric; large flows; TP collectives are tiny | Does cross-job collective scheduling matter once disaggregated KV transfer shares the fabric? |
| OS gang scheduling | TP group runs only when all GPUs free | Only mentioned as a limitation by `2511.14116` | Feitelson papers could not be opened (see Coverage) | Not read; leads below do not rely on it |
| Coded computation (`1512.02673`, `1905.00863`, `2402.04377`, `EC-Cache`) | Straggler and failure tolerance across shards | Parity models and NeRCC target small vision models; no exact LLM decode found | Linear ops only for exact codes; approximate codes change token output | Can coded redundancy cover TP shards without 2x compute? |
| Asynchronous / stale (`SSP`, `Hogwild`, MapReduce) | Overlap communication with compute | Dropped for inference | Inference has no optimizer to absorb staleness; decode steps are exact dependencies | Speculation is exact staleness: does bounded-error staleness beat it? |
| Weight streaming (Cerebras white paper, `2611.17097`, `2209.01188`, `2303.06865`) | Reading weights each step, replicated in every GPU's HBM | Yes: offload (FlexGen), pipeline over WAN (Petals), simulated optical broadcast (`2611.17097`) | Needs a bandwidth source that does not exist in current GPU racks | Is a shared weight bus (one copy broadcast) cheaper than replicas at large batch? |
| Operator-level search (FlexFlow `1807.05358`) | Choosing per-layer parallelism | Not found for serving in this slice (see `select` slice) | Search time; plan fixed to model and GPU count | See other slice |

Maturity (my reading): mature: hedging, skew handling, MoE expert replication. Emerging: runtime TP/EP switching, straggler-aware collectives. Neglected: speedup-curve scheduling, coflow. Abandoned: 2D/2.5D/3D tensor parallelism, asynchronous tricks. No author says why; hypothesis: 1-D TP on NVLink has cheap all-reduce.

## 2. Answers with numbers

- **Does 2.5D replication help communication?** Original: up to 3x vs Cannon and 2.4x vs 3D on Cray XT4 (`EECS-2011-10`, p.1). Tesseract: 1.38x and 1.53x strong-scaling vs 1-D and 2-D at 16 to 64 A100s (2105.14500, abstract). Gain comes from added memory (d weight copies), not added compute.
- **Does a straggler-aware collective help?** 25%+ faster on 8-H100 and 8-A100 microbenchmarks; 8.3% on 4-A100 Perlmutter (2505.23523, p.8). Straggler delay averaged 9.45 ms in fine-tuning; no decode measurement.
- **Does scheduling theory give a rule?** Two equal jobs on 10 servers, `p=0.5`: 75/25 split (2011.09676, p.5). Optimal rule depends on load: LPF at light load, SERPT at heavy (2404.00346, abstract).
- **Hedging and replication numbers.** p99.9 1,800 ms to 74 ms at 2% extra requests (`Tail at Scale`, pdf p.4). EC-Cache: 3.3x better load balance, 2.64x lower median, 1.79x lower p99.9 at the same memory, 10% extra bandwidth (`EC-Cache`).
- **Coflow.** 3.16x average communication-time gain on communication-dominated jobs, 1.25x end-to-end on all jobs (`Varys`, Sec 7.2). The gain shrinks once communication is a smaller share of job time.
- **Elastic TP under failure.** FailSafe: up to 2x throughput over power-of-two fallback (TP4), 1.6x over naive TP7 at 40 ms TBT (2511.14116, pdf p.8). The TP4 baseline wastes 4 GPUs by construction.
- **TP vs EP crossover.** TP wins at low concurrency, EP at high (2606.26607, abstract); they report no switch numbers I extracted.
- **Weight streaming.** Offloading about 10x slower than Petals pipeline for single-batch (2209.01188, pdf p.6). Optical broadcast, simulated: 39-82% of HBM removed at 0.96-1.57x decode throughput (2611.17097, p.2).

## 3. Contradictions

- **2D/2.5D/3D TP beat Megatron 1-D in 2021 papers, yet serving still uses 1-D TP.** Setup differences: Optimus used RTX 5000 and V100 nodes; Tesseract used A100 NVLink but its own layer microbenchmark on random inputs. No decode test exists, so nothing here contradicts production practice.
- **FailSafe says EP is "inherently" more fault tolerant and comparable to TP; Moebius says TP is faster at low concurrency and EP at high.** Both can hold: the winner depends on batch size.
- **EC-Cache needs objects over 1 MB; Tail at Scale hedges small reads.** Per-request connection overhead of a few ms limits coding to large objects. Decode steps are shorter than that overhead.
- **StragglAR claims inference benefit but evidence is training and a synthetic ReduceScatter-fits-in-delay case.** Treat the inference claim as untested.

## 4. Gap leads

1. **Does arrival skew at each TP all-reduce in decode exceed the ReduceScatter time?** Evidence: 2505.23523, 2511.14116. Class J. Matters: free communication hidden in idle time. Closest: StragglAR (training only). Kill: measured skew under 10 us at TP8.
2. **What is the measured step-time speedup vs TP degree, and is it concave enough that heSRPT-style unequal shares win?** Evidence: 2011.09676, 2205.00518, 2404.00346, 2606.26607. Class J. Closest: Moebius switches TP/EP, not degree. Kill: speedup near linear to 8, or flat beyond 2.
3. **When spare HBM exists (small batch, short context), does 2.5D weight replication cut all-reduce enough to matter?** Evidence: EECS-2011-10, 2105.14500. Class M/K. Closest: Tesseract (layer microbenchmark only). Kill: all-reduce under 10% of decode step on NVLink at batch 32.
4. **Can hedged or backup decode survive stateful KV cache?** Evidence: `Tail at Scale`, MapReduce LATE. Class C. Closest: none found. Kill: duplicate prefill cost exceeds the p99 gain.
5. **Does coflow-aware scheduling of KV transfer, TP and EP traffic help beyond flow fairness?** Evidence: Varys, 2612.15709. Class J. Closest: Loom (agentic traffic). Kill: fabrics uncontended at realistic load.
6. **Can erasure-coded redundancy cover failed or slow TP shards without recompute?** Evidence: EC-Cache, 1905.00863, 2511.14116. Class J/M. Closest: ParM (classification). Kill: code overhead exceeds FailSafe's host-memory restore, 41.5x faster than recompute.
7. **Is bounded-staleness (SSP) KV or expert routing viable?** Evidence: SSP, Hogwild, 2605.11537 (lossy: 90-95% quality). Class M. Kill: quality loss above speculative decoding's zero.
8. **Is a shared weight bus cheaper than replicas at large batch?** Evidence: Cerebras WS, 2611.17097. Class I. Closest: simulated optical only. Kill: required bandwidth exceeds any near-term interconnect.
9. **Does a LogGP-style model with explicit overhead predict small-message TP all-reduce better than alpha-beta?** Evidence: `ppopp93`, 2612.26201. Class H. Kill: alpha-beta error already under 5% at 16-64 KB.
10. **Does expert replication memory cost exceed its benefit when KV cache is capacity-limited?** Evidence: 2603.28768 ("over-replicate"), 2606.04101. Class D. Closest: CRAFT per-layer budget. Kill: replicas under 5% of HBM.

## 5. Coverage

arXiv queries this session (11): "gang scheduling" LLM; coflow inference; hot replication expert skew serving; speculative backup straggler inference; stale synchronous inference; straggler LLM serving tensor parallel; hedged/hedging LLM inference tail; coded LLM inference; weight streaming inference; malleable/elastic tensor parallelism inference; LogGP/alpha-beta LLM communication. Most returned nothing relevant or off-topic hits; the earlier subagent's 92 hits supplied the other sources. Web searches: Tail at Scale, EC-Cache, Varys, SSP, SkewTune, LogP, gang scheduling, weight streaming, TCP incast.

Not opened: ACM and CACM copies of Tail at Scale (403/JS; read the Utah copy), Feitelson gang-scheduling papers (timeouts), Ousterhout coscheduling (no PDF found). Not searched: thread malleability, Sparrow, RoCE incast. Screen records rely on abstracts and quoted passages only.
