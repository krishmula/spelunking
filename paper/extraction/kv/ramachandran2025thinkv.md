# ThinKV: ThinKV: Thought-Adaptive KV Cache Compression for Efficient Reasoning Models
- ramachandran2025thinkv / token-eviction / 2025 / ICLR 2026 (Oral)
## Problem
Reasoning models produce long outputs, so the KV cache grows during decode. Example from the paper: GPT-OSS-20B producing about 32K tokens at batch 32 needs 50 GB of KV cache plus 40 GB of weights, more than an A100's 80 GB.
## Mechanism
Classify chain-of-thought tokens into thought types (reasoning, execution, transition) from attention sparsity. Quantize by type (4-bit or 2-bit) and evict tokens of less important thoughts over time. A "Continuous Thinking" kernel extends PagedAttention so evicted slots are reused in place with no compaction.
## Step budget part
Memory that limits batch size. It also cuts bytes read per decode step, since under 5% of the KV is kept.
## Evaluated under
1 NVIDIA A100 80GB and 1 NVIDIA GH200. Models: DeepSeek-R1-Distill-Llama 8B/70B, R1-Distill-Qwen-14B, GPT-OSS 20B/120B, QwQ-32B, AceReason-Nemotron-14B, MobileLLM-R1-950M. Benchmarks: MATH-500, AIME, GSM8K, LiveCodeBench. Baselines: H2O, RaaS, R-KV, LazyEviction, KIVI, PM-KVQ. Throughput table: R1-Llama-8B, A100, 32K generation, 2048-token budget. Ablation at batch 8 (iso-batch).
## Results
Near-lossless accuracy with under 5% of the original KV cache; up to 5.8x throughput over R-KV (abstract). Maximum batch size rises from 13 to 290 and throughput from 297.5 to 4688.4 (15.8x) versus full KV on R1-Llama-8B at a 2048-token budget.
## Limits
Stated in ablation: quantization alone lengthens generations and gives only 1.1x throughput; gather cost grows with batch size (up to 37x TPOT slowdown for the naive variant). Ledger: classifier tuned on reasoning traces; non-reasoning or mixed workloads not shown; CUDA kernels only (R01:L175, R03:L178).
## Stated future work
not found
## Engine support
unknown. The paper implements CUDA and Triton kernels; no code link or engine row was found.
## Sources
R01:L175, R03:L178; https://arxiv.org/html/2510.01290; arXiv API comment "ICLR 2026 (Oral)".
