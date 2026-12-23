# R08 frontier, slice b: serving and systems papers

Ledger rows L50 to L76 are in `b-serving.tsv`. All 27 pages were opened on 2026-12-02 (arXiv HTML, plus one LMSYS blog).

| paper [Lid] | evaluation boundary (hardware, scale, batch/arrival, engine) | author-stated gap or future work | closed by later work? | lens |
|---|---|---|---|---|
| TurboSpec [L50] | H100 only (L40S profiling), TP 1 or 4, Poisson and stepped QPS, vLLM | No limitations section. The boundary is one GPU type and synthetic arrivals | Arrivals: yes, real traces in [L58], load sweep in [L74]. The policy collapses into the adaptive-length kill | L-04 |
| MagicDec [L51] | 8xA100 TP8 (also H100, L40), batch 8-256, PG-19, greedy | Decode only, prefill not addressed. Better on high-end GPUs. Future work: SD under offloading and distributed settings [L51] | Yes: offload [L54], distributed/edge [L56][L59][L66][L71], PD at scale [L67] | L-16 |
| AdaServe [L52] | One node, 4xA100, FlexFlow Serve, drafter co-located, rescaled real trace | No limitations section. The boundary is a single node with a co-located drafter | Multi-SLO with a disaggregated or shared drafter: not found (queries 2, 3) | L-04 |
| SpecInfer [L53] | FlexFlow, multi-GPU TP+PP, offload | Dynamic token-tree expansion is left to future work [L53] | Yes: per-step tree construction [L52], hardware-aware trees [L54] | L-08 |
| Sequoia [L54] | One A100, offload on L40 | The optimal tree needs a per-setting acceptance vector and depends on batch size [L54] | Collapses into the adaptive-speculation kill | L-08 |
| BASS [L55] | One A100 40GB, batched | Decode GPU utilization is still 15.8% [L55] | Largely yes: [L51] batch 256, [L73] 128 H200 | L-04 |
| PipeInfer [L56] | llama.cpp + MPI, commodity clusters, Gigabit Ethernet | Hybrid TP within a node and PP across nodes is future work [L56] | Partly: [L57] async with TP in one node. Cross-node TP+PP async: not found | L-16 |
| SwiftSpec [L57] | One 8xH800 node, int4, single request | EAGLE integration is future work. Not suited to batch 64 or more [L57] | Largely yes: [L69] composes with EAGLE, [L70] parallel drafters batch 1-16, [L68] batch-parallel m=64 | L-08 |
| AdaSpec [L58] | L40, A100 40GB, up to 8xA100 TP, vLLM, BurstGPT/Mooncake traces | No limitations section. Dense models only | Its policy collapses into the adaptive-length kill | L-04 |
| SpecEdge [L59] | A100 server + RTX 4090 edge drafters over WAN | Fault tolerance and security when untrusted user devices draft [L59] | Not found (query 5). Related work covers adversarial prompts against acceptance, not untrusted drafting devices | L-08, L-10 |
| DuoDecoding [L60] | CPU drafter + one GPU, 7B targets | No large batch, only 7B, one hardware configuration [L60] | Partly: GPU+NPU split [L75]. Batched CPU or NPU drafting: not found | L-16 |
| MoESD [L61] | 2-4 GPUs, vLLM, Qwen2-57B-A14B, moderate batch | Argues analytically, without measuring, that large EP may remove the small-batch penalty [L61] | Partly: [L73] runs MTP with EP on 128 H200 at draft 2 with no verify-cost analysis | L-16, L-10 |
| Cascade [L62] | One RTX 6000 Ada, batch 1, vLLM | Single-batch focus [L62] | Batch: [L61][L74]. Utility-gated K collapses into the adaptive-length kill | L-08 |
| MoE-Spec [L63] | A100, single request | Batch changes the tradeoff. Sigmoid routing and per-layer budgets are future work [L63] | Partly: [L72] batch-aware and EP, but lossy | L-16 |
| AcceptMoE [L64] | One RTX PRO 6000, batch 1, SGLang, offload mode | Boundary: batch 1, one GPU | Shows the MoE-verify line is still at batch 1 as of 2026-08 | L-16 |
| Callo [L65] | Two-GPU testbed, disaggregated vLLM, SWE-agent sessions, plus simulation | Whether stale KV after an adapter switch still drafts well is open [L65] | Not found (query 7). [L76] shows direct cross-adapter KV reuse is lossy but cuts TTFT. It does not test the reused KV as a verified draft | L-05 |
| StarSD [L66] | Intra-node and inter-node multi-GPU, Computer-Jetson | No fairness or SLO for targets sharing a drafter. Draft-side KV memory at scale. Heterogeneous targets [L66] | Heterogeneity partly in [L70][L75]. Fairness and SLO: not found (queries 2, 3) | L-04, L-10 |
| Llama at scale [L67] | Production H100, PD disaggregation, large batch | Later work. Answers the "no PD disaggregation" boundary | Closes the PD boundary of [L51][L57] | L-04 |
| MineDraft [L68] | Target TP=4 plus one extra draft GPU, vLLM v0 | Chunked prefill and vLLM v1 are future work. Abort or preemption leaves an unrecoverable batch imbalance [L68] | Not found. The preemption half borders the draft-state-loss kill | L-04, L-10 |
| SSD / Saguaro [L69] | 4xH100 target + 1xH100 drafter, batch 1 | Cluster-level shared speculation endpoints are future work [L69] | Yes: [L66] (earlier) and [L71] | L-10 |
| DPara [L70] | 8xH800, A10 drafter variant, batch 1-16 | Later work. Answers [L57] | Batch above 16 is untested | L-16 |
| NebulaSD [L71] | Four-GPU prototype. The simulation omits contention and KV migration | Physical scale-out with real state movement is untested [L71] | Not found | L-10 |
| XShare [L72] | DeepSeek-R1 with EP, GPT-OSS 120B | Later work. Lossy expert selection | Partly closes [L63] | L-16 |
| SGLang MTP blog [L73] | 128 H200, EP + PD, draft_token_num 2 | Future work: multi-node scheduling and memory bandwidth for MTP [L73] | Engineering only, no analysis | L-16, L-10 |
| Latency model [L74] | vLLM, load sweep via Little's Law, includes MoE | Later work. Answers the fixed-batch and synthetic-load boundaries | Only vLLM; no EP or PD | L-04 |
| Mirror-SD [L75] | GPU+NPU SoC, TP target, sharded NPU draft | Later work. Answers part of [L60] | Batched serving is untested | L-16 |

## Most promising still-open gaps

1. **Lossless verify cost under expert parallelism at large batch** [L61][L63][L64][L73]. Draft tokens inflate expert union and per-rank imbalance. MoESD only argued it, every MoE-SD method is batch 1, XShare [L72] is lossy, and SGLang ran draft 2 without analysis. Needs multi-GPU, which our compute lacks.
2. **Stale or invalidated KV as a drafter beyond context edits** [L65][L76]. The adapter-switch case is stated open, and [L76] shows that direct reuse costs quality, which a verified draft would avoid. This is single-GPU testable with LoRA, so it fits our compute. L-05.
3. **SLO and fairness when one drafter serves many targets** [L66][L71][L52]. StarSD and NebulaSD optimize aggregate throughput only, and AdaServe co-locates the drafter. L-04.
4. **Untrusted or faulty drafting devices** [L59]. Output stays lossless, so the open question is availability (acceptance collapse, slow drafters) and how much context leaks to the drafter. This sits near the R05 co-tenant leak survivor, so check overlap. L-08, L-10.
5. **Batch-parallel speculation with chunked prefill and load rebalancing** [L68]. Stated as future work. The preemption-imbalance half may collapse into the draft-state-loss kill, while the chunked-prefill half does not. L-04.
6. **Batched heterogeneous drafting on CPU or NPU** [L60][L75]. Both papers stop at batch 1. This is relevant to the M5 unified-memory machine (GPU target, CPU or ANE drafter). L-16.

## Search queries run

1. speculative decoding expert parallelism MoE serving all-to-all verification cost arXiv 2025
2. speculative decoding prefill-decode disaggregated serving drafter placement arXiv
3. disaggregated speculative decoding drafter on separate GPUs heterogeneous cluster large batch serving 2025 arXiv
4. large-scale expert parallelism MTP speculative decoding DeepSeek prefill-decode disaggregation SGLang blog accept length
5. untrusted drafter speculative decoding security edge devices malicious draft tokens verification fault tolerance
6. speculative decoding MoE batch serving expert load imbalance verification tokens expert parallel GPUs 2026

7. reuse stale KV cache from different LoRA adapter as speculative draft, cross-adapter KV cache reuse speculative decoding

The anchor papers were opened directly by arXiv id.
