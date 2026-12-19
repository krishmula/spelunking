# vAttention: vAttention: Dynamic Memory Management for Serving LLMs without PagedAttention
- prabhu2024vattention / paged-memory / 2024 / ASPLOS 2025
## Problem
PagedAttention makes the KV cache non-contiguous in virtual memory. That needs rewritten attention kernels and adds runtime cost. The paper measures paged prefill kernels up to 37% (FlashAttention-2) and 42% (FlashInfer) slower than non-paged, and block-table preparation at 30% of decode latency in vLLM (R03:L12, R03:L62).
## Mechanism
Reserve contiguous virtual tensors for the KV cache once, then map physical pages on demand with CUDA virtual memory APIs. Custom page groups of 64 KB, 128 KB, 256 KB besides 2 MB. Allocation is overlapped with compute to hide mapping latency. Unmodified attention kernels work.
## Step budget part
Memory that limits batch size. It keeps on-demand allocation and also removes the paged kernel's extra time in the attention part of each step.
## Evaluated under
1 A100 80GB for Yi-6B; 2 NVLink A100 80GB with tensor parallelism for Llama-3-8B and Yi-34B; 1 to 2 H100 for a portability test. Decode test: batch 1 to 32 with 16K-token initial context, mean of 400 decode steps. Memory study: batch 1 to 320 at 1K context. Online test: 512 arXiv-Summarization requests, 22K to 45K input tokens, Poisson arrivals, FCFS. Dynamic trace: OpenChat at 7 queries per second. Baselines: vLLM paged kernel, FlashAttention-2 paged, FlashInfer paged.
## Results
Up to 1.23x throughput over PagedAttention kernels of FlashAttention-2 and FlashInfer (abstract; Yi-6B, batch 12). Up to 1.99x decode throughput over vLLM's own kernel. Gain over vLLM grows with batch size: 1.05x at batch 4 to 1.58x at batch 32 for Llama-3-8B. Online: median request latency down up to 42% versus FlashAttention-2 paged. With 2 MB pages it served batch sizes up to 187, 203 and 56 for Yi-6B, Llama-3-8B, Yi-34B.
## Limits
CUDA and NVIDIA only. Decode throughput only matches PagedAttention when the same fast kernel is used. Not tested where prefix-hit granularity depends on page size, nor on unified memory (R03:L12, R03:L62).
## Stated future work
"We leave more sophisticated policies such as swapping out KV cache to CPU memory as future work."
## Engine support
research code only. The paper ships an artifact and Docker image (ASPLOS artifact appendix); no engine row in the ledger.
## Sources
R03:L12, R03:L62; https://arxiv.org/html/2405.04437; arXiv API comment "To appear in ASPLOS 2025".
