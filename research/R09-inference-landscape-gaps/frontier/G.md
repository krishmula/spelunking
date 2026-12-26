# Sweep G: cluster-level LLM serving

Area: autoscaling and cold start, routing and load balancing across replicas, multi-LoRA serving, multi-model multiplexing, heterogeneous fleets, spot instances. Ledger rows L701 to L731 are in `G.tsv`. Every source below was opened on 2026-12-02 unless noted.

## Scale audit

| Ledger | Paper | Eval hardware (GPUs x nodes) | Largest model | Workload realism | Limitation / future-work quote | Scale-sensitive effect left untested |
|---|---|---|---|---|---|---|
| L701 | ServerlessLLM (2024) | 8 A5000 x 1; 4 A40 x 4 on 10 GbE | LLaMA-2 / OPT / Falcon (sizes up to 70B class) | Azure Functions trace, LLM arrivals synthesized (Gamma CV=8) | "Plans for its distributed scaling are earmarked for future development." | Concurrent loads from shared SSD/NIC across many servers; fairness between tenants. Contention grows with server count. |
| L702 | BlitzScale (OSDI'25) | 8 A800 x 4 (NVLink, 100G RDMA); 8 A100 x 2 | Qwen2.5-72B | Real BurstGPT / Azure traces, upscaled | "The policy depends heavily on workload characteristics, which we leave as future work." | Which scaling policy to use once loading takes seconds. Multicast gain was "limited" by the cluster size, so it should grow with more hosts. |
| L703 | λScale (2025) | Up to 24 H800, 12 nodes, 400G IB | Llama-2-70B | BurstGPT | "We leave the support for larger models spanning multiple nodes for future work." | Models spanning multiple nodes, and TP. |
| L704 | HydraServe (2025) | 4 A10 + 4 V100 servers (16 to 64 Gbps) | Llama2-13B | Azure Functions resampled with Gamma | No high-speed SSDs; models kept to a single GPU | NIC-contention-aware placement matters more as cold starts overlap on larger fleets. Multi-GPU models are untested. |
| L705 | Aegaeon (SOSP'25) | Testbed not read; production beta on 213 H20 | 72B (production) | Production marketplace | "reduces the number of GPUs ... from 1,192 to 213" | Already at production scale. Limitations section not read. |
| L706 | MuxServe (2024) | 8 A100 x 4 (NVLink, 200G IB) | LLaMA-65B | Power-law synthetic rates and ChatLMSYS | Colocation interference raises P99 TPOT; no future work | Pooling density is capped by GPU memory; Aegaeon goes past it. |
| L707 | Preble (2024) | 2 A6000 x 2; 8 H100 x 1 | Llama-3-70B | Real prompts, Poisson arrivals (one Azure trace run) | No limitations or future-work text | Only 2 to 4 replicas. The trade-off between cache affinity and load balance, and the herding of requests onto warm replicas, both grow with replica count and router count. |
| L708 | Llumnix (2024) | 4 A10 x 4 (PCIe) | LLaMA-30B | Synthesized traces plus ShareGPT/BurstGPT | Future work: multiple model types | Migration benefit next to prefix caches; more instances. |
| L709 | TokenLake (2025) | 8 A100 x 1; 8 A800 x 2 (4x200G IB) | Llama-2-7B long-context | Real datasets, Poisson arrivals | "inevitably occupies some GPU resources for prefix cache management" | Pooled cache traffic beyond 2 servers. |
| L710 | CacheRoute (2026) | 60 H100 (30 TP2 destinations) | Llama-3.3-70B fp8 | Semi-synthetic aggregates from telemetry | "We leave timestamp-exact replay to future work." | Churn-aware replanning, hysteresis, more than one planner/router. It loses on two 32B workloads. |
| L711 | GORGO (2026) | Not stated on the abstract page | n/a | Synthetic ART-Chat-2.5M | n/a | Full paper not read. |
| L712 | S-LoRA (MLSys'24) | 1 GPU; up to 4 A100-40G | Llama-70B (modified) | Gamma synthetic; downsampled Arena | "Future extensions ... additional adapter methods" | Adapter placement across servers. |
| L713 | dLoRA (OSDI'24) | 8 A800 x 4, 200G IB | Llama-2-70B | Azure Functions mapped to LoRA models | No future work | Rank heterogeneity. Serverless function traces stand in for LoRA traffic. |
| L714 | Chameleon (MICRO'25) | 1 A40; 4 A100 | Llama-30B | Azure lengths, Poisson arrivals, power-law adapter popularity | No future work | Single server only. Cache coordination across servers is untested. |
| L715 | LoRAServe (2025) | 4 servers (A100), validated to 12 | Llama 70B | Production traces (one company) plus annotated open traces | "Due to limited resources ... 4 LLM inference servers ... up to 12 servers" | Placement quality and migration churn at tens of servers and thousands of adapters. |
| L716 | InfiniLoRA (2026) | 4 Hopper x 4 (900 GB/s NVLink, 400G IB) | DBRX | Poisson with Zipf adapters calibrated to production | "Due to testbed limitations, the number of LLM instances cannot be further increased" | The LoRA-server-to-instance ratio at larger instance counts. |
| L717 | Mélange (2024) | Cloud instances of L4/A10G/A100/H100, fixed 4 req/s | Llama2-7b | Arena plus PubMed, Poisson | "leave it as future work to develop load balancers for serving LLMs on heterogeneous GPUs" | Dynamic load and request-level balancing. 84% of SLO violations came from bursts or co-location. |
| L718 | Helix (ASPLOS'25) | 24 to 42 nodes A100/L4/T4/V100 (geo setups simulated) | LLaMA-2-70B | Azure Conversation arrivals, rescaled | Scaling to hundreds of nodes via partitioning, as a remark | Online re-placement; prefix caching. |
| L719 | SpotServe (2023) | g4dn.12xlarge (4 T4 each), about 10 instances | LLaMA-30B | Real spot availability trace; Gamma CV=6 arrivals | "mainly focuses on single-type GPU instances" | Heterogeneous spot pools; KV warmth lost on preemption. |
| L720 | SkyServe (EuroSys'25) | g5.48xlarge (8 A10G) replicas over 3 regions | Llama-2-70B | Real Arena workload, real spot traces | "SpotHedge can be extended to dynamically route these requests to replicas in the same zone" | Cache-aware and zone-aware routing; policy for heterogeneous accelerators. |

## Seeds

### G1. Prefix-aware routing with several router replicas and stale state

- **Source kind:** small-scale eval (Preble [L707]) plus documented engineering limitations ([L723], [L724]).
- **Question:** Production KV-aware routers run as several replicas. Each replica sees a partial or delayed view of in-flight load, and the prefix index can be stale. How do served KV hit rate, load imbalance and p99 TTFT change as router replicas R and staleness grow, for N backends? Is best-effort lifecycle sync (Dynamo) enough, or do replicas herd onto the same warm, idle backend?
- **Why open and scale-sensitive:** Academic prefix routers are evaluated with one central scheduler: Preble [L707] on 2 to 4 replicas, CacheRoute [L710] with one planner on 30 destinations, DualMap [L726] with one scheduler. llm-d's precise router documents a single router replica because active-active replicas "would each see only part of the in-flight load" [L723]. Dynamo says unsynced replicas "can lead to suboptimal load balancing" and gives no measurement [L724]. Herding should grow with R (more routers acting on the same snapshot) and with N (more choice). The only measurement found is a toy one. On 4 partitions of one H100 without batching, decentralized prefix routing pushed 65 to 76% of requests to one node, and slower state refresh lowered that concentration [L725]. So staleness changes imbalance in a direction that is not obvious.
- **Searches run:** "multiple router replicas KV cache aware routing consistency stale index Dynamo KV router replica sync github issue"; "paper evaluating prefix-aware routing load imbalance at many replicas hot prefix skew 2025 2026 simulation".
- **Later work found:** CacheRoute [L710] scales single-planner affinity to 60 H100. It names churn-aware replanning and timestamp-exact replay as future work. DualMap [L726] and TokenLake [L709] attack the affinity-versus-balance trade-off with one scheduler or a pooled cache. The P2P paper [L725] gives toy evidence. Dynamo built replica sync (docs [L724]). Search results also showed Dynamo issue #1056 and PR #2264, but I did not open them. **Not answered:** no source measures routing quality against router replica count and sync mode under batched serving.
- **Smallest hardware that keeps the phenomenon:** 4 to 8 GPUs, each running one small-model replica (for example 1.7B to 8B), with 2 to 4 router processes. Use a calibrated simulator to extend to N=32 or more. Herding needs several backends and several routers. It does not need large models.

### G2. Heterogeneous-GPU load balancing that also respects prefix affinity

- **Source kind:** future work (Mélange [L717]).
- **Question:** Mélange picks a GPU mix for a fixed rate and leaves "load balancers for serving LLMs on heterogeneous GPUs" to future work. When replicas differ in speed (H100 against L4/A10), should a request go to the slow replica that holds its prefix or to the fast replica that does not? How does that choice change with prefix length, skew and load?
- **Why open and scale-sensitive:** Mélange found 84% of its SLO violations came from bursts or co-location, which a static mix cannot absorb. Helix [L718] places models over mixed fleets offline and does not model prefix caching.
- **Searches run:** "load balancer request routing for LLM serving on heterogeneous GPU types (mixed A100 H100 L4) 2025 paper"; "heterogeneous GPU LLM serving scheduling cost-efficient Hexgen ThunderServe 2025 dynamic workload autoscaling".
- **Later work found:** NexusSched [L721] routes on predicted per-instance capacity across 1 H100 + 1 A100 + 2 A6000 GPUs. Prefix affinity enters its score only as a constant boost β, and it was tested on 4 GPUs with Llama3-8B. HeteroScale [L722] autoscales heterogeneous prefill/decode pools in production but works at pool level, not request routing. **Partly answered:** capability-aware routing exists. How affinity interacts with GPU speed is untested.
- **Smallest hardware:** two GPU types, for example 1 fast GPU and 2 slow ones, with a small model. The phenomenon needs a real speed ratio between GPU types. A simulator can sweep the ratio.

### G3. Autoscaling policy once cold start costs seconds, including cache warmth

- **Source kind:** future work (BlitzScale [L702], ServerlessLLM [L701], λScale [L703]).
- **Question:** With weight loading cut to seconds ([L702], [L704], and llm-d FMA [L730]), what scaling policy is right? In particular, how should it count prefix-cache warmth? A new replica starts with a cold cache. Scale-down throws away warm KV. Session affinity limits where load can move.
- **Why open and scale-sensitive:** BlitzScale says the policy "depends heavily on workload characteristics" and leaves it open. Production tooling splits the problem the same way: "Workload Autoscaling decides when to scale; FMA addresses how fast" [L730]. llm-d marks scale-to-zero for its saturation and token signals "Needs Validation" [L731]. The cost of a cold replica grows with prefix reuse and with replica count.
- **Searches run:** "LLM autoscaling policy when to scale given fast model loading, workload-dependent scaling policy, follow-up to BlitzScale 2026"; "llm-d workload variant autoscaler or vLLM production-stack autoscaling GitHub issue scale-from-zero model loading time".
- **Later work found:** TokenScale [L727] (SoCC'26, 64 A100 + 64 MI308X, real traces) gives a leading-indicator policy that beats BlitzScale and AIBrix. It "focuses on single-turn workloads; we leave extending TokenScale to multi-turn workloads with session affinity to future work." The decomposition study [L728] shows delay-aware lookahead dominates when startup takes minutes, on 1 to 4 A100 replicas. DuetScale [L729] says an end-to-end policy "remains future work" and leaves routing to new instances open. HeteroScale [L722] picks one production metric. **Mostly answered for single-turn traffic. Open for multi-turn traffic and prefix reuse.**
- **Smallest hardware:** 4 to 8 single-GPU replicas of a 7B to 8B model, using vLLM sleep/wake to set startup delay, with multi-turn traces. Scale-down loss and warm-up cost show up with a few replicas. A simulator extends N.

### G4. Rank-aware multi-LoRA placement beyond a dozen servers

- **Source kind:** small-scale eval.
- **Question:** Does rank-heterogeneity-aware placement and routing [L715] keep its gain at tens of servers and thousands of adapters under drift? What does placement churn cost?
- **Why scale-sensitive:** LoRAServe ran most experiments on 4 servers and validated up to 12. InfiniLoRA [L716] stopped at 16 GPUs "due to testbed limitations". Chameleon [L714] is single-server. More servers give more placement freedom but also more migrations.
- **Searches run:** "2025 arXiv multi-LoRA serving cluster adapter placement across GPUs replicas paper". There was no second follow-up search, because this seed is not in the top three.
- **Later work found:** InfiniLoRA [L716] takes a different design (disaggregated LoRA servers). It does not answer the scale question.
- **Smallest hardware:** 4 GPUs plus a calibrated simulator for N above 12.

### G5. Spot preemption together with cache-aware or zone-aware routing

- **Source kind:** future work (SpotServe [L719], SkyServe [L720]).
- **Question:** When a spot replica is preempted, its warm prefix cache disappears. Should cache-aware and zone-aware routing (SkyServe's stated extension) change how replicas spread across zones?
- **Why scale-sensitive:** Losses grow with the number of replicas and zones and with prefix reuse.
- **Searches run:** none beyond the seed papers. **Not followed up.**
- **Smallest hardware:** a simulator with real spot traces (SkyServe's traces are public per the paper), plus 2 to 4 GPUs for calibration.

## Coverage

- **Searched:** KV/prefix-aware routing (2025 to 2026), multi-model pooling (Aegaeon), serverless cold start (ParaServe/HydraServe, DeepServe, PipeBoost), multi-LoRA at cluster scale, heterogeneous-GPU load balancing and autoscaling, router replica state in Dynamo and llm-d, autoscaling policy after fast loading.
- **Opened and recorded:** 31 sources (20 primary papers, 11 follow-ups including 4 engineering docs).
- **Could not open fully:**
  - Aegaeon ACM PDF returned 403 to WebFetch. The Exa fetch got the abstract and introduction only, so the testbed and limitations were not read [L705].
  - The Aegaeon slides PDF was unreadable binary.
  - GORGO [L711] and DualMap [L726] were read only on their abstract pages, so their eval scale is not recorded.
  - The DuetScale venue line was not read, so its year is unverified [L729].
  - BlitzScale, ServerlessLLM, Helix, λScale, Llumnix, SkyServe, Chameleon and InfiniLoRA HTML pages were read to about character 100k of 110k to 145k. Text past that point (mostly appendices and references) was not read.
- **Seen only in search results, not counted:** DeepServe, ParaServe, PipeBoost, Cauchy, ThunderServe, Hetis, HexGen-3, SageServe, KVCompass, RouteBalance, Dynamo issue #1056 and PR #2264, KubeAI prefix benchmark.
- **Caveat on quotes:** quotes came through WebFetch's summarizer, which marks verbatim passages in quotation marks. dLoRA and DuetScale were checked with pdftotext against the PDFs.
