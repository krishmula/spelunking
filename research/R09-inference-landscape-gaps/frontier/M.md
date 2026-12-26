# Sweep M: correctness, determinism, reliability, fault tolerance

Ledger rows L1301 to L1330 are in `frontier/M.tsv`. Every row was fetched on 2026-12-02.

## Scale audit table

| Ledger | Paper | Eval hardware (GPUs x nodes) | Largest model | Workload realism | Limitation / future-work quote (short) | Scale-sensitive effect left untested |
|---|---|---|---|---|---|---|
| L1301 | Defeating Nondeterminism (Thinking Machines) | 1 GPU (model unnamed) for cost; unstated for the 235B run | Qwen3-235B-A22B (correctness only) | 1000 synthetic requests, 90-110 output tokens | "We have not put a significant effort into optimizing the performance of the batch-invariant kernels here." | Cost of batch invariance at TP>1, EP, large decode batches, FP8 |
| L1302 | Numerical Sources of Nondeterminism (Yuan et al.) | 2 or 4 x L40S / A100, 1 node | 8B (32B did not fit in FP32) | Reasoning benchmarks, greedy | "Due to memory constraints, Qwen3-32B cannot be loaded into 2 L40S GPUs with FP32 precision" | Divergence on H100/B200, FP8/FP4 kernels, MoE, TP 8+ |
| L1303 | Defeating Training-Inference Mismatch via FP16 | 8 x A100; 8 nodes x 8 for MoE/14B | Qwen3-30B-A3B | RL on math datasets | "using FP16 for extremely large models might present engineering challenges related to its limited range" | FP16 range at frontier scale; FP8 rollouts |
| L1304 | SGLang deterministic inference | 1 x H100 / H200 (TP1) | Qwen3-8B | Synthetic throughput + slime RL | "Currently we only support deterministic inference for dense models like QWen3-8B or LLaMa-3.1-8B." | MoE, TP>2, EP, DP attention |
| L1305 | vLLM batch invariance docs | n/a | Lists DeepSeek, Qwen3 MoE as validated | n/a | "not yet supported for all-reduces whose size isn't a multiple of 16 bytes" | No overhead numbers at any scale |
| L1306 | vLLM issue #27433 | Items mention 8xH100 DeepSeek-V3, TP8 Blackwell | DeepSeek-V3/R1 | n/a | Spec decode and prefix caching listed as "Nice to have" | Measured cost at EP/multi-node not published |
| L1307 | TBIK: TP-invariant inference | 4 x L40S (RL), RTX PRO 6000, H20 (latency), 1 node | Qwen3-32B | Benchmarks + RL | "primarily serves to demonstrate" feasibility; quantized types as future work | Multi-node TP, EP, FP8; kernel only ~63% of cuBLAS |
| L1308 | LLM-42 | 4 x H100 PCIe, 1 node | Llama-3.1-8B (perf) | ShareGPT, ArXiv, synthetic; QPS sweeps | Multi-GPU performance left to future work (no NVLS) | Verifier cost under TP/EP and MoE; spec decode |
| L1309 | Detent | 4 or 8 x H100, 1 node; 1 x B200 | Llama-3.1-70B, Qwen3-30B-A3B | Tuned workloads; RL rollouts | "Batch-invariant FP8 serving needs per-token or static scales." | EP, multi-node, PD disaggregation, FP8, spec decode |
| L1310 | SGLang issue #10278 | User report 8 x H200 | DeepSeek-V3.1 | n/a | "Support EP" listed with no PR; closed for inactivity | EP determinism cost unmeasured |
| L1311 | Cross-Vendor Mismatch | 1 x A100 vs 1 x MI210 | 14B | Multiple-choice only | "Longer free-form generation, larger models, and other task types may accumulate more mismatch than we observe." | Newer generations, FP8, long generation, agents |
| L1312 | Origin and Evolution of Training-Inference Mismatch | Not stated in abstract | Qwen3-1.7B | RL | (abstract only) | Numerical term vs model size, MoE, TP/EP layout |
| L1313 | Understanding SDC in LLM Training | 15 healthy + 15 unhealthy nodes, single-node TP | ~8B | Pretrain / finetune | "our study focuses on training with tensor parallelism only on a single node." | Multi-node; inference not studied |
| L1314 | LLM Vulnerability to GPU Soft Errors | 1 x A100 | 3B | Benchmarks, fault injection | MVF method "tends to overestimate the overall model vulnerability" | Batching, KV-cache faults, 70B+, permanent/data-dependent faults |
| L1315 | SDCs in the Wild (SDCHunter) | Production cluster (size not on abstract page) | n/a | Production training | Synthetic tests "miss over 60% of defective devices." | Inference not covered |
| L1316 | AEGIS | Production, 3.5e7 GPU-hours | n/a | Production training | Training-only framing | Inference not covered |
| L1317 | DéjàVu | 2xA100 VMs, 4 machines for OPT-66B | OPT-66B | Poisson arrivals, LMSys lengths | "We are working on integrating iteration-level scheduling in DéjàVu." | Continuous batching, TP/EP, PD disaggregation |
| L1318 | FailSafe | 8 x H100, 1 node | Llama-3.1-70B, Mixtral-8x22B | GCP failure trace; Mooncake trace | "extending memory and compute balancing beyond NUMA boundaries remains an important avenue for future work." | Multi-node, EP, disaggregation |
| L1319 | KevlarFlow | 8 and 16 x A10 (1 GPU/node), 1 Gbps Ethernet | Llama-3.1-8B | ShareGPT, Poisson | No limitations section | NVLink/IB clusters, large models, real failure rates |
| L1320 | GhostServe | 8 x H200, 1 node | GPT-OSS-120B | Synthesized traces, simulated faults 5-15% | "remains an open question" (PD fault tolerance) | Cross-node, disaggregated prefill/decode, decode-heavy |
| L1321 | LUMEN | Unknown (abstract only) | Unknown | Prototype + simulation | n/a | Unknown |
| L1322 | Elastic EP (partial rank failures) | 6 nodes x 8 GPUs, 400 Gbps RoCE | DeepSeek-V3 671B | Fixed-length synthetic, SIGKILL faults | "Out of scope are Byzantine failures, silent data corruption, network partitions." | KV preservation for in-flight requests; real failure traces |
| L1323 | CloudMatrix384 MaaS | Up to 768 Ascend 910C dies | DeepSeek-V3/R1 | Production | Accepts "some KV cache loss and individual request failures" | Cost of KV loss vs preservation not quantified |
| L1324 | Dynamo fault tolerance docs | n/a | n/a | n/a | "does not preserve in-flight requests or KV cache state" | No recovery cost numbers |
| L1325 | Bugs in LLM Inference Engines | n/a (929 issues) | n/a | Issue trackers | "over 35% of bugs show other symptoms" | SGLang excluded |
| L1326 | Ekka | Not stated | n/a | 90 vLLM/SGLang silent-error issues | Less suited to concurrency bugs and hardware corruption | Hardware SDC in serving |
| L1327 | Auditing Model Substitution | Local + unnamed API providers | 72B | 25-500 prompts | "only effective under strictly controlled local inference environments" | Whether deterministic serving makes audits work |
| L1328 | Model Equality Testing | 31 commercial endpoints | Four Llama models (sizes not read) | API snapshot summer 2024 | "11 out of 31 endpoints serve different distributions" | Cause attribution |
| L1329 | K2-Vendor-Verifier | Vendor APIs | Kimi K2 | ~4000 tool-call requests | Variation attributed to "the inherent randomness of the model" | Cause separation |
| L1330 | Multi-Head LatentMoE | Not checked | n/a | Training | n/a | Inference determinism not measured |

## Seeds

### M1. Cost of batch invariance under wide expert parallelism and multi-node decode

- **Source kind:** future work + small-scale eval (L1301, L1304, L1307, L1308, L1309).
- **Question:** What does batch-invariant (bitwise reproducible) decoding cost for a MoE model served with expert parallelism across nodes (DeepEP-style dispatch/combine, grouped GEMM with varying tokens per expert, DP attention), and can Detent-style tuned kernel selection bring that cost close to stock as it does for TP on one node?
- **Why scale-sensitive:** every published cost number is from 1 to 8 GPUs on one node with TP. Under EP the reduction order also depends on which tokens land on which expert and rank, so a fixed order must be imposed on all-to-all combine and on per-expert matmuls whose shapes change every step. The cost could grow with EP width and batch size (more conservative kernels, lost overlap) or shrink (each expert's GEMM is small and memory-bound, so a fixed tile choice loses little). FP8 makes it worse: Detent says dynamic per-tensor FP8 scales span the batch and need per-token or static scales [L1309].
- **Follow-up searches:** "deterministic inference MoE expert parallelism batch invariant cost large scale 2026 arxiv"; "SGLang deterministic inference roadmap issue MoE tensor parallel larger TP"; "batch-invariant kernels throughput drop up to 52% H100 SGLang deterministic arxiv 2026 faster deterministic inference".
- **Later work found:** Detent [L1309] answers TP up to 8 on one node at 1.04-1.17x stock TPOT, but names no EP, multi-node or FP8 result. LLM-42 [L1308] leaves multi-GPU performance to future work. vLLM's tracker [L1306] lists DeepSeek-V3 on 8xH100 and a deterministic MoE combine, with no published cost. SGLang's tracker [L1310] lists "Support EP" with no PR and one user report of 100 to 60 tok/s on 8xH200 DeepSeek-V3.1. Multi-Head LatentMoE [L1330] gets deterministic communication only by changing the model. **Not answered.**
- **Smallest hardware that keeps the phenomenon:** one 8-GPU node with EP8 on Qwen3-30B-A3B shows the per-expert and combine-order costs; the inter-node all-to-all part needs at least 2 nodes x 8 GPUs.

### M2. Cross-hardware and cross-provider numerical drift on long generations

- **Source kind:** limitation + small-scale eval (L1311, L1302, L1327).
- **Question:** How much do outputs of the same weights diverge across hardware generations and kernel stacks in use today (H100 vs B200 vs MI300, FP8/FP4 kernels) on long free-form reasoning and agent tool-calling, and does pinning accumulation order (batch-invariant plus fixed reduction trees) make output-based provider audits workable?
- **Why open:** the cross-vendor study used one A100 and one MI210, models up to 14B and multiple-choice only, and says longer generation and larger models "may accumulate more mismatch" [L1311]. The substitution-audit paper says audits fail because "current APIs typically remain nondeterministic" [L1327]. Provider gaps on tool calls are large in practice (stock vLLM 76.00%, SGLang 73.13% schema accuracy on K2 0905) but causes are not separated [L1329].
- **Follow-up searches:** "arxiv tensor parallel invariant deterministic inference training-inference mismatch RL 2025" (surfaced L1311); the model substitution and K2 verifier sources were opened directly. Only one targeted search; this seed is less checked than M1, M3, M4.
- **Later work found:** none that tests newer GPUs, FP8 or long generations. **Not answered.**
- **Smallest hardware:** two different single GPUs (e.g. one H100 and one other generation or vendor) with an 8B model and long reasoning traces.

### M3. Preserving in-flight KV state across failures in disaggregated, wide-EP serving

- **Source kind:** limitation + small-scale eval (L1318, L1320, L1322, L1319).
- **Question:** When a decode rank fails in a prefill/decode-disaggregated, wide-EP deployment, when is it cheaper to keep in-flight KV (replicate, erasure-code, or checkpoint to peers or host) than to fail the requests or recompute KV from accumulated tokens, given real failure rates, context lengths and decode batch sizes?
- **Why scale-sensitive:** failure rate grows with GPU count, and a wide-EP decode instance spans 32+ GPUs, so one fault touches many requests. Recompute cost grows with context length and batch. Replication cost grows with KV size and competes for host bandwidth. All KV-preserving systems were measured on one node (FailSafe 8xH100 [L1318], GhostServe 8xH200 [L1320]) or on toy A10 clusters with an 8B model [L1319]. The one multi-node wide-EP system fails in-flight requests and asks the client to retry [L1322]. Production systems accept KV loss without quantifying it [L1323], and Dynamo migration keeps only tokens [L1324]. GhostServe states PD fault tolerance "remains an open question" [L1320].
- **Follow-up searches:** "fault-tolerant LLM serving failure recovery KV cache multi-node arxiv 2025"; "wide expert parallelism fault tolerance elastic EP rank failure SGLang Mooncake DeepEP"; "fault tolerance disaggregated prefill decode serving KV cache recovery decode instance failure llm-d Dynamo".
- **Later work found:** LUMEN [L1321] does load-aware KV checkpointing with large-scale simulation; only its abstract was readable, so its hardware and whether it covers PD or EP are unknown. Elastic EP [L1322] solves membership, not KV. **Partly open;** LUMEN must be read in full before committing.
- **Smallest hardware:** 2 nodes x 8 GPUs (one prefill, one decode, EP8) keeps the cross-node KV transfer; FailSafe's single-node emulation [L1318] is cheaper but removes the inter-node bandwidth limit that decides replicate vs recompute.

### M4. Online silent data corruption detection in inference serving

- **Source kind:** limitation (scope gap) + small-scale eval (L1313, L1314, L1315, L1316, L1322).
- **Question:** Can serving detect SDC online at low cost by reusing redundancy it already computes (speculative-decode verification, LLM-42's fixed-shape verifier replay, prefix-cache hits that recompute known KV, batch-invariant replay), and what SDC rate do production inference fleets see?
- **Why open and scale-sensitive:** all production SDC data is from training (AEGIS 18 incidents over 3.5e7 GPU-hours [L1316]; SDCHunter 23 defective GPUs, synthetic tests miss over 60% [L1315]). SDCs are data-dependent and come with aging [L1315], so the chance a serving fleet hosts a defective GPU grows with fleet size and age. Inference SDC work is fault injection on one A100 with models up to 3B [L1314]. The multi-node EEP paper puts SDC out of scope [L1322]. Ekka says it is not suited to hardware corruption [L1326].
- **Follow-up searches:** "silent data corruption detection LLM inference serving production GPUs online detection 2026"; "speculative decoding acceptance rate detect silent data corruption hardware fault LLM inference"; "AEGIS online silent data corruption detection LLM training OSDI 2026 sensor verifier".
- **Later work found:** none for serving. The acceptance-rate search returned nothing linking acceptance to fault detection. **Not answered.** This bears directly on the existing thesis candidate R06 C3'' (acceptance as SDC detector) and on L1308 as a second redundancy source.
- **Smallest hardware:** one GPU with instruction-level fault injection (NVBitFI as in [L1314]) shows detector sensitivity and overhead; real data-dependent SDC rates need fleet access.

### M5. Training-inference mismatch as rollout scale grows

- **Source kind:** limitation + small-scale eval (L1303, L1307, L1312).
- **Question:** Does the numerical part of the RL mismatch grow with model size, MoE routing and rollout parallel layout (TP/EP different from the trainer), and at what scale does a bitwise-matched rollout engine beat FP16 or importance-sampling corrections on cost per stable training step?
- **Why scale-sensitive:** FP16 warns of range issues "for extremely large models" [L1303]; TBIK's RL runs used 4 L40S [L1307]; the decomposition paper used Qwen3 up to 1.7B [L1312]. MoE flips can change expert choice, which BF16 noise may do more often at larger expert counts [L1311 shows expert-selection changes].
- **Follow-up:** Detent [L1309] reports bitwise-matched rollouts to Llama-3.1-70B at 1.03x stock rollout time and stable BF16 GRPO, which partly answers it for dense TP on one node. MoE with EP rollout is open (ties to M1).
- **Smallest hardware:** one 8-GPU node with a 30B-A3B MoE.

## Coverage

- **Searched:** batch-invariant/deterministic inference (Thinking Machines, SGLang, vLLM docs and trackers, TBIK, LLM-42, Detent); RL training-inference mismatch (FP16, decomposition paper); cross-vendor mismatch; SDC in training and inference (Ma et al., fault injection, AEGIS, SDCHunter); fault-tolerant serving (DéjàVu, FailSafe, KevlarFlow, GhostServe, LUMEN, Elastic EP, Huawei CloudMatrix, Dynamo docs); engine bug studies (929-bug study, Ekka); provider drift (model substitution audit, model equality testing, K2 vendor verifier).
- **Fetch failures and partial reads:**
  - `fengyao.notion.site/off-policy-rl` rendered empty (Notion); not in the ledger.
  - `docs.nvidia.com/dynamo/latest/user-guides/fault-tolerance` returned 404; v1.1.1 was used instead [L1324].
  - PDFs for LUMEN, SDCHunter, cross-vendor mismatch and CloudMatrix could not be decoded; abstract or HTML pages were used instead. LUMEN [L1321] is abstract-only.
  - L1312 abstract only. L1302 has no limitations section in the parts read. L1325's threats-to-validity section lies past the fetched range.
  - Search results also named GRIEF (2605.11202, vLLM/SGLang fuzzing), AnchorTP (2511.11617), Vosti (2609.38981), EigenAI (2602.00182), LLM-PRISM (2604.10390) and TrainSDC (2608.30769). None were opened, so none are in the ledger.
- **Venues:** where only a search snippet named a venue (NeurIPS for L1302, ACL for L1313, ICML/PMLR for L1307, TOSEM for L1325), the ledger says arXiv.
