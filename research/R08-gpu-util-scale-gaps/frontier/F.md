# Cluster F: keeping GPUs busy across many models

Serverless LLM inference, model swapping and autoscaling, multi-LoRA. Ledger: `frontier/F.tsv` (L501-L525). All pages fetched 2026-12-02.

## Scale audit table

| id | paper | eval hardware (GPUs x nodes) | largest model | workload realism | limitation / future-work quote | scale-sensitive effect left untested |
|---|---|---|---|---|---|---|
| L501 | ServerlessLLM (OSDI '24) | 8 A5000 x 1; 4 A40 x 4 on 10 GbE | LLaMA-2-70B (loading tests) | Azure Serverless Trace mapped to models, Gamma CV=8 | "Plans for its distributed scaling are earmarked for future development." | Checkpoint-locality scheduling with hundreds of models and concurrent cold starts on a shared fabric |
| L503 | BlitzScale (OSDI 2025) | 8 A800 x 4 (NVLink, 100 Gbps RDMA); 8 A100 x 2 | Qwen2.5-72B | Real traces (BurstGPT, AzureCode, AzureConv), rescaled; one model per experiment | "For simplicity, we don't model the spine network" | Many models multicasting at once from one host copy each; spine contention |
| L504 | λScale (2025 preprint) | up to 24 H800 over 12 nodes, 400 Gb/s IB | Llama-2-70B (single node) | 30-min BurstGPT snippet plus fixed-RPS stress | "We leave the support for larger models spanning multiple nodes for future work." | Multi-node models; several distinct models scaling concurrently |
| L505 | DeepServe (2025 preprint; brief said DeepFlow) | Ascend 910B, 8 per server, 200 Gbps RoCE; 4-server scheduling study | 34B evaluated (70B for predictor) | Internal traces | "Even after optimization, the TE-Pre-load step still remains the dominant factor in scaling time." | Production cluster size and model count not stated |
| L506 | SpotServe (2023 preprint) | about 10 x g4dn.12xlarge (4 T4 each) | LLaMA-30B | Real spot-availability trace; Gamma and rescaled MAF arrivals | "which strongly relies on the grace period" | Modern GPUs with fast links; heterogeneous or multi-cloud pools |
| L507 | S-LoRA (preprint) | 1 GPU; up to 4 A100 on one machine | Llama-70B (non-official arch) | Synthetic power-law (2000 adapters); real Arena trace averages about 26 adapters | "Future extensions of S-LoRA will encompass support for additional adapter methods" | Thousands of real adapters spread across many replicas |
| L508 | Punica (preprint) | 1 A100; 8 A100 x 2 (16 GPUs) | Llama-2-70B | Synthetic popularity, Zipf-1.5; random LoRA weights | none stated | Real adapter skew; adapter fetch from remote store |
| L509 | dLoRA (OSDI '24) | 8 A800 x 4 (32 GPUs), 200 Gbps IB | Llama-2-70B | MAF1/MAF2 functions mapped round-robin to LoRA LLMs | none stated; scalability shown to 128 adapters | 10^3-10^4 adapters; real LoRA popularity |
| L510 | AlpaServe (2023 preprint) | 8 V100 x 8 (64 GPUs) | BERT-104B | MAF1/MAF2 proxy; Gamma; power-law split | "the current design of AlpaServe does not have fault tolerance as a focus" | Autoregressive decode; swapping (not implemented) |
| L511 | Aegaeon (SOSP '25) | 8 H800 x 2 (16 GPUs); production 213 H20 | 72B (production, TP=4) | Lab: synthetic scaled Poisson. Production: real (94.1% of models get 1.35% of requests) | Lab and real load differ; deployment "utilizes redundant resources" | Whether 7 models per GPU holds under the real arrival trace in a controlled run |
| L512 | Prism (2026 preprint v3) | 8 H100 x 4 (32 GPUs), 100 Gbps between nodes | ~70B (TP 4/8) | Real traces (Hyperbolic, Arena-Chat), 58 models, load multiplied | Eviction/reactivation without NVLink "at most a few seconds for <70B models" | Concurrent reactivations beyond 4 nodes |
| L513 | HydraServe (2025 preprint v2) | A10 and V100 servers, 16-64 Gbps per server | Llama2-13B | Azure Function Trace, round-robin, Gamma | "The network bandwidth per server is 16 Gbps." Remote store assumed sufficient | Remote store bandwidth when many models cold-start together |
| L514 | LoRAServe (2025 preprint) | 4 servers (A100), scalability to 12 | Llama-70B | Production trace with 5 adapters; expanded to 50-200 with power-law α=1 | "Due to limited resources, we run most of our experiments on a cluster of 4 LLM inference servers." | Real popularity over the company's 1000+ adapters |
| L515 | Chameleon (2024 preprint) | 1 A40 server | Llama-30B | Azure lengths, Poisson, power-law over ranks | "We consider an online dynamic adjustment of the coefficients based on the incoming load for future work." | Multi-replica cache coordination |
| L516 | InfiniLoRA (2026 preprint) | 4 Hopper x 4 (16 GPUs) | MoE (DBRX, Qwen3-30B-A3B), random weights | Synthetic Zipf s=1.2, Poisson; 512 adapters | "Due to testbed limitations, the number of LLM instances cannot be further increased" | More instances; real adapter popularity; elasticity |
| L517 | WarmServe (2026 preprint) | 8 GPUs x 2 servers, 8x200 Gbps RDMA; 512-GPU simulation | Llama2-70B | AzureConv with power-law per-model rates; 4 models | AzureCode is "less predictable" and shows slight degradation | Load contention in the 512-GPU simulation (bandwidth model not described) |
| L518 | C2CServe (2026 preprint) | GH200 (count not in abstract) | not in abstract | not in abstract | claims SLO attainment "under C2C contention" | Multi-node; PCIe-only GPUs |
| L519 | OpenTela (OSDI '26) | up to 64 GH200 plus A100 | 70B | Real public trace: 142 models, 13M+ requests, Jul 2024 to Oct 2025 | ownership attestation left as "a direction for future work" | Not a pooling paper; trace enables replay for F2 and F1 |

Engine and production evidence: L520/L521 vLLM sleep mode (weights to CPU RAM; wake 18-200x faster than cold start on single GPU or TP=4), L522 Dynamo planner ("Spinning up a GPU worker takes minutes, not seconds."; no multi-model statement), L523 KAI fractional GPU (default mode does not enforce memory), L524 HAMi, L525 vLLM RFC #12174 (unbounded adapter counts, per-replica cache thrashing).

Pattern across the cluster: production papers report heavy skew (Aegaeon 94.1% of models get 1.35% of requests; LoRAServe top five adapters over 70%), but the controlled evaluations run on 1 to 4 nodes, use synthetic popularity or MAF functions mapped round-robin, and scale one model at a time. No paper I opened measures many models loading at once on a shared fabric.

## Seeds

### F1. Concurrent cold starts on a shared load path

- **Source kind:** limitation and small-scale eval (L503 "we don't model the spine network", one model per experiment; L504 single-node models, 24 GPUs; L501 4 servers on 10 GbE; L513 remote store assumed sufficient; L505 pre-load still dominates scaling time).
- **Question:** When K distinct tail models must scale up within the same second, how much of the per-model scaling speedup (multicast, execute-while-load, pipelined fetch) survives once the loads share host DRAM bandwidth, PCIe root complexes, NICs and the multicast sources? At what K does scaling time grow linearly again?
- **Why scale-sensitive:** Every system above measures one model's scale-up in isolation. Real traces make simultaneous scale-ups common: Prism (L512) reports the active model set changes 54-766 times per hour, and Aegaeon (L511) reports up to 17.7% of GPUs receive sporadic cold invocations. BlitzScale keeps O(1) host copies per model, so concurrent scale-ups of different models contend for different sources over shared links. The effect grows with the number of models and burst correlation, both absent from the evals.
- **Follow-up searches:** "serverless LLM concurrent cold starts many models network contention model loading multicast RDMA 2025 2026 arXiv"; "BlitzScale follow-up multi-model autoscaling parameter multicast spine network contention large cluster"; also read WarmServe (L517) and C2CServe (L518).
- **Later work found:** WarmServe has a 512-GPU simulation but does not describe how it models load bandwidth. C2CServe claims SLO attainment under C2C contention, but on one GH200 superchip path, not a shared network. Not answered by anything I opened.
- **Smallest hardware:** One 8-GPU node with weights in host DRAM already shows contention on PCIe switches and DRAM bandwidth when 4-8 GPUs load at once. Two 8-GPU nodes with RDMA add the network-multicast case.

### F2. Pooling density under real multi-model arrivals

- **Source kind:** small-scale eval (L511 lab eval uses synthetic scaled Poisson on 16 H800; only the production deployment uses real load, with redundancy) and stated future work (L501 fairness and distributed scaling).
- **Question:** Does token-level pooling's models-per-GPU density (Aegaeon reports up to seven) and SLO attainment hold when driven by a real public multi-model trace instead of scaled Poisson? How does density vary with the trace's active-set churn and burst correlation?
- **Why scale-sensitive:** Density depends on how many models are active together and how often the set changes. Scaled Poisson with independent per-model rates underestimates correlated bursts. More models in the tail raise switching frequency, which can shrink the benefit; heavier skew can grow it.
- **Follow-up searches:** "multi-model LLM serving GPU pooling real model marketplace trace long tail models per GPU 2026"; "Aegaeon SOSP 2025 multi-model GPU pooling LLM serving token-level auto-scaling".
- **Later work found:** Prism (L512) evaluates memory ballooning on real traces with 58 models on 32 H100, so the real-trace part is partly answered for a different mechanism. OpenTela (L519) released a public trace with 142 models, which makes a reproducible replay possible. I found no paper that replays a real public multi-model trace against token-level pooling and reports density.
- **Smallest hardware:** One 8-GPU node with about 1 TB host DRAM and 1-8B models. Aegaeon's single-node runs show the phenomenon fits in one node.

### F3. Multi-LoRA at real adapter counts across replicas

- **Source kind:** small-scale eval and limitation (L507 2000 synthetic adapters on one GPU, real trace about 26; L509 up to 128 adapters; L514 "Due to limited resources" 4 servers, 5 real adapters expanded to 200; L516 "the number of LLM instances cannot be further increased"; L525 RFC on unbounded adapter counts and per-replica cache thrashing).
- **Question:** With 10^3-10^4 adapters whose popularity drifts (as LoRAServe reports by region and time), does cluster-level adapter-affinity routing beat per-replica LRU caching, and at what adapter count does the disk-to-CPU adapter load path become the bottleneck?
- **Why scale-sensitive:** Per-replica cache hit rate falls as adapters grow relative to cache size, and the gap between affinity routing and random routing grows with replica count. Every eval uses at most 512 adapters across at most 16-32 GPUs, with synthetic Zipf or power-law popularity. Production evidence speaks of over a thousand adapters (L514) and a product with 20k+ (L525).
- **Follow-up searches:** "multi-LoRA serving production trace adapter popularity 2025 arXiv thousands of adapters cluster scale"; "vLLM RFC multi-LoRA adapter loading thousands of adapters cache CPU disk dynamic LoRA loading issue"; "InfiniLoRA disaggregated multi-LoRA serving arXiv 2604.07173".
- **Later work found:** LoRAServe (L514) does placement across 4-12 servers, which partly answers it, but its adapter population is synthetic beyond 5 real adapters. InfiniLoRA (L516) is MoE-focused with synthetic Zipf. vLLM RFC #12174 frames routing-layer placement as the answer to cache thrashing but does not measure it. Open at 10^3+ adapters with real popularity.
- **Smallest hardware:** 2-4 single-GPU replicas with a 1-8B base model and 1000+ adapters. The effect depends on adapter count and replica count, not base model size.

### F4. Engine swap primitives versus research pooling

- **Source kind:** engineering evidence (L520, L521 sleep mode needs CPU RAM for weights and was benchmarked on one GPU or TP=4; L522 Dynamo planner says startup "takes minutes, not seconds" and states no multi-model support; L523 KAI default fractional mode does not enforce memory).
- **Question:** How many models per node can a stock stack (vLLM sleep mode level 1 or 2, plus Kubernetes fractional GPU scheduling) sustain under a real multi-model trace before host DRAM or PCIe becomes binding, and how far is that from research systems (Aegaeon, Prism)?
- **Why open:** The vLLM blog benchmarks two-model switching on one GPU and suggests level 2 for 10+ models, with no multi-model or multi-node data. The gap between engine primitives and research systems has no measured number.
- **Follow-up searches:** "vLLM sleep mode model switching multiple models one GPU benchmark blog 2025" (one search only; lower priority than F1-F3).
- **Later work found:** the vLLM blog (L521); a search result named a third-party router (llmux) that reports sleep mode broken on v0.14+, which I did not open, so it is unverified.
- **Smallest hardware:** one node, 1-8 GPUs.

## Coverage

- **Opened and recorded:** 19 papers or preprints (L501-L519) plus 6 engineering sources (L520-L525). Ten are from 2025-2026.
- **Candidate substitutions:** "DeepFlow" in the brief: arXiv 2501.14417 now carries the title DeepServe, so I recorded that title. Added Aegaeon, Prism, HydraServe, LoRAServe, Chameleon, InfiniLoRA, WarmServe, C2CServe, OpenTela.
- **Venues not shown on the opened page:** S-LoRA, Punica, AlpaServe, SpotServe (recorded as preprints; the brief lists MLSys/OSDI/ASPLOS, which I did not confirm). BlitzScale venue is from its arXiv footnote.
- **Fetch problems:** the first Dynamo planner URLs (`/latest/architecture/planner_intro.html`, `/dev/planner/sla_planner.html`) returned 404; I used the v1.5.0 page instead. The dLoRA, Aegaeon and OpenTela PDFs did not decode in WebFetch; I extracted them locally with pdftotext from the fetched bytes. HAMi README gave only a high-level description. Punica's first page read was truncated; the second read covered the evaluation.
- **Partly read:** C2CServe (abstract only). The HAMi limits and the llmux claim are not verified.
