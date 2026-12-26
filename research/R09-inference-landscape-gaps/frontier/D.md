# Sweep D: inference kernels, compilers and host overhead

Ledger rows L401 to L429 are in `D.tsv`. All pages were opened on 2026-12-02. Rows L419 to L423 and L427 to L429 rest on the arXiv abstract page only, and the row says so.

## Scale audit table

| id | paper | eval hardware (GPUs x nodes) | largest model | workload realism | limitation / future-work quote (short) | scale-sensitive effect left untested |
|---|---|---|---|---|---|---|
| L401 | POD-Attention (ASPLOS '25) | 1-2 A100 80GB x 1 | Llama-3-8B (TP2) | internal enterprise trace + arXiv-Summarization, Sarathi-Serve | "we leave extending POD-Attention support to FA-3 and Hopper architecture for future work." | Whether fusing prefill and decode still pays on Hopper/Blackwell, where the baseline kernels already overlap compute and memory through warp specialization, TMA and async MMA |
| L402 | FlashInfer (MLSys 2025) | up to 4 H100 x 1 (also A100) | Llama 3.1 70B | ShareGPT + synthetic | "Currently, FlashInfer only supports the forward pass for attention computation." | Load balancing at TP>4 and on Blackwell; kernel tests fix batch 16 |
| L403 | LeanAttention | up to 8 A100 x 1 (also 1 H100) | Phi-3 Medium / OPT | synthetic, equal lengths | "The evaluations assume the same context length for all queries in a batch" | Ragged real batches, where stream-K splitting matters most |
| L404 | FlashAttention-4 | 1 B200 (appendix says B100) | kernel only | synthetic seq 1k-32k | "reaching up to 1613 TFLOPs/s (71% utilization)" | No decode, paged-KV or FP8/FP4 eval. The exp/smem bottleneck it finds could change how much prefill and decode attention gain from sharing SMs |
| L405 | TileLang | single GPU (H100, A100, MI300X) | kernel only | kernel shapes | "we aim to extend TileLang to support a range of distributed scenarios" | No distributed or fused-communication kernels |
| L406 | MARLIN | A10/A6000/A100; 2-8 GPUs for 70B/180B | Falcon-180B | synthetic batches 1-128 | "Speedups gradually reduce, towards 1.5" | No H100/B200. The batch where INT4 weight-only stops paying moves with each GPU's FLOP-to-bandwidth ratio and FP8/FP4 tensor cores |
| L407 | PyGraph | 1 H100 NVL; 4 H100 TP1-4; A6000 | TorchBench/HF apps | mostly batch 1 | "As the degree of TP increases, ... CPU launch latency becomes a larger fraction" | Host-launch share at TP8, multi-node, and on B200, where kernels are faster |
| L408 | Hazy No Bubbles (blog) | 1 H100 / 1 B200 | Llama-3.2-1B | 32-token prompt, 128 out, batch 1 | "we focus narrowly on ... batch-size one LLM inference." | Everything beyond batch 1 and 1B |
| L409 | Hazy TP Llama-70B (blog) | 8 H100 x 1 | Llama-70B | 65,536 ShareGPT prompts, offline, batch to 8192 | "Our scheduling heuristics are quite simple." | Online arrivals and latency SLOs, multi-node, MoE, B200 |
| L410 | FlashFormer | 1 H100 | Llama 3.1 70B (quantized) | batch 1 (2/4 for 8B) | "we target the single-GPU, low-batch setting for the Hopper family" | Multi-GPU and larger batch, named as future work |
| L411 | MPK | 1 A100/H100/B200; up to 8 H100 x 1 | Qwen3-30B-A3B | offline, fixed prompt 64, 1024 out, batch 1-16 | "All requests use a fixed prompt length of 64 and decode 1024 tokens." | Long or variable prompts, continuous batching under real arrivals, batch >16, multi-node |
| L412 | Fleet | 1 MI350X | Qwen3-8B | decode, batch 1-8 | "We leave multi-GPU evaluation to future work." | Multi-GPU, prefill, compute-bound batches |
| L413 | AutoMegaKernel | 1 GPU each (7 types) | 1.1B | batch 1, empty KV | "Every reported decode latency is a single batch-1 step at position 0 with an empty KV cache" | Any batch or context; the win flips on A100/H100 |
| L414 | Ada-MK | 1 L20 | not named | single batch | "improves single-batch throughput by up to 23.6%" | Batch >1, datacenter GPUs, multi-GPU |
| L415 | TaxBreak | 1 H100 / 1 H200, 6 cores per GPU | ~7B MoE | eager PyTorch, BS 1-16 | "Our future work will focus on ... (NVIDIA GB200/GB300 and AMD MI300A/MI300X)." | Grace-coupled hosts, TP>1, serving engines with CUDA graphs |
| L416 | CPU-Induced Slowdowns | 4-8 H100/H200 x 1, RTX Pro 6000 | Llama 3.1 70B (TP8) | vLLM, agentic multi-turn loads | "Our findings may differ on CPU-GPU coupled architectures such as Grace Hopper" | Grace/AMD hosts, SGLang/TRT-LLM numbers, any fix |
| L417 | Blink | 1 H100 + BlueField-3 | Qwen-3 32B and Qwen-3 30B, Llama-3 8B | ShareGPT v3, Poisson arrivals | "A full implementation and evaluation of these multi-GPU extensions is left to future work." | TP/PP/EP: a GPU-resident scheduler must coordinate several GPUs without the host |

Follow-up sources (L418 to L429) appear under the seeds below.

## Seeds

### D1. Where megakernel gains come from at multi-GPU serving scale

- **Source kind:** small-scale eval plus stated future work (L410 "future work applies these ideas to larger-batch, multi-GPU settings"; L412 "We leave multi-GPU evaluation to future work"; L424 names multi-GPU TP/EP as next).
- **Question:** For dense and MoE decode under tensor or expert parallelism on one NVLink node, with continuous batching and real arrivals, how much of a megakernel's step-time gain over a CUDA-graphed kernel-per-operator engine comes from (a) removing launch gaps, (b) overlapping operators, and (c) overlapping communication with compute? How does each part change with batch size and TP degree?
- **Why scale-sensitive or open:** Most megakernel evidence is batch 1 on one GPU (L408, L410, L413, L414) or offline with fixed 64-token prompts and batch at most 16 (L411). PyGraph (L407) shows the host-launch share grows with TP degree, so (a) should grow with TP. Communication overlap (c) only exists at TP>1. At the same time, L418 finds that separate kernels with correct memory ordering match or beat the ThunderKittens batch-1 megakernel, and L422 matches megakernel throughput with separate streams. So part of the claimed gain may be synchronization structure, not fusion. Nobody has split the gain this way at TP>1 under online load.
- **Follow-up searches run:**
  1. "Hazy Research megakernel throughput tensor parallel Llama-70B whole GPU blog 2025"
  2. "multi-node megakernel inference GPU-initiated communication NVSHMEM persistent kernel 2026 arXiv"
  3. "vLLM OR SGLang megakernel integration Mirage MPK online serving issue github"
  4. "megakernel continuous batching online serving real request arrivals paged KV evaluation arXiv 2026"
  5. "megakernel LLM inference multi-GPU arXiv 2025 persistent kernel decode"
- **Later work found:** [L409] TP8 Llama-70B on 8xH100, +22% over SGLang, but offline throughput at batch up to 8192 only. [L419] multi-node MoE megakernels regress up to 10x across 8 RDMA nodes until proxy fences are fixed. [L420] fused multi-node operators, not whole models. [L421] NVL72 MoE megakernel for training, not inference. [L424] continuous-batching decode megakernel on one H100, batch up to 8, no mixed prefill. [L418] and [L422] threaten the premise that monolithic fusion is the cause. [L423] shows one monolith is not optimal at batch 32. No GitHub issue on MPK serving integration turned up.
- **Already answered?** Partly. Multi-GPU throughput (L409) and multi-node communication (L419) exist. A gain breakdown at TP 2/4/8 under online arrivals, against a correctly ordered separate-kernel baseline, does not.
- **Smallest hardware that keeps the phenomenon:** 2 to 4 NVLink GPUs (A100 or H100) and an 8B dense model at TP2/TP4. Communication overlap and the TP-driven rise in launch share both appear at TP2. MoE expert parallelism needs at least 4 GPUs.

### D2. Host overhead and GPU-resident scheduling beyond one x86 GPU

- **Source kind:** limitation plus future work (L417 multi-GPU "left to future work"; L416 "may differ on ... Grace Hopper" and mitigations left to future work; L415 future work on GB200/GB300).
- **Question:** In a TP=4 or TP=8 node with a realistic CPU-core budget per GPU, what share of decode step time is host work (scheduling, launch, collective proxy, tokenization)? Does that share rise or fall on Grace-coupled hosts? Does a GPU-resident scheduler like Blink's still remove it once several GPUs must agree on each step?
- **Why scale-sensitive or open:** Host share grows as GPUs get faster (L428: CUDA Graphs give 1.259x on H100 but 1.028x on L4) and as TP shrinks per-GPU kernels (L407). MoE multiplies kernels per token 8-11x (L415). GH200 stays host-bound to 4x larger batches than PCIe systems (L427). Blink's CPU-free win is single-GPU. With TP>1, each persistent scheduler must agree on batch membership every step across GPUs. That cross-GPU agreement is the untested cost.
- **Follow-up searches run:**
  1. "CPU overhead LLM serving engine host scheduling arXiv 2025 vLLM SGLang"
  2. "GPU-resident scheduler persistent kernel LLM serving multi-GPU tensor parallel CPU-free 2026"
  3. "kernel launch overhead Grace Hopper GB200 LLM inference CPU bound decode characterization"
- **Later work found:** [L416] measures the multi-GPU host problem on vLLM but proposes no fix. [L427] covers GH200 on one GPU. [L428] covers batch-1 launch overhead across GPU generations. [L426] is a single consumer GPU. MPK [L411] runs its scheduler in-kernel at TP up to 8 but is offline and has no request admission. No source found builds a CPU-free admission path at TP>1 or measures GB200.
- **Already answered?** No.
- **Smallest hardware that keeps the phenomenon:** One 4xH100 (or 4xA100) NVLink node with core pinning (L416 uses 4xH100 with 16 cores). The Grace question needs one GH200. The SmartNIC part of Blink is not needed to test the multi-GPU scheduler question.

### D3. Prefill-decode attention fusion on Hopper and Blackwell

- **Source kind:** stated future work (L401 "extending POD-Attention support to FA-3 and Hopper architecture").
- **Question:** When the separate prefill and decode attention kernels are already warp-specialized and asynchronous (FA-3 on H100, FA-4 on B200), how much of POD-Attention's 28% mean attention gain remains? Does it hold for multi-request chunked prefill rather than one prefill request?
- **Why scale-sensitive or open:** POD's gain comes from co-locating a compute-bound and a bandwidth-bound kernel on the same SMs. On newer hardware the balance changes. FA-4 (L404) finds that on B200 shared-memory traffic and exponentials, not MMA, bound attention, so the slack POD fills may shrink or move. The shipped FlashInfer wrapper (L425) handles only single-request prefill, and its plan step cannot run inside a CUDA graph. That design conflicts with how engines run decode. Engine-level SM partitioning (L429) is a coarser alternative and does not test kernel-level fusion.
- **Follow-up searches run:**
  1. "prefill decode overlap attention kernel Hopper FlashAttention-3 POD-Attention follow-up 2025 2026 arXiv"
  2. "FlashInfer POD-Attention Hopper prefill decode fused kernel PODWithPagedKVCacheWrapper"
  3. "mixed prefill decode attention kernel Blackwell SM partitioning chunked prefill 2026 arXiv"
- **Later work found:** [L425] FlashInfer ships POD, with no Hopper claim on the opened page. [L429] DuetServe does SM-level multiplexing at the engine level. Nexus (2507.06608) and a multi-segment attention paper (2606.02964) appeared only as search snippets and were not opened. No Hopper or Blackwell POD evaluation was found.
- **Already answered?** No.
- **Smallest hardware that keeps the phenomenon:** One H100 (FA-3 path). One B200 for the FA-4 question. An 8B model is enough, because the effect is per-SM.

### D4. Where small-batch weight-only and megakernel wins cross over on new GPUs (not followed up)

- **Source kind:** small-scale eval. MARLIN (L406) has no Hopper results, and its speedup "gradually reduce[s]" with batch. AutoMegaKernel's int8 win (L413) flips to a loss on A100/H100. L428 shows launch effects differ by GPU class.
- **Question:** On H100 and B200, with FP8 and FP4 tensor cores, at which batch size does a weight-only low-bit GEMM (or a GEMV-style megakernel) stop beating a native low-precision GEMM in decode?
- **Why scale-sensitive:** The crossover depends on each GPU's FLOP-to-bandwidth ratio and native low-precision support, which changes every generation.
- **Follow-up searches:** none run. This seed was not one of the three chosen for follow-up.
- **Smallest hardware:** one H100, plus one B200 for FP4.

## Coverage

- **Searched:** MPK; FlashAttention-4; host/CPU overhead in serving engines; multi-GPU megakernels; Hazy TP megakernel; POD on Hopper; multi-node megakernel communication; GPU-resident schedulers; MPK integration with vLLM/SGLang; megakernels under online serving; Grace/GB200 launch overhead; mixed prefill-decode on Blackwell. All queries are listed under the seeds.
- **Opened in full or in large part:** L401-L418, L424, L425. **Opened as an abstract page only:** L419-L423, L426-L429.
- **Fetch problems:** For Blink (L417) and CPU-Induced Slowdowns (L416), WebFetch could not parse the PDFs. I extracted the saved PDFs locally with pdftotext and quoted from that text. The POD-Attention, FlashInfer, FlashInfer docs and PyGraph pages were cut off after 100,000 characters, so the last 2-15k characters were not read. For FlashAttention-4, the opened page names a B200 in the main text and a B100 in the appendix. The ledger quote avoids the GPU name.
- **Not opened (snippet only, not in the ledger):** Nexus 2507.06608, multi-segment attention 2606.02964, OmniServe 2603.12831, FailSafe 2511.14116, Hopper GPU-use study 2609.12923, Nemotron megakernels 2611.20095, VibeServe 2605.06068, ThunderKittens, FlashAttention-3 and the Hazy multi-GPU PGL post.
- **Venue caveat:** Search snippets list MPK at OSDI '26 and FlashAttention-4 at MLSys 2026. I did not see those venues on the opened pages, so the ledger records both as arXiv.
