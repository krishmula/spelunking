# Sweep N: KV-cache compression, sparse/retrieval attention, speculative decoding at scale

Scope: the scale angle only. Papers whose gains were shown at batch 1 or on one GPU, whose accuracy came from short benchmarks, or that leave paged/batched or distributed serving as future work. All rows in `N.tsv` (L1401 to L1427), fetched 2026-12-02 unless marked.

## Scale audit table

| Ledger | Paper | Eval hardware (GPUs x nodes) | Largest model | Workload realism | Limitation / future-work quote (short) | Scale-sensitive effect left untested |
|---|---|---|---|---|---|---|
| L1401 | RetroInfer (PVLDB 2026) | 1x A100 (8x A100 for 72B) x 1 | Qwen2.5-72B | RULER, NIAH, AIME24/GPQA; synthetic batches | "all models are evaluated on a single A100 GPU except that Qwen2.5-72B..." | Several GPUs on one host sharing CPU DRAM bandwidth, NUMA and PCIe; throughput saturates past batch 3 at 128K |
| L1402 | MagicPIG | 1x A100 or 1x L20 x 1 | CodeLlama-34B | lm-eval, LongBench, RULER; batch 1 latency | "unsuitable for serving scenarios with insufficient DRAM" | DRAM per GPU when 8 GPUs share a host; prefill not implemented |
| L1403 | Quest | 1x RTX 4090 / Ada 6000 | 7B | Passkey, LongBench, PG19 | "real-world single-batch scenarios" | Large batch, GQA, TP, models where attention is a small part of the step budget |
| L1404 | EAGLE-3 | 1x H100 for SGLang batch test | 70B (speedup), 8B (batch test) | MT-Bench etc. | "unable to test EAGLE-3 on the 405B and 671B models" | Batch 64+ on 70B+, MoE, multi-GPU |
| L1405 | SuffixDecoding | 1x H100 (8x H100 node available) | 32B (agent traces via vLLM TP4) | Real agent traces (SWE-Bench, AgenticSQL) | "can be integrated with TurboSpec to maximize the batch-wise goodput" | Speedup under batched serving |
| L1406 | MagicDec | 8x A100 TP8 x 1 | Llama-3.1-8B | PG-19, synthetic batch 32-256 | "explore ... speculative decoding on offloading and distributed setting" | Distributed and offloaded settings; MoE |
| L1407 | NSA | 8x A100 x 1 | not extracted | General, LongBench, NIAH, AIME | decode speedup is "expected" from memory access volume | Measured decode in a batched paged engine |
| L1408 | Rethinking KV compression (MLSys 2025) | 4x A6000 NVLink x 1 (+H800) | LLaMA/Mistral (sizes not extracted) | ShareGPT lengths, LongBench | "Compression algorithms produce lengthy responses." | Real arrivals on H100-class TP serving with current engines |
| L1409 | ShadowKV | 1x A100 | 9B | RULER, LongBench, NIAH | (no limitations section) | Shared host PCIe/DRAM across GPUs; paged integration |
| L1410 | LServe (MLSys 2025) | 8x A100 x 1, 1x L40S | 8B | LongBench, NIAH, RULER, AIME | (no limitations section) | 70B+/MoE under TP; selection latency at batch > 32 |
| L1411 | RocketKV | 1x H100 or A100 | 8B | LongBench, NIAH, RULER, SCBench | "at a batch size of 1." | Large batch, paged KV |
| L1412 | DeepSeek-V3.2 | H800 production (size not stated) | 671B MoE | Production cost; AA-LCR, Fiction.liveBench | masked MHA mode for short prefill | Indexer cost vs batch, MTP depth, GPU generation |
| L1413 | TRT-LLM DSA on Blackwell | 8x B200 TP8/EP8; GB200 NVL72 | DeepSeek-V3.2 | Synthetic 8K/1K, batch 1 and 256 | speedup from sparsity "is still challenging" | Long sequences and large EP still being tuned; MTP>1 indexer mask workaround |
| L1414 | Progressive Sparse Attention | A100-40GB (count not stated) | 8B | LongBench requests with Poisson arrivals | "we leave designing more sophisticated policies for future work" | Multi-GPU and larger models |
| L1415 | Nightjar | 1x 4090, 1x A100, 2x L20 TP2 | 32B | Poisson + Azure trace | "extending Nightjar to multi-GPU and distributed serving" | Multi-GPU, MoE, EAGLE-3/MTP drafters |
| L1416 | MoESD | 2-4 GPUs (unnamed) | Qwen2-57B-A14B | HumanEval, MT-bench, batch 1-100 | "the inefficiency of SD for MoE at a small batch size may vanish" (under EP) | Expert parallelism, fine-grained MoE, multi-node |
| L1417 | MoE-Spec | 1-2x A100 | Mixtral-8x7B | Single request | "batch inference changes the tradeoffs" | Batched and EP serving |
| L1418 | AgentSpec | 1x A100 / 1x H100 | GPT-OSS-20B | Agent workloads, max batch 256 | spec "becomes slower ... when the maximum batch size exceeds 32" | Crossover on multi-GPU and MoE |
| L1419 | Arctic Inference | 8x H200 x 1 | (enterprise models) | Mixed ShareGPT/HumanEval/SWEBench; latency one request at a time | (no limitations section) | Speculation benefit at high concurrency |
| L1421 | Vortex | 1x H200; 4x B200 TP4 | MiniMax-M2.7 229B | AMC23/AIME24, request rates 1-8/s | gain shrinks because "a larger share of decode time goes to parameter and communication traffic" | Full sweep of TP, batch, model size |
| L1423 | More GPUs or a Smaller Cache? | Simulator (Vidur) calibrated on A100/A40/H100 | Llama-2-70B | Synthetic | "Quality was not evaluated." | Any real multi-GPU measurement |
| L1426 | OasisKV | 8x H100 x 2 | Qwen3-235B-A22B TP8 | Synthetic sweeps, long-input accuracy (single seed) | remote tier emulated | Host DRAM/PCIe contention across GPUs on a node |
| L1427 | NOSA | A800 (count not stated) | 8B | Batch 16-128 | "integrating NOSA and NOSI into LLM serving engines" (future work) | Multi-GPU sharing of host link |

Engineering sources without a paper-style setup: L1420 (vLLM RFC #5751, sparse KV cache, open since June 2024), L1422 (KV-cache benchmark, hardware not on abstract page), L1424 (Snowflake blog, not read), L1425 (LMSYS MTP blog).

## Seeds

### N1. Where does speculation turn net-negative for fine-grained MoE under expert parallelism?

- **Source kind:** small-scale eval plus stated future work (L1404, L1416, L1417, L1415).
- **Question:** For a fine-grained MoE served with EP across 8 or more GPUs, at what batch size per rank does EAGLE-3, MTP or suffix speculation stop raising throughput, and how much do draft tokens raise per-rank expert load and EP all-to-all volume compared with dense models?
- **Why scale-sensitive:** Dense-model results on one GPU (L1404: 1.38x at batch 64 on 8B; L1418: net slowdown above batch 32) do not transfer. In MoE, verification tokens touch more distinct experts (L1417), while under wide EP each rank already holds few experts, so MoESD expects the small-batch penalty "may vanish" but never ran EP (L1416). The only wide-EP data point, LMSYS MTP, shows +60% at 2 requests per rank but +14.2% at 128 per rank on 128 H200, with no controlled sweep (L1425).
- **Searches run:** "speculative decoding mixture of experts verification expert activation batch size slowdown arxiv 2025"; "vLLM suffix decoding Arctic Inference speculative decoding PR batch size"; "MTP speculative decoding wide expert parallelism large batch acceptance rate DeepSeek serving SGLang throughput evaluation"; "speculative decoding large batch throughput serving 2025 arxiv adaptive speculation length vLLM goodput".
- **Later work found:** L1416, L1417, L1418, L1419, L1425; L1424 unread (403). Search results also named 2609.22156, 2610.38981, 2610.34440 and 2602.07265 (XShare) on MoE speculation bounds; not opened, so not counted. None of the opened sources gives a controlled batch sweep under EP. **Partly answered.** Check the unopened 2609-2610 MoE papers before committing.
- **Smallest hardware:** one 8-GPU node running a fine-grained MoE (for example Qwen3-30B-A3B) at EP1, EP2, EP4 and EP8 with an EAGLE-3 or MTP drafter, sweeping batch size per rank.

### N2. Does query-aware sparse attention's decode gain survive TP and large models, and does the step budget predict it?

- **Source kind:** small-scale eval (L1403 batch 1 on a 4090; L1411 batch 1; L1407 "expected" speedup).
- **Question:** As TP degree, batch size and model size grow, how fast does the attention share of the step budget shrink, and does that share alone predict the end-to-end gain of top-k page selection (Quest, block top-k, DSA)?
- **Why scale-sensitive:** Sparse attention only cuts KV reads. At larger models and TP, weights matmul and communication take more of the step. Vortex measured this on one point: 229B at TP4 gives only 1.23x-1.37x (L1421). DSA engineers report that realizing the speedup "is still challenging" (L1413).
- **Searches run:** "2025 arxiv sparse attention top-k KV retrieval batched serving PagedAttention integration vLLM long context decode"; "query-aware sparse attention Quest large batch decoding throughput GQA multi-GPU tensor parallel 2025 2026 evaluation".
- **Later work found:** L1414 (PSA in vLLM, single node), L1421 (Vortex, one large-model point), L1410 (LServe). **Partly answered:** the direction is shown, the sweep and predictive model are not.
- **Smallest hardware:** 4 GPUs (TP1, TP2, TP4) with one dense and one MoE model, both GQA.

### N3. Does KV compression still pay off in real batched TP serving once output-length inflation is counted?

- **Source kind:** limitation and small-scale eval (L1408 on 4x A6000; L1423 simulator only).
- **Question:** On H100-class multi-GPU serving with realistic arrivals, does the longer output that compressed models produce (L1408) plus batching contention (L1423) erase the throughput gain from compression, and at which TP degree and arrival rate?
- **Why scale-sensitive:** L1408 found TP shrinks compression's gain and compressed models write longer answers. L1423 found compression worsens per-token latency 8-93%, but from a simulator with no quality evaluation and names real multi-GPU validation as the top follow-up. Upstream vLLM still has an open eviction RFC (L1420), so engine support is thin.
- **Searches run:** "vLLM RFC KV cache compression eviction token dropping support paged attention github issue"; "KV cache compression benchmark serving throughput large batch tensor parallel end-to-end evaluation 2026 arxiv output length increase".
- **Later work found:** L1420, L1422, L1423. L1422 measures end-to-end but its hardware and TP coverage were not visible on the abstract page. **Not answered** with measured multi-GPU runs that include output length.
- **Smallest hardware:** 2-4 GPUs in one node, TP1 vs TP2/TP4, one 8B and one 70B model, a trace with Poisson or real arrivals.

### N4. Do CPU-offloaded retrieval-attention gains hold when every GPU on a node offloads at once?

- **Source kind:** small-scale eval and limitation (L1401, L1402, L1409 single A100; MagicPIG: "unsuitable for serving scenarios" with insufficient DRAM).
- **Question:** When 8 GPUs on one host each run an offloaded sparse-attention replica (data parallel), how much per-GPU throughput is lost to shared host DRAM bandwidth, NUMA crossings and PCIe-switch sharing, compared with the single-GPU numbers?
- **Why scale-sensitive:** These systems put KV and part of attention on the CPU. One GPU gets the whole host. Eight GPUs split the same DRAM bandwidth and cores, and NOSA shows decoding is already PCIe-bound on one GPU (L1427). OasisKV runs TP8 on 8 H100 but analyzes PCIe only for one GPU (L1426).
- **Searches run:** "CPU offloaded KV cache sparse attention multi-GPU node PCIe NUMA contention scaling 2025 2026 arxiv"; "KV cache offload to CPU 8 GPUs per node host memory bandwidth contention retrieval attention scaling evaluation".
- **Later work found:** L1426, L1427. Search results also named HGCA (2507.03153), HybridGen (2604.18529, NUMA penalty on tiered memory) and ScoutAttention (2603.27138); not opened. **Not answered** by what was opened.
- **Smallest hardware:** one dual-socket node with 4-8 GPUs, running 1, 2, 4 and 8 replicas of RetroInfer or ShadowKV and measuring per-GPU decode throughput.

### N5. What does the learned sparse-attention indexer cost across batch, MTP depth and context length? (weak)

- **Source kind:** future work in engineering source (L1413), "expected" decode speedup (L1407), short-sequence fallback (L1412).
- **Question:** For DSA-style indexers, at what context length and batch does indexer plus top-k cost exceed the KV read saved, and how does MTP>1 change it?
- **Why open:** TRT-LLM lists long-sequence and large-EP tuning, MTP>1 mask handling and DSA KV offload as unfinished (L1413). Needs 8 H100/B200-class GPUs to serve DeepSeek-V3.2, which raises the hardware floor.
- **Searches run:** "DeepSeek-V3.2 DeepSeek Sparse Attention arxiv lightning indexer" only. Follow-up not done to the standard of N1-N4. Search named 2611.03768 (multi-layer indexer) and 2512.10576 (ESS); not opened.
- **Smallest hardware:** one 8-GPU H100/H200/B200 node.

## Coverage

- **Opened:** 26 sources (L1401-L1423, L1425-L1427). Several long arXiv HTML pages were read only through the first 100K characters (RetroInfer, Rethinking KV compression, ShadowKV, RocketKV, Nightjar, MoESD, Vortex, OasisKV, NOSA); limitation text in their tails may be missed. MagicPIG's tail (limitations appendix) was read.
- **Could not open:** Snowflake SuffixDecoding blog (L1424, HTTP 403). AgentSpec PDF did not decode; the arXiv HTML version was read instead.
- **Seen only in search results, not opened, not counted:** TurboSpec (2406.14066), DSDE (2509.01083), AdaSpec (2503.05096), MoE speculation bound papers 2609.22156, 2610.38981, 2610.34440, XShare 2602.07265, HGCA 2507.03153, HybridGen 2604.18529, ScoutAttention 2603.27138, PagedEviction 2509.04377, KV-Compress 2410.00161, Compressed PagedAttention 2603.08743, multi-layer indexer 2611.03768, ESS 2512.10576, LMSYS GB300 long-context blog.
- **Not covered:** KVzip and other query-agnostic eviction papers; TensorRT-LLM and Dynamo speculation issues; llm-d.
