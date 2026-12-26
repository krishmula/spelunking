# Cluster E: workload characterization, power and capacity

All pages fetched 2026-12-02. Ledger rows are in `E.tsv` (L401-L420).

## Utilization metric used

The cluster splits into three metric families, and only one paper compares two families on the same workload.

- **Coarse busy-time counter** (DCGM `GPU_UTIL`, nvidia-smi): Acme (L402) reports it at 97-99% median. Aegaeon (L406) reports 13.3-33.9% rising to 48.1% and does not define the metric. Model Parking Tax (L416) reports 0.11%.
- **SM activity**: Acme (L402) measures a median of about 40% on the same jobs where GPU_UTIL reads 97-99%. MLaaS (L401) reports SM usage per instance at 15 s sampling. The Hopper dissection (L412) shows that even SM-busy overstates useful work during decode.
- **Power, normalized to TDP or the provisioned limit**: POLCA and its ASPLOS version (L407, L408), Splitwise (L403), DynamoLLM (L409) and TAPAS (L410). DCGM is sampled at 100 ms. Production values are normalized for confidentiality.
- **Request-level only, with no GPU metric**: BurstGPT (L404) and ServeGen (L405).
- **MFU**: none of the papers reports it.

## Scale audit table

| id | paper | eval hardware (GPUs x nodes) | largest model | workload realism | limitation / future-work quote (short) | scale-sensitive effect left untested |
|---|---|---|---|---|---|---|
| L401 | MLaaS in the Wild (NSDI'22) | trace of 6,742 GPUs, about 1.8k machines; sharing benefit simulated | pre-LLM (BERT-class) | real, 2 months, one cluster | "the median usage of streaming multiprocessors (SMs) of an instance is 0.042 GPUs" | Gains from GPU sharing are replayed in a simulator, not measured. No LLM decode. |
| L402 | Acme (NSDI'24) | trace of 4,704 A100s; systems built on 1-4 nodes | 123B (checkpointing) | real, 6 months, training only | "'GPU utilization' may sometimes be a weak utilization indicator"; "does not encompass any serving jobs" | The GPU_UTIL vs SM activity gap is measured only for training. The gap for serving is unknown. |
| L403 | Splitwise (arXiv v2) | 2x DGX-A100 + 2x DGX-H100 (8 GPUs each), IB; cluster results simulated | BLOOM-176B | real Azure traces, 20 min | "We only consider the provisioned power, and not the dynamic power utilization" | The decode cap result comes from pure-decode batches on a 2023 stack. It is not known whether it holds when chunked prefill mixes prefill into every step. |
| L404 | BurstGPT (arXiv v5) | 1x A800 or A6000 | Llama-2-13B | real, 213 days, one regional provider | "generalizing serving optimizations from non-LLM or synthetic workloads to LLM workloads can be challenging" | No GPU telemetry, so the trace cannot show how burstiness turns into GPU idle time or power swings. |
| L405 | ServeGen (arXiv v3, NSDI'26) | 2x A100; 4 nodes x 8 H20 | Qwen2.5-72B | real, 4 months, 12 models | "We leave characterizing LLM serving with plugin calls as an important area for future work" | Request-level only, with no GPU-side metrics. |
| L406 | Aegaeon (SOSP'25) | 2 nodes x 8 H800; production 213 H20 | 72B | real marketplace, 70 h of utilization data | "allocating 17.7% of our GPUs to serve only 1.35% of requests"; "ongoing plans to expand the deployment ... to larger clusters" | The utilization metric is undefined. Energy is not reported. Pooling across more than two nodes is untested. |
| L407 | POLCA (arXiv) | 2x DGX A100 (one for training, one for inference) + simulator | BLOOM-176B | real 6-week power trace, normalized | "Customizing power-performance knobs on the GPU based on the inference phase can yield substantial savings" | Cluster headroom is simulated. Phase-aware capping is left as future work. |
| L408 | Characterizing Power Mgmt (ASPLOS'24) | same as L407 | BLOOM-176B | same as L407 | "about 21%" cluster headroom, from a simulated framework | Same as L407. Headroom depends on how correlated the servers are, and the paper does not measure that correlation. |
| L409 | DynamoLLM (arXiv; HPCA'25 DOI) | 12 servers x 8 H100 for 1 h; week-long results simulated | Llama2-70B | real 1-hour and 1-week traces | "As the load increases, the energy savings of DynamoLLM reduce" | Reconfiguration overhead and savings over a full week are simulated. Only one model. |
| L410 | TAPAS (arXiv) | emulated 2 rows x 80 servers for 1 h; simulator within 4% | Llama2 | real 1-week VM trace, about 1k servers | "live migration of GPU VMs is unsupported" | The full-fleet thermal and power effects are simulated. |
| L411 | µ-Serve (ATC'24) | 8 nodes x 2 V100 (16 GPUs) | V100-sized models (AlpaServe set) | Azure function traces + private trace | "We leave the study of such complicated optimization space to future work" (heterogeneous GPUs) | Frequency scaling was tested only on V100 without continuous batching. Modern decode was never tested. |
| L412 | Dissecting GPU Util on Hopper (arXiv'26) | 1x H100 NVL, TP=1 | Qwen3-32B | synthetic sweeps | "TP alters per-GEMM shape and adds all-reduce" | How the counters diverge under TP and under real arrivals. |
| L413 | LLM-PowerTrace (arXiv'26) | 1 node, TP up to 4 (A100/H100/H200) | Qwen3-32B | BurstGPT windows replayed (20 min) | "add multi-node training, server- and facility-level measurements" | Multi-node behavior and correlation across servers. |
| L414 | Smoothing the Ramp (arXiv'26) | 1-2x RTX 4090 (PCIe); 10k virtual servers | MoE on TP=2 | ShareGPT-based synthetic | "not events that move many servers together" | Correlated ramps across servers. Behavior on datacenter GPUs with capping or DVFS. |
| L415 | VoltanaLLM (arXiv'25) | A100-80G, 2P2D (TP=2 for 32B) | Qwen3-32B | Poisson over ShareGPT/LMSYS | "batching prefill and decode tokens together makes it difficult to control energy" | Mixed (colocated, chunked) batches are never evaluated. |
| L416 | Model Parking Tax (arXiv'26) | 14 H100 x 2 nodes, 18 days; 1 device per architecture in lab | n/a (idle) | real idle telemetry | "Replacing the static threshold with a predictive controller trained on production traces" | Idle-power accounting at fleet scale, and its interaction with pooling. |
| L417 | Systematic Characterization (arXiv'25) | 4x A100 (NVLink pairs, PCIe across) | Qwen2.5-32B | synthetic | (no limitations section) | Real arrivals. What DCGM counters show during communication. |
| L418 | Prism (arXiv'26) | 4 nodes x 8 H100 | 58 LLMs | real Hyperbolic and Arena-Chat traces, scaled | (no limitations section) | Energy and power of idle or parked models. |
| L420 | AGFT (arXiv'25) | 1x A6000 | Llama-3-3B | 20% sample of Azure 2024 trace | (no limitations section) | TP, datacenter GPUs, chunked prefill. |

L419 is engineering guidance (AKS), not an evaluation, so it has no row.

## Seeds

### E1. Coarse utilization counters under tensor parallelism and real arrivals
- **Source kind:** small-scale evaluation plus a stated limitation (L412, single GPU at TP=1, "TP alters per-GEMM shape and adds all-reduce"). Production evidence comes from L402 (GPU_UTIL 97-99% vs SM activity about 40%, training only) and L406 (an undefined "GPU utilization" figure).
- **Question:** In LLM decode at TP=2/4 under real arrivals, how far apart do DCGM GPU_UTIL, SM_ACTIVE, tensor-pipe activity and useful matmul work drift? Does the gap grow with TP degree, because communication kernels count as "busy"? Would an operator reading GPU_UTIL or SM_ACTIVE then conclude the wrong thing (for example, scale out when the GPU is waiting on all-reduce)?
- **Why scale-sensitive:** L417 measures over 60% of TP4 decode time in communication, but with Nsight, not the counters that production dashboards use. Bursty arrivals change batch size from step to step, and with it the fragment fill that L412 shows. Neither effect appears on one GPU at TP=1 with synthetic load.
- **Follow-up searches:** "multi-GPU tensor parallel SM activity vs GPU utilization DCGM misleading LLM inference 2025 2026 study"; "github issue DCGM_FI_DEV_GPU_UTIL misleading use DCGM_FI_PROF_SM_ACTIVE LLM inference vLLM autoscaling".
- **Later work found:** L417 measures communication share without counters. L413 logs SM, tensor and DRAM activity on H100/H200 at TP 1/2/4 with BurstGPT replay, so the raw data may exist, but the paper does not analyze how the counters diverge. L419 is vendor guidance that names the gap without measuring it. I found no paper that answers the question.
- **Smallest hardware that keeps the phenomenon:** one node with 2-4 datacenter GPUs on NVLink (TP=2/4), with DCGM profiling fields enabled. A PCIe pair changes the communication share and is worth a contrast run.

### E2. Phase-specific power capping when chunked prefill mixes every step
- **Source kind:** future work (L407: "Customizing power-performance knobs on the GPU based on the inference phase can yield substantial savings"). L415 states the limitation that it never tests: "batching prefill and decode tokens together makes it difficult to control energy".
- **Question:** Splitwise (L403) found decode almost insensitive to a 50% power cap on pure-decode batches. When chunked prefill is on (now the default), most steps carry some prefill tokens. Does decode TPOT stay insensitive to the cap? Can a per-step cap or frequency, keyed to the step's prefill token budget, recover the roughly 21% headroom that L408 found?
- **Why open and scale-sensitive:** every power result here (L403, L407-L409) predates chunked prefill or assumes disaggregation (L415). Cluster headroom depends on how often servers reach peak together, and the phase mix per server shifts with load. L414 shows chunked prefill flattens power ramps but not peaks, with clocks locked and no capping.
- **Follow-up searches:** "chunked prefill power capping DVFS LLM inference mixed batches 2025 2026 arxiv"; "GPU frequency scaling continuous batching LLM serving energy SLO VoltanaLLM OR throttLL'eM OR GreenLLM 2025".
- **Later work found:** L414 (scheduling only, no capping), L415 (disaggregated only) and L420 (DVFS for continuous batching on one A6000 with a 3B model, chunked prefill not mentioned). GreenLLM (arXiv 2508.16449) appeared only in a search result and I did not open it. None of these answers the seed.
- **Smallest hardware that keeps the phenomenon:** one datacenter GPU (A100 or H100) where `nvidia-smi -pl` and clock locking are permitted. Add a second GPU at TP=2 to check that the result holds with tensor parallelism.

### E3. Power headroom extrapolated from one node assumes servers move independently
- **Source kind:** small-scale evaluation extrapolated by simulation. L407/L408 profile on two DGX machines and simulate the cluster. L409 runs 1 hour on 12 servers and simulates a week. L410 emulates and simulates. L414 builds 10,000 virtual servers and says its model misses "events that move many servers together".
- **Question:** When replicas sit behind one router under real bursty arrivals (BurstGPT, ServeGen), how correlated are their power swings? Does assuming independent servers overstate the oversubscription headroom that these studies report?
- **Why scale-sensitive:** headroom is a statistical-multiplexing argument, so it grows with server count only if the servers are independent. A shared router, synchronized bursts and correlated long prompts all add correlation. A single-node profile cannot show any of this.
- **Follow-up searches:** "open dataset LLM inference production trace joined with per-GPU power and utilization telemetry request arrivals 2025 2026"; "chunked prefill power capping DVFS LLM inference mixed batches 2025 2026 arxiv" (which surfaced L414).
- **Later work found:** L413 (one node only; multi-node listed as future work), L414 (assumes independence, names it as a limitation) and L416 (idle power only). None measures correlation between servers.
- **Smallest hardware that keeps the phenomenon:** 4-8 single-GPU replicas, possibly spread across 2 nodes, behind one router that replays BurstGPT or ServeGen arrivals, with per-GPU power at 100 ms or faster. Fewer than about 4 replicas cannot separate correlation from noise.

### E4. Energy cost of parked long-tail models versus pooling
- **Source kind:** limitation. L406 reports GPUs but no energy, and L418 reports no power. L416 states that idle power "depends not on the resident model but on whether a CUDA context exists".
- **Question:** In a market with many models, where 17.7% of GPUs serve 1.35% of requests (L406), how much energy do parked models cost? Does pooling save energy roughly in proportion to the GPUs it frees, or is the saving smaller because the pooled GPUs run hotter and stay in a CUDA context?
- **Why open:** production studies report GPU counts and busy time, never joules per request for cold models. L416 is the only idle-power study, and it covers 14 H100s.
- **Follow-up searches:** "2026 multi-model LLM serving GPU pooling long-tail models production utilization follow-up Aegaeon"; "open dataset LLM inference production trace joined with per-GPU power ..." (which surfaced L416).
- **Later work found:** L418 (memory ballooning, no energy). JointServe and RouterWise appeared only in a search result and I did not open them. The seed is not answered.
- **Smallest hardware that keeps the phenomenon:** one node of 4-8 GPUs serving 5 or more small models with ServeGen-like skewed arrivals. Compare dedicated placement against pooled placement, measuring per-GPU power.

## Coverage

- **Opened and read:** the arXiv HTML or abstract pages for L403-L405, L407, L409, L410, L412-L418 and L420. PDFs converted locally: L401 (USENIX), L406 (author site), L408 (NSF PAR) and L411 (USENIX). The USENIX page for L402 confirmed NSDI'24. L419 is from Microsoft Learn.
- **Searches:** the ASPLOS'24 power paper; µ-Serve; 2025 production GPU utilization studies; Aegaeon; plus the six follow-up searches listed under each seed.
- **Could not open, or not used:**
  - The UW homepage PDF of L408 returned 404, so I used the NSF PAR copy.
  - The USENIX PDF of L401 was too large for WebFetch, so I downloaded and converted it.
  - GreenLLM (2508.16449), throttLL'eM, AFlex (2608.01891), JointServe and RouterWise appeared only as search results and are not cited.
- **Gaps:**
  - I found no 2025-2026 production GPU utilization study from Meta, ByteDance or Microsoft. Aegaeon (Alibaba) and ServeGen (Alibaba, request-level) are the closest.
  - L403 is listed by its arXiv version because the page shows no conference venue.
  - L409's HPCA'25 venue comes only from the DOI link on its arXiv page.
