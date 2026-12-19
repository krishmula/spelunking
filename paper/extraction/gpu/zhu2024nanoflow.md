# NanoFlow: NanoFlow: Towards Optimal Large Language Model Serving Throughput
- zhu2024nanoflow / phase-splitting / 2024 / arXiv

## Problem
LLM serving is assumed to be memory-bound. The paper shows end-to-end serving is compute-bound for most workloads. Yet engines run compute-bound, memory-bound and network-bound operations one after another on a GPU, so compute sits unused during the other two kinds.

## Mechanism
Intra-device parallelism. The batch is split into smaller nano-batches and each operation is duplicated to run per nano-batch, so compute, memory and network operations overlap on one GPU. A search picks the number, size, order and GPU share of nano-batches while accounting for interference. SGLang credits NanoFlow for the idea of running the CPU scheduler one batch ahead of the GPU (R09:L2).

## Step budget part
Idle time. It overlaps operations that would otherwise leave part of the GPU waiting inside a forward pass.

## Evaluated under
- Hardware: 8 A100 80GB SXM on NVLink.
- Models: LLaMA-2-70B in detail (TP=8), plus 5 others including Mixtral 8x7B and LLaMA-3-8B. FP16.
- Workload: Splitwise conversation trace (about 20,000 requests), LMSYS-Chat-1M and ShareGPT (50,000 sampled), and constant lengths. Offline throughput and online request rates.
- SLO: 200 ms normalized latency for the online test.
- Baselines: vLLM v0.5.3.post1 (with chunked prefill), DeepSpeed-FastGen v0.2.3, TensorRT-LLM v0.8.0.

## Results
- 1.91x throughput over the best baseline with practical workloads; 50% to 72% of the optimal throughput across models; 68.5% in the best case for LLaMA-2-70B.
- Dataset lengths: 4.18x over vLLM, 3.45x over DeepSpeed-FastGen, 1.91x over TensorRT-LLM.
- Constant lengths: 2.62x over vLLM, 2.78x over DeepSpeed-FastGen, 1.73x over TensorRT-LLM.

## Limits
- Targets throughput. Baselines are 2024 engines (R09:L11).
- It does not show gains for small decode batches bound by latency (R09:L11).
- Main results use 8 GPUs with tensor parallelism.

## Stated future work
not found

## Engine support
merged in SGLang for one part: SGLang v0.4 runs the CPU scheduler one batch ahead of the GPU and credits the idea to NanoFlow; it is on by default (R09:L2). vLLM later made async scheduling the default (R09:L5). Nano-batching itself: research code only.

## Sources
- R09:L11, R09:L2, R09:L5
- https://arxiv.org/html/2408.12757 (abstract, Sec. 6.1, 6.2, conclusion)
