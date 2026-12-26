# Pass 1 kill-search: p1a (C1, C2, C3)

All sources fetched 2026-12-02. New rows are L601-L618 in `p1a.tsv`. Existing ledger rows are cited by their ids.

## C1. Interference prediction error past two LLM tenants on one GPU

JigSLO, re-read (L19, now arXiv v3, 17 Nov 2026, Samsung SDS). The ledger row is out of date on the main point:

- The predictor is not pairwise. "The predictor takes a co-location, a set of instances sharing a GPU, and returns each instance's per-step latency under it." It treats each interferer as an independent on-off bandwidth consumer and averages over every subset S of active interferers. When the bandwidth shares of the target and the active interferers sum to more than 1, it splits bandwidth in proportion to SM allocation. This is the "summed memory-bandwidth demand" predictor that C1 proposes.
- Tenants per GPU: placement enumerates "SM allocation (20–100%) over up to four instances per candidate". End-to-end runs put 2-3 models (Llama-3.1-8B, Qwen3-32B, Llama-3.1-70B; prefill and decode as separate instances) on 4 GPUs under MPS, on 2 nodes x 8 H100. The paper reports no per-GPU tenant count and no error broken down by tenant count. "Each contended entry aggregates errors across the evaluated co-location configurations involving the target." Contended MAPE is 11.04-14.79%.
- Its ablation gives the contention-aware predictor 1.13x SLO attainment over the contention-oblivious variant (L19).

1. Novelty: **Kills** for the proposed mechanism, which JigSLO v3 already ships as a set-based summed-bandwidth model under MPS [L19]. **Narrows** to the open part: the error curve at 4-8 tenants, which neither JigSLO nor Roomie reports. Roomie composes pairwise terms for N DNN models [L601].
2. Adjacent work: **Open.** The GPU neighbors stop at 4 non-LLM co-runners [L602] or 2 workloads [L603]. GPCPlace adds a crossbar-port contention term that a bandwidth-only model misses [L603]. Multi-core CPU co-runner contention models were not searched. Next action: search shared-bandwidth contention models from the CPU and HPC literature.
3. Combination: **Narrows.** The only new constraint is that decode tenants run synchronized step loops, which may break JigSLO's independence assumption ("Treating interferers as independent") [L19]. Smaller question: does correlated duty cycle make the independent on-off model underpredict at N≥4?
4. Simplicity: **Open.** The simple baseline is JigSLO's analytic predictor itself (standalone profiles only) [L19], and its error at N>4 is unmeasured. Dynamo ships 2-per-GPU MPS fractions with no predictor [L604].
5. Scale: **Open.** No public number for 4-8 LLM tenants. JigSLO caps candidates at 4 instances [L19]. Parallax reaches 6 tasks but not with LLMs [L18].
6. Oracle: **Open.** The only bound is JigSLO's 1.13x SLO attainment from adding contention awareness at ≤4 instances [L19]. A better predictor gets some fraction of that, so the margin may be small.
7. Correctness: **Survives.** This is a prediction problem, not data movement.
8. Feasibility: **Open** (resource). One GPU with MPS. Colab MPS support is unverified.
9. Relevance: **Narrows.** In Alibaba's 155k-GPU fleet, GPU sharing is rarely used and GenAI memory makes single-GPU sharing infeasible. Fractional GPUs are almost all CV/rec [L607]. Shipping stacks stop at 2 LLMs per GPU [L604] [L605] [L606]. Aegaeon's 7-per-GPU packing is time-sharing, not spatial [L6]. The 4-8-tenant regime is real only for small models (≤3B).
10. Scoop: **High.** JigSLO v3 is 2 weeks old and the natural next step is a per-N error breakdown. Upstream risk is low: the SGLang same-GPU-replica RFC targets 2 replicas and closed as inactive [L606].

Queries run:
- `LLM interference prediction multiple tenants per GPU MPS green contexts 2026 arXiv more than two co-located models`
- `memory bandwidth contention model co-located LLM instances N-way interference prediction error versus number of co-runners GPU`
- `MIG vs MPS multi-LLM serving 4 7 models one GPU latency slowdown characterization 2025`
- `"multi-LLM" spatial sharing GPU 2026 bandwidth contention co-location predictor "three or more" OR "more than two" models per GPU`
- `dense packing many small LLMs single GPU MPS interference decode TPOT degradation number of colocated models measurement`
- `vLLM OR SGLang green context multi-model co-location RFC issue 2026 MPS multiple models same GPU` (github.com)
- Full text of JigSLO v3 PDF, grepped for colocation count, predictor form and MAPE

**Verdict: NARROW** to: "At 4-8 small-LLM decode tenants under MPS or green contexts, does JigSLO's independent on-off bandwidth predictor lose accuracy because synchronized decode steps correlate memory phases, and does a correlation term fix it?" This is weak. It is a characterization plus a correction term on a 2-week-old system, and the regime is rare in production [L607].

## C2. Cross-rank straggling when best-effort work shares a tensor-parallel instance

1. Novelty: **Survives.** No source measures online TP step-time inflation from independent per-rank best-effort interference, or proposes cross-rank coordinated admission. AdMix assumes symmetry [L21]. ConServe co-serves offline requests inside the same TP model and syncs ranks with `ncclBroadcast` at layer safepoints, so its co-located work is symmetric [L14]. Nitsum [L609] and CoLLM [L610] co-locate on multi-GPU replicas with no skew analysis.
2. Adjacent work: **Narrows.** The coordination primitive exists. Valve gates offline kernels node-wide ("issues channel-disable commands for all offline workloads on the node") and admits multi-GPU offline jobs only on cross-card alignment ≥0.95 [L20]. Training straggler work covers lockstep slowdown [L323].
3. Combination: **Survives.** The new coupling is single-GPU best-effort jobs that are independent per rank, sitting under a lockstep online all-reduce.
4. Simplicity: **Narrows.** Two simple baselines remove most of the problem. (a) Shard the co-runner with the TP group, which makes it symmetric by construction (LLM-Station [L608], ConServe [L14]). (b) Gate best-effort work whenever online work is live: Valve keeps TPOT within 2% and TTFT within 5% in production [L20]. What remains is spatial (concurrent) harvesting of independent per-GPU jobs that harvests more than gating does.
5. Scale: **Open.** No data at TP 4-8. Needs measurement.
6. Oracle: **Open.** The max-of-k inflation is unmeasured. Valve's "32% of instances show only partial overlap" suggests skew is real [L20].
7. Correctness: **Survives.** Coordination has a deadlock hazard: "Arbitrary preemption of a subset of workers can cause communication deadlocks" (ConServe [L14]).
8. Feasibility: **Open** (resource). Needs a 4-8 GPU node.
9. Relevance: **Narrows.** Valve shows production co-location on 8k GPUs [L20]. Alibaba ASI harvests idle capacity at job granularity instead, and rarely shares GPUs [L607].
10. Scoop: **Low.** No vLLM, SGLang or Dynamo issue on per-rank co-location skew was found.

Queries run:
- `tensor parallel LLM serving co-location best-effort harvesting straggler across ranks all-reduce interference coordinated`
- `gang-aware GPU sharing multi-GPU inference interference skew collective communication slowest rank MPS co-location 2026`
- `co-location interference multi-GPU LLM inference tensor parallel "per-GPU" skew slowest GPU decode step noisy neighbor measurement`
- `Valve online offline colocation production 8054 GPUs multi-GPU offline jobs stragglers misalignment arXiv 2604.07874`
- `2026 arXiv harvesting idle GPU cycles from tensor-parallel LLM inference instances fine-tuning co-location across multiple GPUs synchronized`
- `github issue vllm OR sglang tensor parallel straggler one rank slower co-located process MPS decode latency spikes` (github.com)
- Full text of ConServe ICML'26 PDF (TP safepoint) and LLM-Station ATC'25 PDF (TP co-execution)

**Verdict: OPEN, MEASURE-FIRST** on the narrowed question: "With spatial harvesting of independent single-GPU best-effort jobs per rank, does online TP step time track max-of-k per-rank slowdown at TP 4-8, and does cross-rank coordinated admission beat both Valve-style node-wide gating and TP-sharded co-runners in harvested throughput at equal TPOT?" Novelty survives. Simplicity and Scale are open, and compute is blocked.

## C3. KV transfer contention when disaggregated pools cross an oversubscribed fabric

1. Novelty: **Narrows.** llm-d measured network-aware decode selection on real RDMA. On 2 GKE A3 Ultra nodes (16 H200), topology-scored pairing cut mean TTFT from 1.157 s to 0.33 s ("a further 3.5× reduction") with a prototype scorer [L617]. Dynamo has an open PR for static KV-transfer-domain constraints [L618]. NetKV is still v1 and simulation-only [L120]. ARK is simulation-only [L612]. What remains is dynamic, congestion-aware selection, which llm-d names as open: "how to account for live uplink load and RoCE congestion that static labels do not capture" [L617].
2. Adjacent work: **Narrows.** Congestion awareness exists below the router. Mooncake TENT does telemetry-driven NIC-pair selection with EWMA latency prediction [L611]. ARK avoids ECMP spine collisions (up to 12.9% mean TTFT in simulation) [L612].
3. Combination: **Survives.** It couples the decode choice (KV memory, load, prefix) with live fabric state, which neither the router layer nor the transport layer does alone.
4. Simplicity: **Narrows.** Static topology scoring already captures a large measured gain [L617]. NVIDIA's study finds provisioned bandwidth sufficient [L119]. The open question is how much dynamic signals add over static topology at ≥2:1 oversubscription. That gain is unmeasured.
5. Scale: **Narrows.** Contention is severe on thin links. On cross-DC Ethernet, KV transfer P50 is 248 ms and P99 is 18,883 ms [L614]. But Moonshot's next-generation hybrid model uses only ~13 Gbps of ~100 Gbps cross-DC [L616], and intra-DC RDMA is rarely the limit [L119]. The effect may shrink as KV size shrinks.
6. Oracle: **Open.** The closest bound is ARK's simulated ≤12.9% mean TTFT from fixing routing collisions [L612], which is below C3's 20% p99 target. That bound is from simulation and for path choice, not decode choice.
7. Correctness: **Narrows.** The hard part is scheduling under stale signals, not moving bytes. Transports already handle multi-NIC pooling [L611].
8. Feasibility: **Open** (resource). llm-d's 2-node A3 Ultra setup shows the lower configuration is rentable [L617]. True multi-tier incast still needs 4+ nodes.
9. Relevance: **Survives.** Queueing plus KV transfer make up 77-98% of P95 TTFT on a 2P2D A100 cluster [L615]. Production systems name the problem [L617] [L612].
10. Scoop: **High.** The Google llm-d team names the dynamic version as the next question [L617]. Dynamo is converging on static domains [L618]. NetKV names real-cluster validation as its next step [L120].

Queries run:
- `KV cache transfer prefill decode disaggregation network congestion measured real cluster RDMA oversubscription TTFT 2026`
- `Mooncake transfer engine KVCache transfer bandwidth contention network congestion production Kimi measurement`
- `llm-d prefill decode disaggregation NIXL network benchmark KV transfer latency RoCE InfiniBand results`
- `production prefill-decode disaggregation KV transfer tail latency cross-rack network congestion incident measured 2025 2026 engineering blog`
- `llm-d OR dynamo topology-aware network-aware prefill decode pairing scheduler KV transfer cost scorer issue proposal` (github.com, llm-d.ai, docs.nvidia.com)
- Mooncake IETF 126 slides (full text), PrfaaS v2 HTML, NetKV abstract version history

**Verdict: NARROW** to: "On real RDMA at ≥2:1 uplink oversubscription, does adding live congestion signals (uplink load, CNPs) to decode selection cut p99 TTFT by ≥20% over llm-d's static topology scorer?" Scoop risk is high, and the effect may shrink with smaller-KV models [L616].
