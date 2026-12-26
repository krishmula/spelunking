# R13 · T-04 · Workloads and measurement validity

**The public evidence supports testing whether useful work was ready. It cannot assign a fraction of fleet GPU time to recoverable idle time.** The most accessible large trace [W4, W19] records API calls. The strongest control for replay [W21] requires information absent from that trace. Combining their headline results would silently assume that equal token counts imply equal GPU work.

Independent discovery on 2026-12-25. Local W identifiers refer to traces.tsv. I opened the arXiv records and fetched full PDFs for W1–W18 and W21–W22, plus the repository and issue pages for W19–W20. Years identify arXiv submission or repository publication. Preprint identifies the version consulted. No prior R or E records, dataset downloads, artifact builds or experiments. Availability claims below distinguish paper statements from repository inspection.

## Taxonomy and evidence needed

| Observation | Alternative explanation | What would distinguish it |
|---|---|---|
| Requests are sparse | No work exists, or dependent calls await tools | Record ready, issued, admitted and completed times separately. Preserve session dependencies [W6, W8, W21]. |
| Long-lived KV occupies memory | Other sessions can compute during the gap | Count displaced ready work and recomputation under an expiry baseline [W1]. |
| A busy replica has a long queue | Another replica may lack the prefix, memory, or compatible model | Compare joint load and locality routing with least outstanding work at equal capacity [W4, W15]. |
| Similar total GPU work, different completion times | Expert imbalance or synchronization sets the critical path | Compare maximum rank time with summed kernel time and full phase duration [W21]. |
| A faster system reports more tokens | It may generate longer answers, abandon work or deliver tokens in bursts | Track task success, visible completion, streaming gaps, failures and useful completions per GPU-second [W3, W10, W16, W17]. |
| Latency rises sharply | Generator delay, unstable queues or unequal defaults | Record intended and actual send times, server admission, queue growth and drain. Match configuration and sweep offered load [W2, W18]. |

**Counterfactual bound.** On a fixed dependency graph, set only the suspected removable intervals to zero and recompute the longest path with unchanged release constraints. Dividing the resulting reduction by original completion time bounds that fixed graph's gain if every targeted delay could disappear. Parallel waits cannot be summed. This bound excludes changed arrivals, routing, task choices and cross-session queue feedback. For reclaimable capacity, separately intersect free intervals with eligible ready work, respecting memory, placement and isolation. An API trace alone supplies neither intersection. Instruction efficiency requires device counters and a timeline connected to requests. Token rates alone cannot distinguish stalled instructions, a short batch or an empty queue.

## Full reviews

### [W1] KV residency between agent calls

- **Measurement.** §§2.2–2.4 and 3 characterize over 121 million Microsoft M365 calls across Deep Research, Enterprise Assistant, Coding Agent and Enterprise Chat. Windows span late June to early August 2026. Endpoint cache counts are observed. §§4.1–4.4 convert tokens to bytes using a Llama-2-70B layout and compare with an 80 GB H100. The deployed models are confidential.
- **Comparisons.** Figures 9–10 and §§5.1–5.4 distinguish placement from capacity. Same-deployment continuation reuse averages 88.9% versus 29.0% after a deployment change for Deep Research. A one-hour expiry takes the modeled peak from 501.8 to 140.8 TB while call reconstruction moves from 4.07% to 4.53%. At one tenth of peak-hour demand, LRU, furthest-next-use and int4 demotion reconstruct 62.9%, 31.1% and 13.6% of calls respectively. Furthest-next-use is a heuristic with variable sizes. Demotion changes the storage budget per object.
- **Limits and future work.** §§5.3, 5.7 and 6 omit conversion and transfer cost from the hit accounting. Placement labels can hide finer routing. Authors call for common residency accounting and quality-aware retention. AgenticTraceSim and replay are planned. Enterprise telemetry is private.
- **Assessment.** The 5.6% duty figure concerns inference during state retention. Multiplexing may keep the device busy throughout. First compare expiry and sticky routing, then count the tokens and critical-path seconds reconstructed per displaced request. A call-weighted miss can hide a very expensive long session.

### [W8] Reproducing agent load across deployments

- **Design.** §§3–4, Appendix p. 22 and §7 compare captured sessions, live repeats, replay and synthetic stress. Per-session ratios aggregate each run's own turns, including cached input and reasoning output. The p95 input ratio stays within 1.18× under replay versus up to 4.98× live. This is a comparison with a recording, not a percentile of device time.
- **Hardware and baselines.** §7 and Fig. 11 use DeepSeek-V4.1-Flash-1017 on eight H200s with vLLM, expert parallelism and speculative decoding. Python statement coverage distinguishes paths unique to each workload family. Table 12 pairs a restore path with actual transfer counters. The separate four-MoE llm-d case study on H100/H200 compares public traces with target-model captures. Captures reach roughly 60% of public-trace throughput at about half the number of simultaneous requests at the optimum.
- **Limits and artifacts.** §7.5 and Appendix D.3 caution that statement coverage misses behavioral differences. The conclusion leaves large-scale synthetic validation open. Authors report a trace release and contributions to Inference Perf. The case study changes workload composition, so the ratio cannot be applied as a correction factor elsewhere.
- **Assessment.** This is a strong control for repeatable input volume. A replay can preserve volume while changing expert traffic or KV affinity [W21]. Require both a fixed replay and live task outcomes before attributing a throughput change to a scheduling improvement.

### [W16] Reasoning can reverse the choice of metric

- **Design.** §§3–4, Appendix F and §9 compare conventional and reasoning models including DeepSeek-R1-Distill-Qwen at 7B, 14B and 32B on tasks including Math500 and GPQA. Engines include vLLM 0.8.1 and SGLang 0.4.6.post1. The paper lists RTX 4090 24 GB, RTX A6000 48 GB and A100 PCIe 40 GB. It scores task accuracy, tokens/s, completion time and first visible token latency under hidden reasoning.
- **Negative results.** §§5.2–5.4 and Appendix J compare KV precision, prefix caching on/off and n-gram speculation against ordinary decoding. Figure 11 and Observation 5.4 report improved running time alongside lower throughput and worse first visible token latency. The speculative arm uses vLLM with n-gram matching. This cannot establish the result for learned drafts.
- **Limits and artifacts.** §6 replaces synchronized batches with Gamma arrivals generated in Serve-Pref. This checks sensitivity to burstiness, with no production session graph. §5 leaves the reversal for small models open. §9 gives public dataset pointers and environment details. Suite availability was not independently established.
- **Assessment.** Separate hidden and visible tokens and match accuracy. A longer reasoning path both occupies a batch slot and changes what the end user sees. Use client-conditioned reasoning lengths [W5] before extrapolating to a service. A faster isolated decode step cannot settle this comparison.

### [W18] Reproducing an apparent engine advantage

- **Controls.** §§3.3–3.5 and 5 deploy vLLM 0.6.3 and SGLang 0.4.1 with Llama-3.1-8B-Instruct BF16, 16,384-token context, prefix caching and one L4 24 GB per deployment. A seeded graph simulates tool delay and shared prefixes. SGLang keeps the same configuration across campaigns. The matched arm enables a 2,048-token chunk budget for vLLM as well.
- **Results.** §§6.1–6.5 and 7 separate capacity, median TTFT and tail TTFT. Matching removes 78% of the largest capacity gap and 30–67% of latency gaps. Near saturation a 4.4% throughput deficit suffices in a fluid queue model to produce a 12× median TTFT gap. At equal throughput a 2.4–6.4× p95 advantage remains for SGLang.
- **Limits and artifacts.** §§9.3 and 11 explicitly exclude modern default equivalence. Authors propose matching memory and attention kernels, forcing FCFS, repeating the sharing sweep and checking current releases. The artifact appendix on pp. 28–29 points to FaizanAnwar01/llm-serving-config-eval and notes gated model access.
- **Assessment.** This is a controlled re-evaluation of a comparison, with a queue model reproducing the effect. It does not independently replicate every result of either engine's original paper. Record effective settings, drain and run duration, then measure stable load below saturation. Ordering remains a hypothesis until varied independently.

### [W21] Token identity changes the critical path

- **Mechanism.** §§3.1–3.3 replay dependencies and force recorded output tokens with optional expert choices and tool delays. Each engine retains scheduling freedom. §4 uses Qwen3.6-35B-A3B in vLLM on Astropy and SymPy tasks. Figure 3 uses 50 complete runs per condition. The paper specifies two-rank comparisons and CPU DRAM expert offload via UVA. I could not verify an accelerator SKU or public code release in the paper.
- **Comparisons.** §§4.1–4.2 compare greedy execution and trace replay, then random tokens at matched lengths against recorded tokens. At batch 32, summed prefill kernel time across ranks differs by under 0.4% yet the slowest rank takes 1.54× as long and full prefill 1.18×. With two-way tensor parallelism and expert parallelism disabled, the random-token decode kernel ratio falls to 0.84 at batch 32. Figure 5 separates fused MoE timing over 40 layers from whole phases.
- **Limits and future scope.** §6 excludes speculation's proposal and acceptance path. Fixed trajectories cannot validate quality changes or tool contention. §4.3 studies compatible smaller models, which can carry a trajectory without demonstrating equivalent resource pressure.
- **Assessment.** A random-token control can bias prefill and decode in opposite directions. Use recorded tokens for a scheduler comparison. If expert placement or routing itself changes, forcing routes may eliminate the intended benefit. Report free routing alongside fixed logical assignments and retain live evaluation for quality.

## Additional paper checks

| Evidence and pin | Finding and limitation for R13 |
|---|---|
| [W2] §5 and Appendix A.2 | Single-process versus distributed load generation against llm-d-inference-sim with fixed random lengths isolates client queueing. Recheck against server timestamps before diagnosing GPU saturation. |
| [W3] §§3–4, Fig. 3 | ShareGPT4 at 0.25 requests/s, Llama-3 70B on four H100s. Speculation improves median TPOT but p99 worsens by 1.16× against autoregressive decoding. Draft prefill also affects TTFT. One load point cannot predict saturation. |
| [W4, W19] §§3–5, 6.3.1 and 7, repository Dataset | Chutes exposes 6.12 billion invocations, 9,174 models, timing, instance, user, lengths and cache data. The repository links Parquet and simulation scripts. User hashing rotates every three months. Session reconstruction and cache simulation require assumptions. Split by time and retain rotation boundaries. |
| [W5] Table 1, §§3.3 and 5, Fig. 13 | One-week samples include 14M DeepSeek-R1 and 4.8M distilled requests. Reasoning and answer lengths covary, with a bimodal ratio. ServeGen's per-client generator beats naive sizing in its example. Marginals alone lose this dependence. |
| [W6] §§3–5, Fig. 9 | Two weeks, 11.7M requests on a platform backed by over 10,000 GPUs. Only 0.225% of logical sibling pairs overlap in service. Distinguish launch times, dependencies and queueing before proposing work stealing. |
| [W7] §§3–5 | AgentSysBench instruments ten applications. Non-model work dominates five. Application latency can stay high after device optimization. Application count gives no fleet traffic weights. |
| [W9] §§3–4 | BurstGPT provides raw and cleaned regional Azure data plus BurstGPT-Perf. Compare the two treatments of failures under the same arrivals. An API failure lacks a device-level cause. |
| [W10, W11] §§3.2–4.3 and §§3–4 respectively | Smooth goodput addresses abandonment and delayed delivery. Etalon's fluidity index checks streaming consistency. Pair with task completion for tool consumers that wait for complete arguments. |
| [W12] §§3.2–3.3, 4.2–4.3, Fig. 6 | ServeTwin reports 3.6% mean frontier error for InferenceX versus 9.9% for a multi-turn LMBenchmark comparison. Calibrated reproduction helps screen hypotheses. It cannot validate a new tail mechanism without held-out hardware. |
| [W13] §§3–4 and abstract | Five engines with fixed weights, decoding parameters and hardware still disagree on outputs. Log engine version, generated lengths and task scores. No direct estimate of lost GPU capacity. |
| [W14] §§4.2 and 5.1 | Alibaba describes shared execution and state protection. Completion dependencies can make a seemingly idle resource unavailable. No public per-request failure timeline established here. |
| [W15] §§3–4 | Preble couples distributed cache reuse to load balancing. A routing proposal must compare against joint placement, alongside simple affinity and queue length. Prompt overlap alone misses tool waits. |
| [W17] §§4.2–4.3 and 5.3–5.4 | Compression re-evaluation on A6000 with H800 checks, ShareGPT and LongBench analyses. Compare throughput, length drift and individual failures against uncompressed inference. Paper links LLMkvsys/rethink-kv-compression. Fewer bytes can cost more completion time. |
| [W20] issue 60414, proposed denominator | vLLM discussion counts failed attempts as misses and excludes warmup. Record all three counts directly. A feature proposal cannot establish installed behavior. |
| [W22] §§3–6 | XPerf traces dependencies, prototypes token enforcement in vLLM and evaluates eight applications with H100 NVL hardware. Recorded tool durations omit resource contention. Authors propose capturing tool arguments and announce release intent. Check availability before relying on it. |

## Catalog coverage and search limits

- **Investigated.** L-04 scheduling and admission, L-05 caching, L-08 speculation, L-10 load balancing and elasticity, L-13 backpressure and queueing. Controls above directly challenge simple performance claims. Elasticity across fleet changes has weaker evidence than routing.
- **Checked briefly.** L-02 live migration, L-03 preemption and recovery, L-06 disaggregation, L-07 leases and reservations, L-09 work stealing, L-11 isolation and multi-tenancy, L-12 consistency and ownership transfer, L-16 hardware-aware placement. Placement changes [W1], restore [W8], eligibility [W6], tenant identity [W19], completion dependencies [W14] and replay [W12, W21] provide constraints. No measured migration, recovery, fairness or ownership protocol comparison here.
- **Unresolved.** L-01 checkpoint/restart, L-14 fault tolerance, L-15 topology changes and L-17 power/capacity constraints lack linked checkpoint, fault, membership or power telemetry in the inspected public schema. Failure counts and HBM estimates cover only part of these questions. No rejection follows.

Search families used on the public web, followed by primary-page and full-text checks, included the following.

- `LLM inference production traces 2026 agentic workloads traces arxiv`, `production reasoning traces LLM inference Azure Mooncake BurstGPT 2026 arxiv`, `site:arxiv.org production LLM traces Qwen Alibaba inference workloads snowflake`
- `LLM inference benchmark validity misleading serving metrics reproduction reproducibility negative results arxiv`, `site:arxiv.org inference serving performance benchmarks goodput evaluation metrics fluidity trace open loop`
- `site:arxiv.org "reproducing" vLLM serving replication study PagedAttention reproduction`, `site:arxiv.org serving LLM "negative results" scheduling benchmarking vLLM latency performance`
- `site:arxiv.org "Reasoning Language Model Inference Serving Unveiled"`, `site:arxiv.org "Rethinking Key-Value Cache Compression Techniques" serving`, `site:arxiv.org AgentReplay XPerf token replay benchmark serving agentic performance`
- `site:github.com/vllm-project/vllm/issues benchmark serve wrong metrics TTFT output tokens`, then direct inspection of the Chutes repository linked by [W4].

The reproduction evidence covers replay fidelity, simulator validation, metric reversals and controlled re-evaluation. I did not verify a clean-room replication of the original PagedAttention throughput study. No claim of novelty or comprehensive publication coverage follows from this search.
