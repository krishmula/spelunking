# Hopper utilization study: Dissecting GPU Utilization for LLM Inference on Nvidia Hopper
- siavashi2026dissecting / continuous-batching / 2026 / arXiv

## Problem
One "SM utilization" number can make decode look busy while little useful work is done. In decode each request adds one token, so the weights matmul has few rows. On Hopper the bfloat16 tensor-core path works in fixed 64-row fragments, so a small batch fills only a small part of each fragment.

## Mechanism
A measurement study, no new system. It profiles vLLM kernels with Nsight Compute and replaces the single utilization number with eight counter-based views: SM time use, SM coverage, occupancy, stall reasons, matmul throughput, fragment fill, wave quantization, and L2 fit.

## Step budget part
Requests sharing one decode step (batch size). It shows how much of each weights matmul is empty at small batch sizes and where the batch stops being bound by memory bandwidth.

## Evaluated under
- Hardware: 1 H100 NVL, TP=1.
- Engine: vLLM, BF16, FlashAttention-3, cuBLASLt, CUDA graphs on (off only for the profiled step).
- Models: Llama-3-8B, Qwen3-14B, Qwen3-32B, Qwen3-30B-A3B (MoE).
- Sweep: sequence length and batch size, across cold prefill, warm prefill and decode. Validation at batch 32.
- SLO: none. Baseline: none (characterization).

## Results
- Fragment fill for decode is capped at batch size / 64, whatever tile is chosen.
- Dense decode leaves the bandwidth-bound regime at batch 25 to 49.
- Launch cost reaches about 30% of a decode step in their analytical estimate.
- Continuous batching does not raise fragment fill, since rows equal batch size. Rows can only come from speculative, tree or multi-token decoding (fills the fragment at 8 tokens per request and batch 8).

## Limits
- The authors do not claim the values transfer to other H100 SKUs, tensor-parallel setups, FP8 paths, or production traces with partial prefix-cache hits.
- No step budget for a serving engine with async scheduling, and no mechanism (R09:L126).

## Stated future work
No explicit future-work statement found. The discussion names levers: batch to the compute-memory crossover, "cross-request token packing or persistent decode kernels".

## Engine support
unknown (measurement study; nothing to merge).

## Sources
- R09:L126
- https://arxiv.org/html/2609.12923 (abstract, Sec. 4, Sec. 6, Sec. 8)
