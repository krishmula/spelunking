# Sweep J: workload characterization, energy, power and cost of LLM inference

Ledger: `frontier/J.tsv`, rows L1001 to L1032. All pages fetched 2026-12-02.

## Scale audit

| Ledger | Paper | Eval hardware (GPUs x nodes) | Largest model | Workload realism | Limitation / future-work quote (short) | Scale-sensitive effect left untested |
|---|---|---|---|---|---|---|
| L1001 | DynamoLLM (2024) | 8x H100 per server, up to 12 servers real; week-long runs simulated | Llama2-70B | Azure production traces (1 h public, 1 day / 1 week internal) | "the ideas can easily extend to PP" (no limitations section) | Week-scale and fleet savings come from a simulator. Savings shrink as load rises. |
| L1002 | TAPAS (2025) | Real emulation of 2 rows x 80 servers for 1 h; simulator for the rest | Llama2 | One-week production trace, one provider, A100 datacenter | "live migration of GPU VMs is unsupported" | Oversubscription safety when arrivals are correlated, or when serving is disaggregated |
| L1003 | POLCA (2023) | 2x DGX A100 (one for inference); simulator | BLOOM-176B | Six-week production power trace; GPUs saturated to emulate the worst case | "POLCA could be extended to use LLM and use-case specific power profiles" | Headroom for newer GPUs, P/D disaggregation and reasoning workloads |
| L1004 | Splitwise (2023) | 2x DGX-A100 + 2x DGX-H100 VMs; simulator at a 40 DGX-H100 power budget | BLOOM-176B | Two Azure traces from one day | "We only consider the provisioned power, and not the dynamic power utilization" | Dynamic power of disaggregated clusters |
| L1005 | BurstGPT (2024) | 1 A800 / A6000 server | Llama-2-13b | 213 days, one regional Azure OpenAI provider | No limitations section | Multi-provider and multi-region representativeness |
| L1006 | ServeGen (2025) | 2x A100 instances; 4 nodes x 8 H20 for P/D | DeepSeek-R1 671B (trace) | 4 months, billions of requests, Alibaba | "We leave characterizing LLM serving with plugin calls as an important area for future work." | Tool-call and prefix-cache behavior; longitudinal trends |
| L1007 | Mooncake (2024) | 8x A800 nodes, up to 10P+10D | Dummy LLaMA2-70B shape | 1-hour Kimi trace, 23,608 entries | Future work: "heterogeneous accelerators" | Arrival behavior beyond one hour |
| L1008 | ML.ENERGY Benchmark (2025) | A100 40GB, H100 80GB (count not stated) | 40 models | Datasets submitted all at once; steady state with a saturated batch | "the benchmark is not exhaustive in terms of hardware" | Energy per token at real, unsaturated load; idle and host energy |
| L1009 | Energy Considerations (2025) | Up to 4 GPUs (A6000, A100 PCIe) | Qwen-1.5-32B | BurstGPT and Azure replayed offline on one A6000 | "we do not account for the energy use by other other components" | Host energy; DVFS; parallelism beyond TP4 |
| L1010 | Google at scale (2025) | Production fleet | Gemini (undisclosed) | Real fleet telemetry | "We leave the measurement of AI model training to future work." | How the idle share depends on fleet size and arrival pattern (only one aggregate median is given) |
| L1011 | throttLL'eM (2025) | 1x p4d (8x A100 40GB) | Llama3-70B | Azure trace shape, synthetic queries | "may not scale beyond a single node" | Consolidation across instances or nodes |
| L1012 | GreenLLM DVFS (2025) | 1x DGX-A100 (8x A100 40GB) | Qwen3-30B-MoE | Alibaba and Azure 2024 traces, Azure downsampled to 1/8 to 1/4 | "GreenLLM's principles can extend to larger clusters and next-generation GPUs" | Savings at full trace rate across many instances. Savings already fall from 27.5% to 6.8% as QPS rises. |
| L1013 | VoltanaLLM (2025) | A100-80G, 2P2D (TP2 for 32B) | Qwen3-32B | ShareGPT / LMSYS with Poisson arrivals | No limitations section | Real arrivals, more than 4 instances, slower clock transitions on newer GPUs |
| L1014 | EcoServe (2025) | Mixed H100/A100/A6000/L4/A40 (counts not stated); Splitwise simulator | not stated | Production-derived modeling; 3 grid regions | "This performance drop can be recovered with better hardware interconnects." | Measured fleet carbon savings |
| L1015 | Inference economics (2025) | Analytic only (H100 at $2/hr) | GPT-4-class estimate | API price calibration | "The model in this section is crude, neglecting many important details" | Real load and idle capacity under real demand |
| L1016 | Agentic AI Workload Characteristics (2026) | 2x H100 NVL, 1 server | Gemma4-31B | Benchmark agents via Claude Code; 100-task samples | "decode-dominated" result holds without thrashing; larger models only spot-checked | Multi-tenant fleet with cache contention |
| L1017 | From LLM Inference to Agentic Workloads (2026) | One GPU server per workflow; 8x 4090D for RAG | not stated | 24 h production traces, three apps | Attribution "would additionally require hardware-counter measurements" | Energy cost of idle session state |

## Seeds

### J1. Do single-node DVFS savings survive fleet consolidation?

- **Source kind:** small-scale eval (L1011, L1012, L1013, L1022). Limitation text in L1011 and L1012.
- **Question:** When a fleet router and autoscaler pack load onto fewer instances, how much of the per-instance DVFS energy saving is left? Do consolidation and frequency scaling add up, or does one replace the other? This must be measured on real hardware with at least 4 instances and production arrivals at full rate.
- **Why scale-sensitive:** Every DVFS paper reports that savings fall with load. In L1012 they drop from 27.5% at 1 QPS to 6.8% at 10 QPS, and L1001 and L1013 report the same trend. L1012 had to downsample Azure 2024 to 1/8 of its rate "to match single-node capacity". A fleet autoscaler pushes each surviving instance toward high load, which is where DVFS headroom disappears. Single-node results may therefore overstate fleet savings. Only L1001 tests the two levers together at scale, in a simulator with internal traces. L1011 shows they add up on one node (20.8% from autoscaling, 30.6% from throttling, 43.8% combined), but its "autoscaling" changes TP inside one node.
- **Follow-up searches:** "GPU frequency scaling combined with autoscaling across many LLM inference instances, cluster-scale energy savings under production traces"; "SLO-aware GPU frequency scaling for LLM inference energy prefill decode 2025"; "GitHub issue or RFC GPU power management frequency scaling energy-aware planner in NVIDIA Dynamo, vLLM, SGLang or llm-d".
- **Later work found:**
  - [L1020] scales from 1 to 4 nodes but holds load per node fixed at 8 RPS, so it does not test consolidation.
  - [L1019] uses 16 H100 with DVFS plus placement. Only the abstract was read.
  - [L1021] does operator-level autoscaling at up to 40 A100 / 24 GB200 and saves 28% power, but uses no DVFS.
  - [L1022] consolidates and scales frequency on 8 H100, with Poisson arrivals only.
  - [L1018] shows clock changes take 22.94 ms to take effect on GB200, versus about 10 ms on H20 and A40. Per-iteration DVFS designs such as [L1013] assume a control cycle under 4 ms.
  - In production frameworks, Dynamo still supports only fixed caps [L1031].
  - **Verdict:** Not answered. No paper measures the joint effect of consolidation and DVFS on real hardware beyond 16 GPUs with full-rate production arrivals.
- **Smallest hardware that keeps the phenomenon:** One 8-GPU node run as 8 single-GPU instances behind a router and autoscaler. Replay a full-rate trace scaled to 8 instances, not to 1. Consolidation happens across instances, not across nodes, so inter-node effects are not needed.

### J2. Does oversubscription headroom hold when arrivals are correlated and serving is disaggregated?

- **Source kind:** limitation (L1025 and L1004 verbatim). Small-scale eval (L1003 used 2 DGX plus a simulator).
- **Question:** How much row-level power-oversubscription headroom is left when arrivals across racks are correlated rather than independent? Correlation can come from a shared global or KV-aware router, synchronized bursts, or diurnal peaks. Does the headroom change when the fleet uses P/D disaggregation, where decode lanes draw flat power and prefill pools draw spiky power?
- **Why open:** L1025 finds a row can hold 57 racks against 23 under TDP. The authors then state: "We should note that this result depends on arrival-correlation assumptions". Its server-level model was validated only under Poisson arrivals. L1003, L1002 and L1004 are all simulators fed by one provider's traces. L1004 ignored dynamic power altogether. L1006 shows reasoning traffic is close to Poisson but language traffic is bursty (CV >> 1). The correlation regime therefore depends on the traffic mix.
- **Follow-up searches:** "power oversubscription or power capping for prefill/decode disaggregated LLM inference clusters, rack-level power GB200 inference, 2025 2026"; the Dynamo GitHub search above.
- **Later work found:**
  - [L1023] measures per-lane caps on one 8x B200 node. It argues the flat decode power removes POLCA's overshoot concern, and leaves "reclaim latency" as future work.
  - [L1024] shows caps barely bind during decode on an H200.
  - Dynamo's power-aware planner treats its budget as "a projected ceiling over requested caps, not a proven hardware limit" [L1032]. Dynamic cap retargeting is still only a proposal [L1031].
  - **Verdict:** Not answered.
- **Smallest hardware that keeps the phenomenon:** Power traces from one 8-GPU node, run both colocated and as P/D lanes. Feed them into a compositional simulator like L1025's, with a router model that controls correlation across racks. Real rack measurements are not required to expose the sensitivity, but are required to confirm it.

### J3. Energy per token at real load: how much does the boundary and fleet size change it?

- **Source kind:** limitation (L1008, L1009, L1027 verbatim). Production contrast from L1010.
- **Question:** Under real arrival traces, how does full-boundary energy per token change with the number of replicas serving a model? Full boundary means active GPU plus host, provisioned idle replicas and PUE. Statistical multiplexing should lower the idle share as replicas are added. By how much do saturated-batch benchmarks therefore understate or overstate fleet energy?
- **Why scale-sensitive:** L1008 measures only "the steady state where the batch size is saturated". L1009 measures the GPU only. L1027, on single GPUs, finds mean idle time of 53% to 96% under Poisson server load, and limits itself to single-GPU setups. L1010 reports 2.4x more energy with the full boundary than with the narrow one. It gives one aggregate median with no breakdown by deployment size. The idle share is a property of the fleet: it depends on replica count, burstiness (L1005, L1006) and the autoscaler.
- **Follow-up searches:** "LLM inference energy per token including idle GPUs, host CPU, and over-provisioned capacity under real traffic, fleet-level measurement 2025 2026"; "analysis of cost per token of LLM inference serving economics GPU price, paper 2025".
- **Later work found:** [L1026] is a bottom-up estimate (0.31 Wh/query median) under "large-scale deployment assumptions"; only the abstract was read. [L1015] is analytic and ignores demand variability. **Verdict:** Partly answered at one point, Google's fleet. The curve of energy per token against replica count under public traces has not been published.
- **Smallest hardware that keeps the phenomenon:** One or two GPUs to measure power against load, idle power and host power with RAPL, then simulate N replicas under BurstGPT, Azure 2024 or ServeGen arrivals. The multiplexing effect itself is analytic plus simulation, so a large cluster is not required.

### J4. What does agent session state cost in energy at fleet scale: retain, offload, recompute or migrate?

- **Source kind:** future work (L1028 verbatim, L1006 verbatim). Small-scale eval (L1016, L1028, L1029).
- **Question:** For agentic traffic whose next call may land on a different deployment, what is the energy per agent task of each policy: retain KV in HBM, offload to host, recompute, or migrate? How does that interact with lowering GPU frequency, which L1028 shows can push the system into thrashing?
- **Why scale-sensitive:** L1030 (M365 production) finds cached-context reuse drops from 89% to 29% when the next call reaches a different deployment. That effect does not exist on one server. L1029 measures offload energy on colocated single GPUs, with KV pressure created by setting vLLM `gpu_memory_utilization` to 0.22, and says disaggregation "would alter KV pressure dynamics". L1028 uses four instances on one H100 NVL server and states: "Joint optimization of DVFS and KV-cache offloading is an interesting direction for future work". L1017 finds sessions sit idle for "minutes to hours".
- **Follow-up searches:** "energy or GPU memory cost of retaining agent KV cache across tool call pauses, multi-turn agentic serving, pin vs offload vs recompute, 2025 2026"; "workload characterization of agentic LLM inference or reasoning model serving traces, 2025 arXiv paper".
- **Later work found:** [L1030] covers capacity and recompute rates but measures no energy. [L1029] measures energy on one instance per node. [L1028] measures power, not energy, and does not use P/D. **Verdict:** Not answered. Nobody has measured the energy of cross-deployment agent placement.
- **Smallest hardware that keeps the phenomenon:** One 4 to 8 GPU node run as 4 or more single-GPU instances (the L1028 setup), with a router that can send a session's next call to another instance. Replay recorded agent traces and measure GPU plus host energy.

A fifth candidate, slow clock transitions on newer GPUs breaking per-iteration DVFS, was dropped. [L1018] already answers it on GB200. It is recorded under J1 as a threat to [L1013].

## Coverage

- **Searched (Exa):**
  - Agentic and reasoning workload characterization
  - SLO-aware DVFS for LLM inference
  - Carbon-aware LLM serving
  - Cost per token economics
  - Power oversubscription with disaggregation and rack power
  - DVFS combined with autoscaling at cluster scale
  - Full-boundary and idle energy per token
  - Agent KV retention cost
  - Dynamo, vLLM, SGLang and llm-d power-management issues
- **Opened directly:** arXiv html or abs pages for each preprint; the HotCarbon PDF (via pdftotext); Microsoft Research pages; Dynamo issues #17919 and #9683 via `gh`; the Dynamo planner docs.
- **Read only partly:**
  - L1019 DualScale, L1021 OpScale and L1026 Oviedo: abstract only.
  - L1014 EcoServe, L1013 VoltanaLLM and L1022 Festina: page tails past 100k characters not read.
  - L1013: the first WebFetch pass returned a refusal summary, so the limitation check relies on a second pass from offset 45000, which found no limitations section.
- **Not used:**
  - Carbon-aware candidates seen only in search results: SPROUT, GreenLLM-heterogeneous (2412.20322), Green-LLM (2507.09942), CarbConscious, Carbon-Aware QoR (E-Energy '25). None opened, none in the ledger. Carbon-aware serving is therefore covered only by L1014.
  - RAPID (2601.12241), Barter, EfficientAgent and Adaptive KV Retention were seen in search highlights only and not ledgered.
  - The throttLL'eM venue (HPCA 2025) was seen only in a search result. It is recorded as arXiv.
- **Fetch failures:** None outright. The HotCarbon PDF needed local text extraction.
- **Not covered:** Azure public trace repository pages, ByteDance serving studies (none found in searches), and the ML.ENERGY leaderboard site.
