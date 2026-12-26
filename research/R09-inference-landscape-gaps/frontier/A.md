# Sweep A: LLM serving engines, batching and request scheduling

Ledger: `frontier/A.tsv`, rows L101 to L129 (19 area papers, 10 follow-up sources). All pages fetched 2026-12-02. Quotes come from the fetched page text.

## Scale audit

| Id | Paper | Eval hardware (GPUs x nodes) | Largest model | Workload realism | Limitation / future work (short) | Scale-sensitive effect left untested |
|---|---|---|---|---|---|---|
| L101 | Sarathi-Serve | 1-2 A100 per model; 8x A40; TP4xPP2 over 4xA100 machines on 100 Gbps ethernet | Llama2-70B and a TP4xPP2 model | ShareGPT/arXiv lengths, Poisson arrivals | "dynamically varying the token budget based on workload characteristics" | Where the best fixed token budget sits on H100/B200 and with FP8/FP4 kernels; how it moves with load |
| L102 | VTC fairness | 1x A10G (7B); 1x A100 (13B) | Llama-2-13b | Poisson plus one adapted real trace | "we leave an investigation on preemption as an orthogonal future work"; distributed VTC | Many tenants; prefix caching; preemption cost |
| L103 | Andes | 1 node, p4d.24xlarge (8x A100 40GB) | Phi-3.5-MoE (8 GPU motivation) | Poisson bursts, 1-hour BurstGPT slice | Δt "requiring fine-tuning prior to deployment" | Preempt/resume overhead at larger batch and with faster host offload |
| L104 | Learning to Rank | 1x DGX, 8x A100 40GB NVLink | Llama-3 70B (TP8) | Prompts sampled from datasets; arrival process not stated | "How to integrate the scheduler with the latest optimizations ... has still not been fully studied" | SJF gain vs max batch size and KV capacity |
| L105 | QLM | 30x A10 + 50x A100 | Llama-70B | ShareGPT, Poisson | estimator over/under-estimates; extra LSOs future work | Real arrival burstiness |
| L106 | SLOs-Serve | 4x A100 40GB; 8x H100 for scaling | Deepseek-R1 distill (Qwen) | Azure traces | accuracy "depends on a profiling-based characterization of the target GPU's capabilities" | Cost-model error on new hardware or quantized kernels |
| L107 | TRAIL (Don't Stop Me Now) | 1x A100 80GB | Llama3-8B | Alpaca only, synthetic rate | layer selection; "multiple datasets" future work | Larger models, larger batch, real arrivals |
| L108 | Niyama | 1x A100; 2x A100 TP2 | Llama3-8B / Qwen-7B | Azure production traces, Poisson arrival times | unknown decode length complicates priority | Newer GPUs; many QoS classes |
| L109 | QoServe (ASPLOS '26, published Niyama) | A100 cluster | not read beyond pp. 1-2 | Azure code trace, bursty overload | dynamic chunking from deadline slack; eager relegation | Transfer of cost model to H100/B200 |
| L110 | JITServe | 16x A100 | Llama-3.1-70B | Microsoft trace scaled; Poisson for ablations | no limitations section | Non-A100 hardware |
| L111 | HyGen | 4x A100 40GB; 4x A40; 1x A5000 | Qwen-14B | Azure 2023 conversation trace, downsampled | "HyGen focuses on a single model co-location scenario" | Multiple models / tenants on one GPU |
| L112 | DLPM (locality-aware fair scheduling) | A100 80GB and A10G; client scaling on 1x A10 | Llama-3.1-8B | Gamma synthetic, rescaled real traces | "how to fairly share prefix cache among different clients would be interesting future work" | Cross-client prefix sharing as tenant count and cache size grow |
| L113 | Scorpio | 1 server, 4x A100 80GB (NVLink pairs) | 27B (TP4) | 20-min Azure trace | "statistical attainment rather than hard guarantees" | Multi-server, newer GPUs |
| L114 | Apt-Serve (PACMMOD) | 1 server, A100 40GB NVLink | not captured | 1,000 sampled requests, Poisson/Gamma | "a small fraction of requests (10%) experience starvation" | Starvation under real bursts; long context |
| L115 | Throughput-optimal scheduling | A100, TP1-TP4 (SGLang) | Llama-70B | ShareGPT, Poisson; one code trace | "leaves the study of SLO attainment to future work" | SLO attainment; batch-time model on newer GPUs |
| L116 | ELIS | 8x A100; H100 scaling; >10 nodes | not captured | FabriX-derived traces, Gamma arrivals | "larger number of queued prompts mitigating the effect of priority scheduling"; starvation policy future work | Benefit vs queue depth and batch size |
| L117 | ConServe | 1x DGX, 8x H100 NVLink | Llama-3.1-70B (TP4) | BurstGPT, Gamma arrivals | no explicit future work | Multiple nodes; other traces |
| L118 | SSJF | 2x V100 16GB | small OPT/GPT2/Bloom class | Azure function traces, LMSYS prompts | "max batch size is set to 4"; preemption future work | SJF gain under large continuous batches |
| L119 | Fluid-guided scheduling | Vidur sim of 1x A100, some real A100 runs | Llama-2-7B | synthetic and real workloads in simulation | policy "assumes that output lengths and arrival rates are known" | Real arrivals, larger models, unknown lengths |

## Seeds

### A1. Fair scheduling when clients share a prefix

- **Source kind:** future work (L112) and limitation (L102).
- **Question:** When several clients hit the same cached prefix, who is charged in the fairness counter, and does any rule keep both isolation and the cache hit rate? DLPM handles prefix locality only within a client; VTC counts tokens with no notion of cache.
- **Why scale-sensitive / open:** The cost of a request depends on what other tenants already put in the cache. With few tenants and a small cache (one A10G, 2-3 clients in L112), cross-client hits are rare. With many tenants sharing system prompts or RAG documents, and with large HBM (H100/B200) holding more prefixes, the share of tokens served from other clients' prefixes grows, so the charging rule moves more of the fairness outcome.
- **Searches run:** "fair prefix cache sharing across clients LLM serving scheduling 2025 arxiv"; "\"prefix cache\" fairness multi-tenant shared prefix cost attribution scheduler virtual token counter".
- **Later work found:** Equinox [L122] changes the fairness counters but its abstract does not mention prefix caching. FairInference [L123] counts shared-KV delays in a per-token latency guarantee, not prefix cost attribution. PrefixShield [L124] meters newly created KV blocks per tenant group for eviction responsibility. None answers the scheduling-credit question; L124 is the closest partial threat.
- **Smallest hardware:** One GPU (A10G/L4 class or one A100) with a 3-8B model, many synthetic clients that share a few long system prompts.

### A2. Adaptive chunked-prefill token budget across hardware generations

- **Source kind:** future work (L101).
- **Question:** Sarathi-Serve leaves the token budget fixed and names dynamic budgets as future work. Does the right budget, or the right adaptive policy, change with GPU generation and number format (A100 vs H100/B200, BF16 vs FP8/FP4)?
- **Why scale-sensitive / open:** The budget trades decode stall against prefill efficiency, and both ends depend on the compute-to-bandwidth ratio of the GPU. Newer GPUs and lower precision move the point where a chunk stops being memory-bound. The adaptive policies found are tuned or profiled on one hardware type.
- **Searches run:** "adaptive dynamic chunk size chunked prefill token budget LLM serving arxiv 2025"; "vLLM github issue dynamic max_num_batched_tokens adaptive chunked prefill size".
- **Later work found:** The adaptive budget itself is done: Niyama/QoServe [L108, L109] size chunks from deadline slack, P-PAS [L120] adapts vLLM's max_num_batched_tokens, SLOWeave [L121] picks the largest chunk that meets the earliest decode deadline. vLLM docs [L128] still show a static knob. The hardware-transfer angle is not answered by the abstracts read, but the core future work is taken. Weak seed.
- **Smallest hardware:** One GPU per generation (one A100 and one H100), one 7-8B model.

### A3. Does length-prediction SJF still help at large batch sizes?

- **Source kind:** small-scale eval (L107, L118, L104) and limitation (L116).
- **Question:** How does the latency gain of prediction-based SJF/SRPT over FCFS depend on the maximum batch size and KV cache capacity? SSJF used batch size 4 on V100s; TRAIL used one 8B model on one A100; ELIS reports that a larger number of queued prompts mitigates the effect of priority scheduling.
- **Why scale-sensitive:** Ordering matters only when requests wait. On GPUs with more HBM, with smaller KV per token (GQA, FP8 KV), or at batch 256+, more requests run at once and head-of-line blocking shrinks, so the gain may shrink. Under real bursty arrivals queues form anyway, so the gain may return at bursts. No paper read sweeps batch size or KV capacity as the variable.
- **Searches run:** "output length prediction scheduling LLM large batch size benefit diminishes evaluation H100 2025 2026"; "vLLM github RFC priority scheduling preemption shortest job first output length prediction".
- **Later work found:** TIE [L126] improves the prediction metric (heavy tails); Jumping the Line [L125] shows predictors can be gamed; the prediction-uncertainty paper [L127] is simulation only with all jobs arriving at once. vLLM merged priority scheduling with forced preemption [L129], so the hook exists. None isolates batch size or KV capacity. Open.
- **Smallest hardware:** One GPU (A100 80GB or H100), one 8B model, sweep max concurrent sequences and KV pool size under a real bursty trace.

### A4. Preemption cost and starvation in priority schedulers

- **Source kind:** future work (L102, L118, L116) and limitation (L114).
- **Question:** What do preemptions cost (recompute vs swap) and how much starvation do priority/SJF schedulers cause under real arrivals? Apt-Serve reports about 10% starved requests; ELIS defers preemption-frequency and starvation policy to future work; VTC and SSJF defer preemption.
- **Why scale-sensitive:** Recompute cost grows with model size and context length; swap cost depends on the host link (PCIe vs NVLink-C2C on GH200/GB200). The best policy can flip between hardware.
- **Searches run:** covered only through the A3 searches; vLLM PR [L129] found. Not followed up separately.
- **Later work found:** vLLM priority scheduling [L129] uses forced preemption; ConServe [L117] uses token-level eviction with recompute fallback. Not checked whether a measured cross-hardware study exists.
- **Smallest hardware:** One GPU; a host with a fast CPU-GPU link adds the swap-side contrast.

### A5. Queueing-theoretic schedulers on real arrivals and SLOs

- **Source kind:** future work (L115) and small-scale eval (L119).
- **Question:** Do throughput-optimal or fluid-guided policies keep their advantage on SLO attainment with real bursty arrivals and unknown output lengths? L115 leaves SLO attainment to future work; L119 assumes known lengths and arrival rates and evaluates mostly in Vidur on one A100.
- **Why scale-sensitive / open:** The proofs rest on a batch-time model fitted on one engine and GPU. Real arrivals are burstier than Poisson, which is where admission and ordering choices matter most.
- **Searches run:** none beyond the main sweep (not one of the three followed up).
- **Later work found:** SLOs-Serve [L106], Scorpio [L113] and QoServe [L109] are systems-side SLO schedulers on real traces but do not test the theoretical policies.
- **Smallest hardware:** One GPU with a 7-8B model and an Azure trace replay.

## Coverage

- **Searched:** arXiv HTML pages for 18 area papers, one ASPLOS PDF (QoServe), 4 web searches for follow-ups on A1-A3, one search on admission control/load shedding, vLLM docs and vLLM PR #5958.
- **Partial reads:** Long HTML pages were read up to about 100,000 characters (VTC, Andes, QLM, SLOs-Serve, JITServe, DLPM, Apt-Serve, throughput-optimal, fluid-guided, 2508.14544). Their later appendix or conclusion text, including VTC Section C.3 and the fluid-guided Section 7, was not read. QoServe: only pages 1-2 read.
- **Abstract-only reads:** L120 to L126 were read from arXiv abstract pages. Their hardware was not stated there.
- **Could not open:** The QoServe PDF did not parse through WebFetch; it was read from the saved file instead. No fetch failed outright.
- **Not covered by design:** prefill/decode disaggregation, MoE, agentic workflows, cluster autoscaling. Admission control and load shedding got one search; QoServe's eager relegation and Scorpio are the only admission-side papers in the ledger.
- **Date notes:** Several arXiv pages showed only a later version stamp (Scorpio v2 "26 Aug 2026", throughput-optimal v3 2026, fluid-guided v4 2026). The `year` column uses the date seen on the page.
