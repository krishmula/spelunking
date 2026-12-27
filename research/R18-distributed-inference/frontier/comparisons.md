# Cross-paper comparisons for choosing a layout

Four quantities answer different questions. **Fit** determines which requests can run. **Service rate** determines how quickly admitted work finishes. **Queue delay** determines how those gains reach new arrivals. **Transition cost** determines whether changing layout helps before demand shifts again. A comparison that changes all four can support a deployment decision without identifying the cause.

All source IDs are canonical in the R18 ledger. Results below are author reports. Arithmetic and proposed controls are our synthesis. No new model or trace experiment was run.

## A phase reversal at equal device count

[L208] Tables 6–8 give an unusually useful controlled case. Llama 3 405B, FP8 weights, GQA, 128k prompt, batch 1, eight H100 per host. CP divides the context between hosts while keeping TP8 locally. Wide TP shards weight matrices across hosts. Both alternatives at each device count fit the same request.

|GPUs|Layout|TTFT, seconds|Step time, ms|Which component wins|
|---:|---|---:|---:|---|
|8|TP8|42.010|46.26|Single-host reference|
|16|CP2 with TP8|21.042|60.23 in Table 7, 66.63 in Table 6|Faster prefill than TP16, slower decode|
|16|TP16|29.917|39.52|Fastest decode here|
|32|CP4 with TP8|10.950|71.31|Fastest prefill here|
|32|TP32|19.841|47.30|Faster decode than CP4, slower than TP16|

**Derived crossing.** Approximate completion time as TTFT plus the number of *additional* tokens times the reported step time. Ignore queueing, cache growth, switching and shared work. With 16 GPUs, CP saves 8,875 ms before the first output but costs 20.71 or 27.11 ms per later token. The crossing is about **327–429 additional tokens**. The range comes from the paper's two CP2 values, not statistical uncertainty. With 32 GPUs it is about **370** additional tokens (8,891 / 24.01). These are hypotheses to test on length sweeps. No phase switch was measured by this calculation.

**A budget for switching.** On the same 16 GPUs, starting in CP2 and switching to TP16 can beat the better fixed plan only if exposed conversion, coordination and interference cost less than the smaller of 8,875 ms and the decode savings. For 100 more tokens the budget is 2,071–2,711 ms. For 1,000 it is 8,875 ms. The required state export and target memory must be feasible first. None of the switching times below measures that particular conversion.

**Why the extra devices stop helping.** Table 8 shows one attention operation falling from 38.9 to 14.7 µs from one to four hosts, while the whole pass-Q grows from 38.9 to 238.6 µs. At four hosts the ring's attention, send/receive and all-to-all entries are 60.8, 105.7 and 79.9 µs. Their sum differs from the observed pass. Use the reported total, since summing component timings can count overlapping intervals twice. The local operation becoming faster does not establish a faster layer or decode step. Conversely [L209] Fig 8 reports up to 2.06× DP throughput on 32 GPUs with long contexts. Local request ownership and moving current activations change the communication pattern. The study also finds DP ahead at low load. A single unloaded step and loaded throughput measure different regimes.

## What to attribute to added devices

|Question|Matched evidence|What the evidence can distinguish|Control still needed|
|---|---|---|---|
|Did more KV fit?|[L101] §5.3, same eight B200 prefill devices, 8,271,360 distinct KV tokens in DOP versus 6,497,792 in DP-attention. At 512k, 16 versus 12 admissions reported.|27.3% more distinct capacity without more hardware. DOP led only 8 of 32 fixed positions [L101] §5.2.|Use identical eligible requests below both limits, then release the same usable-token cap. Preserve graph and scratch reservations.|
|Did queue relief dominate?|[L129] Fig 9, GPT-OSS 120B on Alps, 256 clients, prefill-heavy. Best median TTFT 81 s on four GH200 to 0.58 s on 16, mostly queue.|The roughly 140-fold TTFT ratio exceeds the fourfold device increase because population waiting changes. It is not a compute scaling factor.|Report queue, active count, prefill duration and preempted work at matched arrival times. The paper's closed loop changes arrival rate as service speeds up.|
|Did each device stream fewer weights?|[L129] Fig 2 and Observation 2, Llama 3.1 70B on Perlmutter. At eight A100 TP4 PP2 spends 1.5× as long in weights matmuls as TP8. At 64 GPUs the TP+DP throughput advantage over TP+PP+DP is 18% at 64 clients but 3% at 1,024.|With fewer requests per replica, the cost of each matrix is shared by fewer requests. Narrower TP leaves more of each matrix per rank. This is the authors' bandwidth explanation.|Record memory-controller bytes, achieved bandwidth and matrix dimensions. Kernel duration also includes arithmetic and launch effects. Measure at common active batch and precision.|
|Did useful arithmetic increase?|[L129] Fig 8, prefill-heavy at 1,024 client cap. MoE grouped expert matmuls in DP take 2.1× TP time on four GPUs, 1.1× at 16.|Graph padding to the largest group can make a staggered prefill expensive for every group. This is wasted arithmetic and scheduling interaction, not simply slow links.|Match expert routes and useful tokens, compare padding on/off and graph replay separately. Track executed versus useful tiles and padded bytes.|
|Did specialization improve work placement?|[L238] Fig 14 and 15. Fixed 32 TP4 groups versus 20 TP4 text and 48 TP1 image instances, both 128 A100. Decoupling alone improves p99 TTFT by 42/47% in the two cases. [L224] Table 5 shows 94.34% vs 8.20% attainment at 10/s with three vs two NPUs.|The former controls total devices. The latter changes resources together with the encoding split.|For the NPU case, add a three-device colocated control. Match image sizes, output lengths and objectives. Do not pool the two ratios.|

**Scaling protocol.** Report the minimum feasible deployment for each model and precision. A model that fails to fit has no finite speedup denominator. For strong scaling hold total work, arrivals and request order fixed. For weak scaling increase offered work in proportion to devices while preserving the length mix and locality. Report accepted completions per device and tail objectives in both cases. Then compare three nested runs on each legal layout, keeping useful token work fixed wherever possible.

1. Use a common admitted set, matching batch shapes and the smallest usable KV capacity. Count compute, local memory and interconnect events. Compute a lower bound per stage from the larger of useful operations divided by sustainable compute rate and required local bytes divided by sustainable memory bandwidth. This is optimistic unless stages can overlap. Use the actual precision and measured operating clocks.
2. Retain the common capacity and let scheduling vary. The difference includes batching, queueing and imbalance. Record admission refusals as failures. Keep the original arrival time on replay.
3. Allow native capacity and retune the policy under the same search budget. The incremental gain includes capacity interacting with scheduling. Repeat the order reversed if the interaction is large. A single difference cannot uniquely assign a joint effect.

## Replication, partitioning or neither

|Decision boundary|Observed cases|Interpretation|
|---|---|---|
|One complete model fits, few requests|[L128] §§V–IX, two directly cabled GB10 systems. TP2 unloaded token spacing 0.52–0.73 of single-device values. PP2 offers little unloaded reduction.|Both TP ranks can contribute to the same token. PP needs independent work to fill the stages. One device used less GPU energy per output token at matched client counts.|
|One complete model fits, many requests|[L128] at 64 clients, derived replicas exceed TP2 throughput for 11 of 13 complete checkpoints. [L111] Fig 6 30B, Helix gains only 4% offline and 14% online throughput over separate pipelines and raises decode latency 10%.|The GB10 comparator assumes perfect load balance and zero routing cost. Helix actually selected separate homogeneous paths for 30B. A real router is essential when requests share prefixes or lengths are skewed.|
|A request no longer fits|[L125] Fig 12 restricts the length range because replicas cannot serve the longest requests. [L102] Table 2, 4 DP groups at TP2 support 264k, 2 groups at TP4 959k, one TP8 group 2.3M, live approach 1.9M.|Partitioning can remove a hard capacity barrier. Publish coverage on the original workload alongside any throughput restricted to the common subset.|
|Only part of a model needs replication|[L320] §7 simulated shared-expert replicas every eight nodes yield 1.7× throughput on the modeled links and 2× with multicast. [L239] reports 1.56× mean serving **prefill** throughput versus SGLang within one rack.|Copies can remove a hot dependency, at a memory and placement cost. Neither number establishes real cross-rack decode benefit or post-failure recovery.|
|Traffic changes during a run|[L104] Fig 11 four-node R-Zero Qwen3-32B reaches 1.46× vLLM and 1.49× SGLang. AIME 8B/14B on one node trail the stronger baseline. [L103] §4.3 Qwen3-30B-A3B selects TP4 PP2 at every rate tested.|The tail can make consolidation valuable, but fixed winners exist. Include a tuned static hybrid, independent queues, stealing alone and reconfiguration alone.|

## Separating visible losses

The studies do not support a single percentage split across networks, synchronization, imbalance and bubbles. Their timing boundaries differ. The following are the narrowest defensible attributions.

|Observable|Evidence|What remains coupled|
|---|---|---|
|All-reduce time|[L129] Fig 2, prefill-heavy dense TP32 at 1,024 client cap, over 70% of GPU time in all-reduce, averaged over ranks.|Rank readiness, communication protocol and transfer time share that interval. A rank-average fraction is not a removable fraction of wall time.|
|PP transfer and bubble time|[L129] Fig 2 explicitly combines point-to-point and wait for TP4 PP8. [L122] Figs 4, 8 estimate effective bandwidth around 250 GB/s prefill and 150 GB/s decode on eight A100 and separate an analytical bubble term.|A bandwidth estimate from application timing is not fabric line rate. Separate an empty pipeline from an occupied stage waiting for input.|
|Exposed transfer versus layer time|[L315] Fig 15 at 4096 prompt, batch 24, six RTX 5090. Exposed communication falls 64.4% prefill and 50.1% decode. Layer time falls 38.9% and 15.2%.|Even half the exposed communication removed need not halve latency. Host copies compete with other traffic. Do not recover the original transfer share by dividing these percentages without identical noncommunication work.|
|Synchronization|[L320] unreplicated Kimi K2 spends 36–65% in synchronization in simulation. [L311] Fig 17 real single-node H200 TP8 improvements reach 18.6% Llama throughput and 13.1% Qwen. Fig 19 Llama gain falls to 10.2% at batch 4.|Different systems and denominators. The second study cannot validate the first percentage. The synchronization protocol also has an ordering assumption.|
|Imbalance|[L213] Fig 11 isolating sparse-head assignment yields up to 1.19× across degrees and 1.26× across lengths. The broader attention comparison reaches 2.88×. [L222] reports decode 1.011× and 1.023× vs static.|The full algorithm includes more than balancing. Forced expert redistribution can change draft acceptance and useful work [L222] §4.2. Preserve expert identity and token output.|
|Call count versus volume|[L341] App F Qwen3 30B at TP1 EP2 DP2, 42.1% more calls on B200 but only 0.46% more input volume than A100.|Small launches, synchronization and actual link traffic need separate measurement. A logical delivery to a GPU with no selected expert is not a measured time saving.|

**An attribution method for a future study.** Use synchronized rank timelines and logical request, layer, microbatch and collective IDs. Mark input-ready, stream-ready, enqueue, first progress, last byte and first dependent use where observable. Record empty queues and block reasons. Build the dependency path to the actual completed token. A fast rank waiting on a slow expert is a symptom. Attribute that shared delay once to the late producer when its cause is known. Report overlapping transfer separately from exposed delay. When clocks or transport events cannot separate a wait, publish a combined interval or bounds.

For a balanced forward pipeline with p stages, m independent equal microbatches, a single flush and no communication, the ideal empty fraction is (p−1)/(m+p−1). At p=8 this is 87.5% for m=1 and about 9.9% for m=64. This is arithmetic for a restricted schedule, **not** a measurement or a formula for continuous serving. For real stages, evaluate the same dependency graph first with equalized stage durations, then idealized links, then both. The difference between the joint gain and the two separate gains measures interaction. Do not add counterfactual savings as if they were disjoint observed intervals.

## Thresholds for moving layers and changing the layout

A per-layer decision must pay for both boundaries. For a contiguous segment, sum the *exposed* savings over the expected remaining calls, then subtract entry and exit redistribution on every invocation, one-time state migration, and waiting cost during transition. Compare in a common unit such as weighted request-delay milliseconds at fixed arrivals. No legal transition exists if any rank exceeds its memory limit at any intermediate point. For pipelined throughput use the change in bottleneck stage time, not the sum of local kernel savings.

|Observation|Threshold implication|
|---|---|
|[L101] Table 1, DOP to CP on B200 at 256k prompt, batch 16. Extra median time vs destination-ready 11.76 ms, p95 16.79 ms, blocking median 667.31 ms.|For an illustrative 1 ms net saving per subsequent call, median break-even takes 12 calls, or 668 blocking. Using p95 as a planning allowance takes 17. These are arithmetic examples. The paper does not establish that saving or a service percentile guarantee.|
|[L133] §7 PP shrink takes 2.3–3.9 s, visible stop at most 11.59 ms. Its 60 s profiles select three changes on the replay.|The full operation constrains how quickly the next switch can start. The stop affects immediate latency. Model concurrent interference and charge both at their proper boundary. Table 3's 487.92 tok/s live is below the printed 488.15 for static 60/20.|
|[L143] §3.3 TP expansion frees FFN space before moving KV. Shrink reverses order and waits for 50% free KV. [L103] §3.4 preempts and recomputes if necessary.|Test target infeasible, destination feasible but temporary allocation blocked, and feasible but short-lived demand separately. A fixed drain threshold already exists.|
|[L103] §4.3.5 at 16 requests/s Llama3-70B TP4 PP2 improves throughput 7% over TP8 while worsening mean TTFT 73.1% and TPOT 23.8%.|A positive throughput margin is not a switching criterion under latency objectives. Reject configurations that miss the service constraint before comparing rates.|

Other seemingly contradictory results follow the same logic. Compression in [L301] Table 3 helps on eight L4 (1.07 to 0.52 s TTFT) and hurts on four A100 (0.09 to 0.15 s) for Llama 2 70B at 128 prompt, batch 2. Degree and hardware both change. It pays only when the saved **exposed** communication exceeds compression, decompression and coordination while preserving quality. In [L345] §5.2.1 a 128 KB microbenchmark loss accompanies a 1.3× integrated improvement at 32 GPUs, batch 8. Deferred waits can move into otherwise useful work. Under BurstGPT the throughput gain against the best NCCL layout is only 1.04–1.10×. Compare the real operation sequence before dismissing or adopting a primitive.

## What the comparisons change for R18

- **C1.** [L209] disables prefix sharing. [L101] changes distinct capacity. Neither result prices a lost partial prefix against a layout's matched queue and compute benefit. On the actual backend verify that the degree changes effective hit alignment [L24][L34][L37]. The decisive quantity is the paired gap between otherwise viable layouts, not total prefix hits.
- **C2.** [L241] places copies for normal locality. [L1] provides several recovery paths. [L222] shows why changing expert routing invalidates a straightforward balance comparison. Measure fixed-route, fixed-memory service before, during and after a lost node. If the last congested source finishes before detection and replay dependencies clear, better source distribution buys no completion time.
