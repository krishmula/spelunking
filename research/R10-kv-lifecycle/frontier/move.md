# Moving and recovering state

First partition the lifecycle by who needs the bytes next. Active decode may consume KV on every step. A returning session consumes a prefix at admission. A split deployment has a deadline between first and second tokens. Migration must preserve live progress. Restart must recover both a reachable tensor and a valid execution context. Logical rollback can invalidate physically intact bytes. These are distinct cost and correctness models.

## Reading the evidence

All sources below are arXiv versions. Date is first submission and v is inspected revision. PDF page counts include the title page. Claims are author-reported, not independently measured. Full texts fetched and searched, with targeted reading of evaluation and appendix passages, not exhaustive audits. Unspecified fields including artifact availability are unverified. U means no author statement extracted. The companion matrix contains all author names.

### [L201] [FlexGen: High-Throughput Generative Inference of Large Language Models with a Single GPU](https://arxiv.org/abs/2303.06865)

Sheng, Ying et al. · 2023/03/13 · [v2](https://arxiv.org/pdf/2303.06865v2)

Schedule blocks across GPU, host and disk to amortize weight traffic over large batches.

- Reported on PDF p1 · “100× higher maximum throughput for OPT-175B”. FlexGen maximum throughput claim.
- Evaluation. GCP T4, OPT-175B, ZeRO-Inference and Accelerate. Appendix p18 Tables 24–25 vary disk at 512 in, 32 out and pad irregular HELM prompts.
- Author limits or future work. U
- Our caution. Throughput-oriented, padding and batch formation can erase benefits on short deadlines.

### [L202] [CacheGen: KV Cache Compression and Streaming for Fast Large Language Model Serving](https://arxiv.org/abs/2310.07240)

Liu, Yuhan et al. · 2023/10/11 · [v6](https://arxiv.org/pdf/2310.07240v6)

Exploit correlated KV with entropy coding and adapt chunk quality to link speed.

- Reported on PDF p2 · “3.2-3.7× faster than the quantization baseline”. CacheGen TTFT advantage at similar reported quality.
- Evaluation. pp8–9 §7, four A40 server, long-context Mistral 7B and Llama 34/70B up to 32k, 662 contexts including LongChat, text and quantized baselines, F1 and perplexity.
- Author limits or future work. §9 p12 incremental refinement. §7.1 p8 excludes OPT and BLOOM for context support.
- Our caution. Decode cost remains on receiving side, quality tolerance required.

### [L203] [DistServe: Disaggregating Prefill and Decoding for Goodput-optimized Large Language Model Serving](https://arxiv.org/abs/2401.09670)

Zhong, Yinmin et al. · 2024/01/18 · [v3](https://arxiv.org/pdf/2401.09670v3)

Split prefill and decode to isolate queue interference and independently place parallel groups.

- Reported on PDF p1 · “7.4× more requests or 12.6× tighter SLO”. DistServe capacity or deadline claim at over 90% attainment.
- Evaluation. §6 p9, 4 nodes × 8 A100 80 GB, NVLink inside, 25 Gbps between, ShareGPT, HumanEval, LongBench. Simulated placement search and §6.4 ablation distinct from cluster runs. p10 comparisons.
- Author limits or future work. p8 failure coupling between decode and prefill instances left open.
- Our caution. Cross-rack placement can shift the bottleneck to transfer, compare SmartGen.

### [L204] [CacheBlend: Fast Large Language Model Serving for RAG with Cached Knowledge Fusion](https://arxiv.org/abs/2405.16444)

Yao, Jiayi et al. · 2024/05/26 · [v3](https://arxiv.org/pdf/2405.16444v3)

Selectively update tokens disturbed by earlier chunks while fetching next layer.

- Reported on PDF p2 · “reduces time-to-first-token (TTFT) by 2.2–3.3×”. CacheBlend TTFT claim over prefix caching.
- Evaluation. §7 pp10–11 Runpod one A40 for Mistral 7B or Yi 34B, two for Llama 70B, NVMe 4.8 GB/s, 2WikiMQA and Musique, full recompute control. Throughput claim 2.8–5× against prefix caching p2.
- Author limits or future work. §9 p13 transformer restriction, Mamba and Griffin deferred.
- Our caution. Faster storage shrinks the window hiding updates, task score cannot ensure faithful state.

### [L205] [Llumnix: Dynamic Scheduling for Large Language Model Serving](https://arxiv.org/abs/2406.03243)

Sun, Biao et al. · 2024/06/05 · [v1](https://arxiv.org/pdf/2406.03243v1)

Precopy running state then move residual to rebalance a cluster.

- Reported on PDF p10 · “2.9× for mean and P99, respectively”. Llumnix reports up to 2.9× P99 improvement.
- Evaluation. §6 p9 ShareGPT and generated mixes, p10 BurstGPT and INFaaS++ on four Alibaba VMs each four PCIe 4 A10, 64 Gb/s, LLaMA 7/30B, same vLLM backend. p13 larger study emulates GPU time with sleeps.
- Author limits or future work. p14 joint global and local scheduling.
- Our caution. Load must persist beyond migration. CPU emulation does not reproduce GPU contention.

### [L206] [InfiniGen: Efficient Generative Inference of Large Language Models with Dynamic KV Cache Management](https://arxiv.org/abs/2406.19707)

Lee, Wonbeom et al. · 2024/06/28 · [v1](https://arxiv.org/pdf/2406.19707v1)

Predict relevant keys from partial computation to avoid full CPU fetch.

- Reported on PDF p1 · “up to 3.00× compared to prior KV cache management methods”. InfiniGen performance claim.
- Evaluation. p9 one RTX A6000 48 GB via PCIe 3 x16, Llama2 7/13B among models, COPA, PIQA, WikiText-2, PTB. p5 compares H2O and optimal selection.
- Author limits or future work. U
- Our caution. Equal fetch counts across heads can hide a diffuse head. Predictor cost matters when links improve.

### [L207] [Preble: Efficient Distributed Prompt Scheduling for LLM Serving](https://arxiv.org/abs/2407.00023)

Srivatsa, Vikranth et al. · 2024/05/08 · [v2](https://arxiv.org/pdf/2407.00023v2)

Route shared prompts toward existing state while spreading load.

- Reported on PDF p1 · “2× to 10× on p99 latency”. Preble tail claim.
- Evaluation. p8 Mistral 7B, Llama-3 70B, two servers of two GPUs or eight H100 on one server, distributed SGLang and vLLM with round robin. p1 real requests and arrivals.
- Author limits or future work. U
- Our caution. Replication dilutes locality. Round robin misses shape-aware scheduling.

### [L208] [Mooncake: A KVCache-centric Disaggregated Architecture for LLM Serving](https://arxiv.org/abs/2407.00079)

Qin, Ruoyu et al. · 2024/06/24 · [v5](https://arxiv.org/pdf/2407.00079v5)

Pool CPU, DRAM and SSD across disaggregated instances, reject predicted overload.

- Reported on PDF p1 · “Under real workloads, Mooncake’s innovative architecture enables Kimi to handle 75% more requests”. Mooncake production claim.
- Evaluation. p15 LLaMA2-70B architecture dummy, eight A800 per node, NVLink and RDMA up to 800 Gbps, vLLM. p1 up to 525% increase is simulated.
- Author limits or future work. p14 request prediction, §10 p18 heterogeneous accelerators.
- Our caution. Dummy and private deployment claims have different reproducibility.

### [L209] [LMCache: An Efficient KV Cache Layer for Enterprise-Scale LLM Inference](https://arxiv.org/abs/2510.09665)

Liu, Yuhan et al. · 2025/10/08 · [v2](https://arxiv.org/pdf/2510.09665v2)

Make KV reusable outside the engine through a common external cache layer.

- Reported on PDF p1 · “up to 15× improvement in throughput”. LMCache with vLLM throughput claim.
- Evaluation. pp10–11 Llama 3.1 8/70B, Qwen2.5 Coder 32B among models, LongBench and random prompts, eight H100 server using model-dependent subset, remote CPU backend also studied.
- Author limits or future work. U
- Our caution. Backend choice matters. KVStream shows sparse reuse can reverse relative advantage of further storage tuning.

### [L210] [GhostServe: A Lightweight Checkpointing System in the Shadow for Fault-Tolerant LLM Serving](https://arxiv.org/abs/2605.00831)

Jayakody, Shakya et al. · 2026/03/26 · [v1](https://arxiv.org/pdf/2605.00831v1)

Erasure redundancy for KV to avoid replay from scratch.

- Reported on PDF p12 · “the underlying parallelism topology remains static”. GhostServe recovery boundary.
- Evaluation. pp8–9 eight H200 NVLink cluster, Llama-3 8/70B, GPT-OSS 20/120B, DeepSeek-R1 32B, SGLang base and asynchronous checkpoint comparison. p1 up to 2.7× checkpoint and 2.1× recovery gain for a single batch.
- Author limits or future work. p12 topology-aware communication and remote durability, static runtime graph.
- Our caution. Restored bytes need a working communication group and surviving shard placement.

### [L211] [SmartGen: Seamless Disaggregated LLM Inference with Selective KV Cache Transfer](https://arxiv.org/abs/2607.28150)

Luo, Xuchuan et al. · 2026/07/30 · [v1](https://arxiv.org/pdf/2607.28150v1)

Profile proactive subset, fetch on demand and fill remainder speculatively.

- Reported on PDF p1 · “reduces time-to-second-token by up to 4.3×”. SmartGen gain over full transfer.
- Evaluation. pp1,8,10–11 Alibaba L20 15–32 Gbps, Llama and Qwen, 48k example at 25 Gbps, batch 1–6 sweep, full, partial and HACK controls, LongBench accuracy Fig17.
- Author limits or future work. p10 first two layers and selection metadata still cost transfer.
- Our caution. Early token gain can coexist with later congestion. Track second token separately.

### [L212] [Aborted but Not Forgotten: KV-Cache Retention Breaks Rollback Consistency in Language Agents](https://arxiv.org/abs/2608.15939)

Zhang, Guijia et al. · 2026/08/16 · [v1](https://arxiv.org/pdf/2608.15939v1)

Contrast identical fed tokens with stale state versus rebuild from committed bytes.

- Reported on PDF p6 · “retained KV of the aborted branch”. Rollback audit deliberately retains aborted state.
- Evaluation. Table 1 p6 seven families × three vehicles × three strengths, deterministic controls, appendix H p17 Transformers DynamicCache torch 2.6.0+cu124 one H100. p10 matched controls 25/25 to 0/25.
- Author limits or future work. p8 cross-engine rewind versus prefill and alignment attribution deferred.
- Our caution. Distinguish index correctness from committed branch semantics. Controlled failure injection cannot estimate incidence.

### [L213] [Bridging LLM Serving and CXL-SSDs with Chunk-Aware KV Cache Management](https://arxiv.org/abs/2609.26828)

Chung, Hyunsun et al. · 2026/09/20 · [v1](https://arxiv.org/pdf/2609.26828v1)

Match chunk and flash granularity, prefetch windows before admission.

- Reported on PDF p1 · “a stock CXL-SSD remains about 3× slower than local DRAM”. Reported stock emulation penalty.
- Evaluation. pp2,7–9 modified NVMeVirt checked against Cylon emulator, vLLM LMCache, five GQA models, stock, NVMe and DRAM comparisons, p1 up to 2.6× average TTFT improvement with asynchronous prefetch.
- Author limits or future work. U
- Our caution. NAND emulation and NUMA mapping can change queue behavior.

### [L214] [SARP: An On-SSD Index for KVCache with Fast Prefix Matching and Recovery](https://arxiv.org/abs/2610.26849)

Kong, Jun et al. · 2026/10/19 · [v1](https://arxiv.org/pdf/2610.26849v1)

Persist SSD prefix index with compact routing directory to avoid full rebuild.

- Reported on PDF p1 · “SARP recovers 8.0× to 77.5× faster”. SARP index recovery over memory index controls.
- Evaluation. p9 §6 one dual Xeon 6330 server, 751 GiB, 2 TB Samsung 980 PRO XFS, DRAM-BlockHash and RocksDB SSD-BlockHash. Four chat and agent workloads, p1 0.0030–0.029% fewer tokens reused versus exact.
- Author limits or future work. U
- Our caution. Index restart, tensor availability and generation recovery are separate clocks.

### [L215] [SARIA: Persistence-Aware KV Caching with Coordinated DRAM--SSD Reload for LLM Agents](https://arxiv.org/abs/2610.31169)

Li, Hui et al. · 2026/10/22 · [v1](https://arxiv.org/pdf/2610.31169v1)

Select admission for persistence, promote useful hits and coordinate reads across tiers.

- Reported on PDF p1 · “reduces SSD writes by 57.1–58.9%”. SARIA writes versus full duplication.
- Evaluation. p8 RTX PRO 6000 96 GB plus two PCIe 5 NVMe, Qwen3 8B and hybrid Qwen3.5 9B, A30 secondary. LMCache+, GDS-only, duplication ablation. p1 mean TTFT down 42.3–79.7% versus DRAM-only.
- Author limits or future work. U
- Our caution. Different denominators for speed and wear. Verify physical writes, not only application bytes.

### [L216] [KVStream: Adaptive Parallel Storage Management for KV Caching in Large-Scale LLM Serving](https://arxiv.org/abs/2610.31827)

Maurya, Avinash et al. · 2026/10/22 · [v1](https://arxiv.org/pdf/2610.31827v1)

Parallelize hierarchical reads to fill shallow queues and overlap movement.

- Reported on PDF p2 · “0.81× when reuse is sparse”. KVStream reports a slowdown.
- Evaluation. §6.1 p8 two HPC platforms, two NVMe RAID0 plus VAST or Lustre, vLLM 0.15.0 LMCache 0.3.14, 14–110B. p1 up to 128 GPUs, 1.49× offline throughput and up to 6.1× lower mean TTFT under bursts over LMCache.
- Author limits or future work. p2 scope 81–96% prompt hits in target data, near parity when host contains reuse.
- Our caution. Need misses in host memory that hit storage. More I/O can waste service capacity.

### [L217] [A Flat KV Cache Storage Architecture for LLM Serving](https://arxiv.org/abs/2610.38355)

Huang, Xin et al. · 2026/10/28 · [v2](https://arxiv.org/pdf/2610.38355v2)

Treat DRAM and SSD as peers, separate queues and direct coalesced reads into GPU.

- Reported on PDF p1 · “reduces mean TTFT near the baselines’ latency knees by 1.40×–2.42×”. FlatCake comparison near saturation.
- Evaluation. p8 DeepSeek-V4-Flash hybrid 284B on B200, Claude Code, Bailian Coder, Mooncake Conversation traces. Fig13 p11 Llama 3.1 70B four A100, 8k–128k.
- Author limits or future work. U
- Our caution. A shifted saturation point can dominate fixed-rate comparison. Report accepted load and TPOT.

### [L218] [ARK: Avoiding Routing Collisions for KV Cache Transfer in Disaggregated LLM Inference](https://arxiv.org/abs/2610.41160)

Lin, Hung-Chun et al. · 2026/10/30 · [v1](https://arxiv.org/pdf/2610.41160v1)

Choose paths for large transfers to avoid colliding on spines.

- Reported on PDF p1 · “Packet-level RDMA simulations show that ARK reduces mean and P95 FCT”. ARK packet simulation.
- Evaluation. p5 simulated Llama-3 8B H100 profiles, two groups of eight, 2:1 oversubscription, Zipf 0.7 mean about 13.3k, random endpoints, ECMP issue. p1 up to 34% P95 flow and 12.9% mean TTFT reduction.
- Author limits or future work. U
- Our caution. Cache affinity violates independent endpoint assumption. End-to-end and flow metrics differ.

### [L219] [Rethinking KV Cache Eviction for Agentic LLM Serving](https://arxiv.org/abs/2611.00391)

Fan, Jiakun et al. · 2026/10/30 · [v2](https://arxiv.org/pdf/2611.00391v2)

Evict early positions with cheaper attention replay and restore only holes.

- Reported on PDF p1 · “recompute only missing segments while preserving reuse of the cached suffix”. Penelope retains suffix.
- Evaluation. Real agent traces p1, pp6–7 H100 and A100, Qwen3 8/32/235B on 1/4/8 GPUs, 128k extended or 256k native. SGLang c36a10aa LRU write-back, matched CPU budget, tool waits replayed. p1 up to 76% lower mean TTFT and 60% lower job time with CPU tier.
- Author limits or future work. U
- Our caution. Requires dependencies for missing segments to remain reconstructible. Recurrent state needs a different cost model.

### [L220] [ServiceDebt:Request-Shape-Aware Routing for Prefix-Cached Distributed LLM Serving](https://arxiv.org/abs/2612.15521)

Luo, Dihong et al. · 2026/08/25 · [v1](https://arxiv.org/pdf/2612.15521v1)

Account for request shape in remaining service, fall back to token pressure outside calibration.

- Reported on PDF p1 · “reduces p95/p99 TTFT by 8.7/8.6%”. ServiceDebt closed-loop claim at six requests per second.
- Evaluation. pp7–8 vLLM Qwen3 8B BF16 16k two A100 80 GB replicas, additional four and 4B tests. Tuned DualMap and token pressure, Preble-E2 composition p1. p1 P95 end-to-end down 14%.
- Author limits or future work. p8 points to Appendix C.2 for reproduction boundaries.
- Our caution. Calibration under remote stalls may drift even for identical shape.

### [L221] [Reducing KV Cache Restoration Stalls in LLM Serving](https://arxiv.org/abs/2612.29939)

Choi, Hyunmok et al. · 2026/12/18 · [v1](https://arxiv.org/pdf/2612.29939v1)

Separate small model inputs from bulk DMA, aggregate and scatter on GPU.

- Reported on PDF p1 · “mean TTFT by 15%–96%”. Perry restoration latency gains.
- Evaluation. pp3–5 vLLM and Strata paths, Qwen2.5 7B 10–50 req/s, Phi-3 14B two H100 340 GB host cache 8–24 req/s. p1 mean end-to-end down 5–92%.
- Author limits or future work. U
- Our caution. DMA queue priority, CPU submissions and SM contention can differ even at fixed byte count.

## Incident and design index

GitHub issue bodies via REST, status at retrieval. Reports are leads, no reproduction or fix audit.

- [L222] https://github.com/LMCache/LMCache/issues/5350 (open) · LMCache 0.5.5 reporter describes missed L2 store.
- [L223] https://github.com/vllm-project/vllm/issues/55181 (open) · Reported P2P failure bypassing recompute.
- [L224] https://github.com/vllm-project/vllm/issues/52234 (open) · Reported failed HMA receive with invalid output.
- [L225] https://github.com/vllm-project/vllm/issues/59872 (open) · Aborted pull pinning reported.
- [L226] https://github.com/vllm-project/vllm/issues/19329 (closed) · Selective failure replay proposed.
- [L227] https://github.com/ai-dynamo/dynamo/issues/13044 (open) · Persistent publication proposal.
- [L228] https://github.com/ai-dynamo/dynamo/issues/16194 (open) · Reporter finds affinity wins on two replica case.
- [L21] https://github.com/vllm-project/vllm/issues/59971 (open) · Single peer implicated in repeated pinning.
- [L230] https://github.com/vllm-project/vllm/issues/69137 (open) · Reporter identifies directional completion ambiguity.
- [L231] https://github.com/sgl-project/sglang/issues/44369 (closed) · SGLang report of nonterminal waits.
- [L232] https://github.com/vllm-project/vllm/issues/59382 (closed) · MoRIIO delayed-release RFC.
- [L233] https://github.com/vllm-project/vllm/pull/59874 (open) · NIXL pull timeout PR retains live destinations.
- [L234] https://github.com/vllm-project/vllm/issues/49545 (open) · Separate replay blocks and configurable quarantine cap proposed.

## Why recovery needs three different clocks

- [L235] vLLM NIXL lease design, Motivation. A short initial prefill lease (30 s default in this revision) renewed by queued or active decode prevents an eight-minute fixed hold on dead clients while preserving slow clients. This answers how long to retain the source.
- [L236] Nishtala et al., NSDI 2013, Leases, PDF p4. Rate-limiting refill rights per key reduced peak database reads on a selected set of herd-prone keys over a week from 17k/s to 1.3k/s. Use this to coalesce replays. A cache server can refuse a stale set. An already issued device write may bypass such a check.
- [L225,L21] are related descriptions of one failure class. The latter reports a production decode engine reaching about 97% occupancy, TP2 decode against eight prefill ranks, 16 reads per request. One stuck endpoint can repeatedly immobilize whole allocations. Count peer-specific exposure and aggregate stranded block-seconds. Do not infer fleet frequency.
- [L232,L233] separate the request deadline from the last possible physical write. [L234] already proposes a bounded quarantine, disjoint replay allocation and ignoring late results. Reject broad novelty. [L230] reports a crash class and expressly disclaims visible silent corruption after about 30 follow-up attempts using a small Qwen model and T4. [L224] describes a different path, a failed receive on two B200 with Gemma 4 and 128/64 block sizes. Invalid output after a failed load and a later write corrupting newly assigned blocks require different evidence.
- [L210,L214,L227] concern restoring redundant tensor content, rebuilding lookup metadata and assigning a routable owner respectively. None of those facts alone establishes the semantic validity of a resumed branch [L212]. Verify committed tokens, position mapping, model revision and ownership generation before making a recovered prefix reusable.

## Which bottleneck changes the decision

Let B be bytes after packing. A lower bound on fetch time is the largest B divided by sustained bandwidth across shared stages, plus unavoidable serial setup. Add queuing, destination allocation, conversion and any uncovered residual work to estimate actual critical-path cost. Compare with local replay at the same batch size and cache pressure. Compression only saves the exposed portion. Search both sides of the crossover by varying reuse distance, burstiness and fan-in independently.

|Condition|Expected effect and control|
|---|---|
|No host spill or sparse reuse|Little useful SSD traffic. [L216] reports 0.98–1.05× when host capacity or arrival order suffices and 0.81× at sparse reuse. Compare replay and bypass.|
|Tier overload near capacity|Direct storage can avoid repeated host admission [L217]. Compare calibrated queue separation and read amplification at fixed accepted load. Account for physical wear separately [L215].|
|GPU restore bottleneck|Holding bytes constant can still change first-token stalls via CPU submission, DMA and SM occupancy [L221]. Compare aggregation alone before codec work.|
|Slow split handoff|Moving a subset first [L211] and routing entire flows [L218] change different clocks. Measure second token, late stalls and total network bytes alongside TTFT.|
|Returning agent|Prefix hit count hides which segments were replayed [L219]. Hard and soft affinity reportedly cut resumed P95 TTFT from about 285 to 48–49 ms in one synchronized two-replica test [L228], so both must compete against shape-aware routing [L220].|
|Speculative asynchronous spill|A predicted hit may never have been stored. [L222] reports roughly 19% persistent partial hits in one workload. Establish write completion and payload presence before tuning replacement.|

## Search trail and limits

Initial queries combined KV cache with disaggregated transfer recompute, failure recovery replication, CXL-SSD, remote memory, tiering and cache-aware routing. Followed DistServe into ARK, Preble into ServiceDebt, LMCache into KVStream and SARP's contrasts with snapshot recovery. Looked for stale KV events, corrupted receives, abort races and retention on Dynamo, SGLang, LMCache and vLLM. Followed #59872 references to #59382 and #49545 and checked #59874. Second round on lease renewal and cancellation changed the novelty assessment. This is citation and implementation sampling, not a saturation claim. No run, code-path validation, provider incident-rate data, transport guarantee audit or independent replication. GitHub states are snapshots. A broad RAG review returned by an ID lookup was off target and excluded. Further search should inspect merged fixes, provider-specific completion guarantees and work on connection-level circuit breakers before considering any proposal.

Artifact leads from PDF text, not verified downloads, include CacheGen [L202], DistServe [L203], Llumnix [L205], Preble [L207], Mooncake [L208] and LMCache [L209]. The presence of a repository reference does not establish reproducibility of the tested revision.

|Paper|Repository cited by the paper|What to pin before replication|
|---|---|---|
|L202|[CacheGen](https://github.com/UChi-JCL/CacheGen)|Context sets, codec revision, bandwidth trace|
|L203|[DistServe](https://github.com/LLMServe/DistServe)|Planner inputs, low node-affinity placement, SLO thresholds|
|L205|[Llumnix](https://github.com/AlibabaPAI/llumnix)|Engine version, priority mix, whether GPU execution is emulated|
|L207|[Preble](https://github.com/WukLab/preble)|Routing weights, prompt order, warm state|
|L208|[Mooncake](https://github.com/kvcache-ai/Mooncake)|Distinguish dummy workload from Kimi traffic|
|L209|[LMCache](https://github.com/LMCache/LMCache)|Engine connector revision, transfer path and storage backend|

### Open characterization question

For equal numbers of delayed transfers and equal aggregate byte volume, how much worse is a persistent bottleneck on one rank pair than uniformly scattered delay? Match prompt mix and arrival process. Compare no intervention, immediate peer avoidance, whole-replica drain, fixed quarantine capacity with fallback and restart including cold prefixes. First derive an upper bound using an oracle that avoids future stalls with full rerouting cost. Stop if simple peer avoidance matches it or failures are too rare to change SLO attainment. This is a lead for adversarial search, not a claim of novelty. A replay may establish sensitivity but cannot demonstrate safe memory reuse. The latter needs transport-specific proof and actual device completion checks.
