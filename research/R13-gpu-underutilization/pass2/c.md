**All three are MEASURE-FIRST. C2 has the strongest remaining question.** C1 needs a decision-loss study. C3 needs evidence that host submission remains on the critical path under graph replay. No experiments ran.

## C1 · Larger safe chunks

**Shortest rejection.** Exact lookup already solves the scheduling problem for a measured state. A kernel timing reversal establishes no useful scheduling gain unless it survives dispatch tuning and changes enough admission decisions.

| Attack | Outcome |
|---|---|
| 1. Novelty | Narrows. L6 already profiles the relevant table. Quantify loss from enforcing monotonicity. |
| 2. Adjacent | Narrows. L58 supplies bucket tuning. Exact lookup needs no new primitive. |
| 3. Combination | Open. Establish that a reversal changes a deadline-constrained decision. |
| 4. Simplicity | Open. Compare aligned lookup, padding and separate attention calls [N1]. |
| 5. Scale | Open. Sweep active decodes and context distributions. N1 demonstrates shape sensitivity. |
| 6. Oracle | Open. Replay exact feasible choices against cumulative maxima at identical profiling cost. |
| 7. Correctness | Open. Check output equivalence under changed splitting and padding. |
| 8. Feasibility | Open. Local screening possible. CUDA access uncertain. |
| 9. Relevance | Narrows. N1 establishes mixed-batch dispatch costs, without establishing reversals. |
| 10. Scoop | Narrows. Upstream attention dispatch changes could remove the effect [N1]. |

**Reversal evidence.** Independent repeats show disconnected safe sets after tuning, with at least 5% compliant goodput improvement on held-out workloads. Explain which hardware and workload properties predict the loss.

**Compute.** M5, 16 GiB can screen successive work. Lower-resource validation needs one CUDA GPU fitting the model and mixed batch. Ideally two GPU generations, one device each, 80 GiB class and 128 GiB host RAM per node. No network requirement. Estimate 10–50 GPU-hours for selected shapes and 50–200 for workload replay, highly dependent on tail sampling. Access unconfirmed.

## C2 · Healthy receiver interference

**Shortest rejection.** Dual-memory scheduling already formalizes prefill memory held until decode admission [N2]. The remaining contribution must demonstrate that destination-specific exclusive bytes and residual hold times reveal something ordinary admission credits miss.

The permit question is partly resolved. [L47](https://raw.githubusercontent.com/vllm-project/router/main/docs/program_scheduling/pd-program-scheduling.md) releases the permit after the prefill body ends. [L37](https://raw.githubusercontent.com/vllm-project/vllm/main/docs/design/nixl_kv_cache_lease.md) requires retaining blocks until the receiver reads them. The documented permit therefore does not bound the entire retention interval.

| Attack | Outcome |
|---|---|
| 1. Novelty | Narrows. N2 already models coupled memory occupancy. Retain cross-destination interference and exclusive pins. |
| 2. Adjacent | Open. Compare per-destination outstanding-byte credits with predictive rejection. |
| 3. Combination | Narrows. Show equal receiver queue loads can impose different marginal source costs. |
| 4. Simplicity | Open. Hold credits through transfer completion, then compare static and adaptive caps. |
| 5. Scale | Open. Add alternate prefill routes and heterogeneous prompt lengths. |
| 6. Oracle | Open. Release only exclusive capacity in replay, retaining transfer and receiver delays. |
| 7. Correctness | Survives. Admission can change without weakening L37 lease safety. |
| 8. Feasibility | Open. Missing timestamped transfer logs and real transfer hardware. |
| 9. Relevance | Narrows. L37 documents healthy queueing. Cross-destination blocked work remains unmeasured. |
| 10. Scoop | Narrows. N2 raises the baseline to joint memory scheduling. |

**Reversal evidence.** Show simultaneous exclusive pins, blocked eligible source work and spare independent receiver capacity. Recover at least 5% compliant goodput beyond completion-scoped byte credits and routing, without starvation.

**Compute.** Local event replay requires instrumentation or suitable logs. Minimum three independently progressing GPU processes with real transfers, ideally three nodes with one 80 GiB-class GPU and 128 GiB host RAM each on RDMA. A single three-GPU node can screen capacity coupling but cannot establish network effects. Estimate 10–30 GPU-hours screening and 60–300 GPU-hours validation assuming repeated skew sweeps. Access unconfirmed.

## C3 · Faster experts delaying another rank

**Shortest rejection.** [Alcor](https://arxiv.org/html/2612.16088v1) preserves whole-graph replay, eliminating the assumed host submission between captured operations. Early reduction also moves collective work ahead of CPU completion in tensor parallelism [N3].

| Attack | Outcome |
|---|---|
| 1. Novelty | Narrows. Isolate a delayed graph launch or genuinely host-submitted collective. |
| 2. Adjacent | Open. Compare dedicated progress cores and NUMA isolation. |
| 3. Combination | Open. Demonstrate a rank change attributable to submission delay with fixed expert assignments. |
| 4. Simplicity | Open. Compare graph replay, isolation, static caps and early reduction where applicable. |
| 5. Scale | Open. Establish persistence across rank counts and host placements. |
| 6. Oracle | Open. Remove only exposed host submission stalls, preserving expert execution. |
| 7. Correctness | Open. Verify exactly-once expert contributions and equivalent reductions. |
| 8. Feasibility | Open. Require an instrumentable graph-preserving implementation. |
| 9. Relevance | Open. Show actual overlap between expert CPU work and critical submission. |
| 10. Scoop | Narrows. N3 already tackles CPU-induced collective waiting in tensor parallelism. |

**Reversal evidence.** Synchronized traces show faster assisted branches and later critical submission despite isolated cores and graph replay. A launch-slack policy must then beat static controls by at least 5% under equal power and CPU budgets.

**Compute.** No decisive local screen. Minimum two GPU ranks sharing a multicore NUMA host. Ideally two four-GPU nodes with 80 GiB-class devices, sufficient host memory for replicated experts, fast intra-node links and RDMA. Estimate 20–80 GPU-hours screening and 100–500 GPU-hours validation excluding implementation. Model fit, access and implementation availability remain uncertain.

## Three decisive new sources

- **N1.** [FA3 runs long decodes without split-KV whenever a prefill chunk shares the batch](https://github.com/vllm-project/vllm/issues/64058), GitHub, October 27, 2026. “Every decode in the batch is then read by one CTA per KV head.” Establishes a strong dispatch control. Does not demonstrate a larger safe chunk.
- **N2.** [Approximation Algorithms for Dual-Memory Request Scheduling in Disaggregated LLM Inference](https://arxiv.org/abs/2610.15579), arXiv, October 11, 2026. “retains its prompt KV cache in prefill memory until it is admitted to the decode pool.” Establishes coupled memory scheduling. Its completion-time objective does not settle destination-specific goodput.
- **N3.** [Hiding the MoE All-Reduce Behind the CPU Experts: Early Reduction for Multi-GPU Tensor-Parallel Hybrid Inference](https://arxiv.org/abs/2612.28329), arXiv, December 17, 2026. “We all-reduce the GPU partials first, while the CPU experts run”. Establishes an alternative execution order in tensor parallelism. Does not establish expert-parallel host submission interference.

## Searches run

Each line lists exact, synonym, related-system, adjacent, simple-control, workload, recent-paper and upstream searches, respectively.

**C1**
- `LLM chunked prefill nonmonotonic latency larger chunks faster deadline`
- `GPU batch size latency inversions padding dynamic batching inference`
- `SLOWeave VelServe chunk lookup profiling`
- `database vector size autotuning cache nonmonotonic performance`
- `chunked prefill aligned sizes padding CUDA graph tuning`
- `production trace mixed prefill decode chunk latency variability`
- `2026 arxiv adaptive chunk size deadline prefill search`
- `site:github.com/vllm-project/vllm/issues chunked prefill CUDA graph padding performance`

**C2**
- `disaggregated prefill slow decode queue pins source KV blocks admission`
- `KV retention backpressure slow consumers prefill memory pressure`
- `vllm NIXL PD program scheduling permit release`
- `RDMA per destination credit flow control shared buffer incast`
- `KV disaggregation decode reservation byte credits backpressure`
- `production traces disaggregated prefill decode imbalance KV transfer queue`
- `2026 arxiv disaggregated prefill memory admission decode queue`
- `site:github.com/vllm-project/vllm/issues NIXL prefill blocks waiting decode queue`

**C3**
- `CPU assisted MoE launch delay collective straggler rank`
- `MoE expert offload host contention GPU launch jitter`
- `Alcor Apto CPU expert balancing scheduling`
- `MPI progress thread core pinning collective jitter OS noise`
- `CPU offload MoE reserve CPU cores affinity NUMA`
- `production workload expert parallelism imbalance collective straggler traces`
- `2026 arxiv hybrid MoE CPU GPU expert scheduling interference`
- `site:github.com/sgl-project/sglang/issues CPU affinity launch latency expert parallelism`
- `"MoE" "CPU" "cores" KT-Kernel reserve SGLang GPU thread affinity CPU experts`
- `GPU kernel launch jitter distributed inference CPU isolation pin cores NCCL 2026`
- `site:github.com/sgl-project/sglang KT kernel CPU experts affinity cores scheduler binding`

Compute figures are provisional planning estimates. Hardware configurations and access have not been independently verified. All 5% gates are heuristics. No files changed.
