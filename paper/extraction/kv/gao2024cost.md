# CachedAttention (AttentionStore): Cost-Efficient Large Language Model Serving for Multi-turn Conversations with CachedAttention
- gao2024cost / prefix-reuse / 2024 / USENIX ATC 2024
## Problem
Each new turn of a conversation prefills the whole history again. The paper measures that prefilling 2K tokens on LLaMA-65B with 4 A100 takes about 360 ms.
## Mechanism
Save each conversation's KV cache in a hierarchical store (AttentionStore). Layer-wise pre-loading and asynchronous saving overlap KV transfer with GPU compute. Fetch and eviction use hints from the job scheduler's queue. Position encoding is decoupled so saved KV stays valid after context-window truncation.
## Step budget part
Prefill repeated across requests. Only the new turn's tokens are prefilled.
## Evaluated under
4 NVIDIA A100 80GB, 128 GB DRAM, 10 TB SSD, PCIe Gen 4. Models: LLaMA-13B (2 GPUs), LLaMA-65B, LLaMA-70B, Falcon-40B (4 GPUs), Mistral-7B 32K. Batch 24 unless stated otherwise, continuous batching. Workload: ShareGPT with Poisson arrivals. Baseline: recomputation of the full history.
## Results
TTFT down by up to 87%, prefill throughput up by 7.8x, end-to-end inference cost down by up to 70% (abstract, conclusion).
## Limits
Ledger: benign multi-turn workloads only; no test of hint quality under arrival shift or of tier thrash from one-off long prompts; no tenant isolation; assumes host DRAM and SSD tiers separate from GPU memory (R01:L204, R03:L53).
## Stated future work
not found
## Engine support
research code only (implemented by the authors in PyTorch). No engine row in the ledger.
## Sources
R01:L204, R03:L53; https://arxiv.org/html/2403.19708; arXiv API comment "Accepted to USENIX Annual Technical Conference (ATC) 2024".
