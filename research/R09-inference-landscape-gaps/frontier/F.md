# Sweep F: multi-GPU and multi-node parallelism for inference

Ledger: `frontier/F.tsv`, rows L601 to L627. Every row was opened on 2026-12-02. MoE expert parallelism is left to sweep E. L620 and L627 are MoE systems, kept only for their rack-scale and overlap evidence.

## Scale audit table

| Id | Paper | Eval hardware (GPUs x nodes) | Largest model | Workload realism | Limitation / future-work quote | Scale-sensitive effect left untested |
|---|---|---|---|---|---|---|
| L601 | TokenWeave (MLSys 2026) | 8 H100 x 1 (NVSwitch, NVLS); appendix 4 H100, 8 B200 | Qwen3-235B-A22B (appendix); main 70B-class | ShareGPT, arXiv traces + synthetic fixed lengths | "we do not lock GPU clocks to the TDP frequency, as it requires root access that is unavailable" | TP across nodes, where comm share is larger. NVL72-size NVLink domains. Clock and power behaviour under overlap (see L627). |
| L602 | NanoFlow | 8 A100 x 1 (NVLink) | ~72B | Splitwise, LMSYS, ShareGPT + synthetic | "Due to kernel interference, NanoFlow provides lower than optimal compute usage." | Multi-node and PP. Newer GPUs where the compute/memory/network balance differs. |
| L603 | Flux | 8 GPUs x 1 for inference (A100 PCIe, A100 SXM, H800); 128 GPUs for training only | GPT-3 175B (training) | Fixed batch and length | "Flux could perform worse than the non-overlapping baseline in a few extremely small m cases." | Decode across nodes. No decode gain was reported on H800. |
| L604 | ISO | 4 or 8 RTX 4090 / A800, nodes not stated | 70B int8 | Prompt lengths 1k to 128k, batch 1, source not stated | "newer chips may lie somewhere in between" | Decode and batching (authors expect negative returns for decode). H100-class links. |
| L605 | Ladder-Residual | 8 H100 x 1; 405B at TP16 x 2 nodes (IB) | 405B inference; 3.5B trained | Fixed 1024 prompt / 512 out, batch 4 | "We leave the further exploration to future work." | Quality at scale: trained only to 3.5B, adapted 8B. |
| L606 | Kraken | "multi-GPU systems using TensorRT-LLM engines" (details not on abs page) | not stated on page | not stated | "speeds up Time To First Token by a mean of 35.6%" | Decode and multi-node are unclear from the page. |
| L607 | Flash Communication | 4 L40 (PCIe) / 4 to 8 A100 x 1 | 70B | Fixed 1024 in / 64 out | no limitations section | Decode. Multi-node, where low-bit all-reduce should matter most. |
| L608 | Communication Compression for TP | 2 to 8 L4 (PCIe), 4 A100 x 1 | 70B (TTFT), 123B (perplexity) | TTFT profiling | "does not lead to improvement when inter-accelerator bandwidth is substantially high"; "take into account in-flight batching" | Decode under continuous batching. Inter-node links, where bandwidth is low again. |
| L609 | Signaling and Reordering overlap (EuroSys 2026) | 2 RTX 4090 (PCIe) / 4 to 8 A800 x 1 | Llama3-70B TP8 | Fixed configs | "our design yields less speedup on A800 GPUs than RTX 4090 GPUs." | Gains shrink as bandwidth grows. Neither IB-class nor NVL72-class links were measured. |
| L610 | TileLink | 8 H800 x 1 and x 2 | ~72B | batch 4, seq 8192 (training vs inference unclear) | "We leave this for future work." (model-level overlap) | Already shows a smaller speedup on 2 nodes. Nothing beyond that. |
| L611 | PRESERVE (EuroSys 2026) | 8 Ascend 910B x 1; multi-node only in a model | 70B/72B on hardware | Fixed decode timing | "limited by how much model weights and KV cache can fit" | Multi-node and 405B were simulated, not run. |
| L612 | LoongServe (SOSP 2024) | 8 A800 x 1, plus 16 GPU x 2 nodes | 7B (LWM-1M) | Real request lengths, Poisson arrivals | "Most experiments are conducted on a single server." | Elastic SP for 70B+ models (larger KV per token, TP needed). Real arrival bursts. |
| L613 | Context Parallelism, million-token (MLSys 2025) | up to 128 H100 x 16 nodes, RDMA and TCP | Llama3 405B FP8 | Synthetic, batch 1 | "Both TP and CP have poor scalability for decoding when adding more hosts." | Decode across hosts (the paper names it as the weakness). |
| L614 | Medha | 16 A100 x 2; 128 H100 x 16 | 70B | ShareGPT4 + partly generated long workload | "the heterogeneity problem will only intensify" | Models above 70B. Real long-context arrival mix. |
| L615 | TokenRing | 4 A10 x 1 (PCIe PIX/PXB) | 7B config, attention only | 24K tokens, profiling | "testing on hardware optimally configured for TokenRing is not feasible for us" | Full-mesh NVLink/NVSwitch and multi-node (only proposed). |
| L616 | Helix | Simulator of GB200 NVL72, 1 to 64 GPUs | DeepSeek-R1 671B, Llama-405B FP4 | Simulated decode at 1M+ KV | "One natural extension is to support sparse attention mechanisms" | All of it on real hardware. Domains that cross IB instead of NVLink. |
| L617 | Seesaw | 4 to 8 A10 / L4 (PCIe), A100 (NVLink) | 70B | sharegpt, arxiv-summarization samples, offline | "The effectiveness of Seesaw also depends on the inter-connection bandwidth." | Re-sharding cost across nodes. Online arrivals. |
| L618 | Shift Parallelism | 8 H200 x 1 (NVSwitch) | Llama-17B-16E (109B), dense 70B, FP8 | Azure code and Mooncake traces + bursty synthetic | "we will leave as a future work" (SP + EP) | Multi-node switching cost. Not discussed. |
| L619 | Characterizing comm patterns | 4 H100 per node x up to 2 nodes, NDR400 IB | 13B | Single request, no batching | "would benefit from characterization across diverse hardware architectures" | Batching effects (explicitly excluded). Models of 70B+. |
| L620 | CloudMatrix384 | 256 Ascend 910 (160 for decode over 20 nodes) | DeepSeek-R1 671B INT8 | 4K prompt / 4K KV, realism not stated | "a scalability bottleneck in the current EP implementation" | Dense TP/CP on a supernode was not studied (EP is sweep E). |

Follow-up sources: L621 (NVRAR, multi-node all-reduce), L622 (NVIDIA JAX one-shot all-reduce), L623 (TRT-LLM Helix), L624 (vLLM DCP), L625 (Decode Token Parallelism), L626 (DynaFlow), L627 (DWDP on NVL72).

## Seeds

### F1. Does intra-step compute-communication overlap survive across nodes, on NVL72, and under power limits?

- **Source kind:** small-scale eval and limitation. TokenWeave [L601], NanoFlow [L602], Flux [L603], ISO [L604] and the signaling/reordering paper [L609] all measure overlap on one node. TokenWeave states it did not lock clocks.
- **Question:** For a TP-sharded dense model, how does the gain from token-split overlap (TokenWeave, NanoFlow) change as the communication share of the step budget moves? (a) It grows when TP spans two nodes over IB. (b) It shrinks in a larger, faster NVLink domain (B200, NVL72). (c) Under power or clock caps, overlapped kernels may throttle the GPU and eat the gain.
- **Why scale-sensitive:** Overlap can hide at most the smaller of compute and communication. Across IB, communication grows by an order of magnitude, so overlap may help more, or splitting the batch may leave too few tokens per half to hide it. On NVL72-class links, communication shrinks, and [L609] already shows the gain falling as bandwidth rises. DWDP [L627] traces residual overlap slowdown on GB200 NVL72 to "power-induced frequency throttling rather than L2, DRAM, or NVLink contention". TokenWeave ran with unlocked clocks, so its single-node gains may partly depend on power headroom.
- **Searches run:** "TokenWeave multi-node compute communication overlap vLLM fused allreduce RMSNorm"; "intra-device parallelism nano-batch overlap tensor parallel inference across nodes InfiniBand 2026 arXiv"; "compute communication overlap tensor parallel LLM inference GB200 NVL72 multi-node NVLink evaluation paper".
- **Later work found:** DynaFlow [L626] generalizes intra-device overlap, but its abstract shows no multi-node results. NVRAR [L621] measures multi-node TP communication but does no overlap. TileLink [L610] has 2-node numbers for kernel overlap only (slightly lower speedup), not token-split serving. DWDP [L627] is MoE and not TP. **Not answered.**
- **Smallest hardware:** For (a), 2 nodes of 8 H100 with IB (TP16, 70B). For (c), one 8-GPU NVSwitch node with locked clocks versus `nvidia-smi` power caps. (b) needs B200 or NVL72 access.

### F2. What actually limits all-reduce in small-batch decode, and when does each fix win?

- **Source kind:** limitation and small-scale eval. Compression papers evaluate prefill only [L607, L608], and [L608] says it does not help when "inter-accelerator bandwidth is substantially high" and leaves in-flight batching to future work. Flux shows no decode gain on H800 [L603]. ISO expects "negative returns" in decode [L604]. The characterization paper excludes batching [L619].
- **Question:** For decode at batch 1 to 64, a TP all-reduce carries 128 KB to a few MB. Is its cost latency (launch, sync hops) or bandwidth? And which fix wins at each point in (batch size, TP degree, link class): one-shot fused all-reduce+norm [L622, L601], low-bit compression [L607, L608], overlap [L603], or architecture change [L605, L606]?
- **Why open:** Each paper tests one fix on one link class (PCIe L4, A100 NVLink, H100 NVSwitch, or multi-node Slingshot/IB). Compression trades bytes for extra kernel latency, so it should lose in exactly the latency-bound regime decode lives in, and win again across nodes. No source sweeps batch size under continuous batching across link classes. NVIDIA reports all-reduce at ~23% of TP8 decode latency on one H100 node [L622]. That fraction should grow across nodes, and its shape should change with batch size.
- **Searches run:** "2025 paper tensor parallel decode all-reduce latency small batch NVLink one-shot allreduce inference"; "low-bit quantized all-reduce tensor parallel LLM decode throughput in-flight batching 2026".
- **Later work found:** NVRAR [L621] answers the multi-node part for one fix (a custom small-message all-reduce, up to 32 nodes), but it does not compare against compression or overlap and does not run an NVLink-only study. The NVIDIA blog [L622] covers one-shot on one node with no batch sweep. The search also surfaced SCIN (arXiv 2603.28239, in-switch 8-bit all-reduce) and "Towards Low-bit Communication for TP" (arXiv 2411.07942), but I did not open either, so they are not in the ledger. **Partly answered. The cross-fix, cross-link decode comparison under batching is open.**
- **Smallest hardware:** 2 to 4 GPUs on PCIe versus 2 to 4 on NVLink shows the latency-versus-bandwidth crossover. One 2-node pair over IB adds the inter-node regime.

### F3. KV-parallel decode (Helix, DCP, TKNP) for dense GQA models outside one NVLink domain

- **Source kind:** small-scale eval (simulator) and limitation. Helix is simulator-only on GB200 [L616]. CP regresses decode across hosts [L613]. LoongServe tests 7B [L612]. TokenRing had no full-mesh hardware [L615].
- **Question:** When KV-parallel attention plus TP FFN (Helix) runs on real hardware for a dense GQA model, and the KV-parallel group spans nodes over IB instead of NVL72 NVLink, does the post-attention all-to-all erase the gain? Where is the crossover in context length and batch size?
- **Why scale-sensitive:** Helix's gains are argued on NVL72 bandwidth, and the TRT-LLM roofline excludes communication ("Communication overhead from TP and KVP is not included") [L623]. TKNP's authors note "larger NVLink domains shift the balance between intra- and inter-node communication" [L625].
- **Searches run:** "Helix parallelism TensorRT-LLM implementation KV parallelism decode"; "vLLM decode context parallelism DCP KV cache sharding interleave pull request".
- **Later work found:** TRT-LLM ships Helix but reports measurements only for DeepSeek-R1 (MLA) on GB300 NVL72 [L623]. vLLM DCP is measured on one 8 B200 node with an MLA model, and better multinode A2A kernels are listed as future work [L624]. Decode Token Parallelism [L625] does measure dense 405B/340B across 4 to 8 H100 nodes over IB and beats DCP, but it has no Helix baseline and loses at small batches. **Mostly answered for TKNP-style designs across IB. A real-hardware Helix vs TKNP vs DCP comparison for dense GQA across IB is still open.**
- **Smallest hardware:** 2 nodes of 8 H100 with IB, a dense 70B GQA model, 128K+ contexts.

### F4. Dynamic parallelism switching beyond one node

- **Source kind:** limitation. Seesaw: "We do not dynamically adjust data parallelism" and its effect "depends on the inter-connection bandwidth" [L617]. Shift Parallelism is single-node, with SP+EP left as future work [L618].
- **Question:** Both systems switch parallelism inside one node, where weights can be resharded or duplicated cheaply. What does switching cost when the TP or SP group spans nodes and the weights do not fit twice? Do the online-trace gains [L618] survive?
- **Why scale-sensitive:** Resharding cost scales with the weight bytes moved over the slowest link. Across IB it may dominate a short phase.
- **Searches run:** none (not one of the top three seeds).
- **Smallest hardware:** 2 nodes of 8 GPUs with a 70B model.

## Coverage

- **Opened:** 20 primary papers (L601 to L620) and 7 follow-up sources (L621 to L627) with WebFetch. CloudMatrix384 [L620] needed two fetches. The second (offset 100000) supplied the evaluation setup. Sections after 6.1.2 were not read.
- **Partial reads:** Kraken [L606] and DynaFlow [L626] were read from the arXiv abstract page only, so their hardware details are missing. TokenWeave, Medha and the signaling/reordering paper were truncated at about 100K characters. The truncated parts are past the evaluation sections.
- **Seen only in search results, not opened, not ledgered:** SCIN (arXiv 2603.28239), Low-bit Communication for TP (arXiv 2411.07942), SPEAR (arXiv 2606.11244), and the UMD "Beyond NCCL" blog.
- **Not covered:** GPipe-style pipeline parallelism for serving was not swept separately, and neither were AMD MI300X / xGMI or TPU ICI systems. MoE EP was skipped (sweep E).
- **Fetch failures:** none.
