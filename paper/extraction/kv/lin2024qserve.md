# QServe (QoQ): QServe: W4A8KV4 Quantization and System Co-design for Efficient LLM Serving
- lin2024qserve / kv-quantization / 2024 / arXiv
## Problem
INT4 methods speed up low-batch edge inference but not large-batch cloud serving, because dequantizing weights or partial sums on GPUs costs 20 to 90% of runtime (abstract).
## Mechanism
QoQ: 4-bit weights, 8-bit activations, 4-bit KV cache. Progressive group quantization keeps dequantization cheap so W4A8 matmuls run on INT8 tensor cores. SmoothAttention reduces the accuracy loss of the 4-bit KV cache. KV cache uses per-head asymmetric INT4. Custom CUDA kernels in the QServe library.
## Step budget part
Memory that limits batch size. The metric is maximum throughput within the same memory; the paper also notes 4-bit KV raises the peak rate of decode attention.
## Evaluated under
1 NVIDIA A100 and 1 L40S. Seven models, including Llama-3-8B, Llama-2-7B and Qwen1.5-72B. Metric: maximum achievable throughput within the same memory, input 1024 tokens and output 512 tokens. Ablation: 64 requests on L40S. Baselines: TensorRT-LLM v0.9.0 (FP16, W8A8, W4A16), Atom, QuaRot; paged attention on for all but QuaRot.
## Results
Maximum throughput versus TensorRT-LLM: Llama-3-8B 1.2x on A100 and 1.4x on L40S; Qwen1.5-72B 2.4x on A100 and 3.5x on L40S. QServe on L40S beats TensorRT-LLM on A100 for six of eight models.
## Limits
The ablation notes that quantizing the KV cache to 4 bits lowers accuracy again before SmoothAttention. Ledger: quality on standard benchmarks only; no workload-shift analysis; MLSys 2025 venue is from secondary sources and unverified (R01:L169).
## Stated future work
not found
## Engine support
research code only (QServe is the authors' own library). Production 4-bit KV exists separately as NVFP4 in TensorRT-LLM and experimentally in SGLang (R03:L122, R01:L167); the ledger does not link them to QoQ.
## Sources
R01:L169, R03:L122, R01:L167; https://arxiv.org/html/2405.04532.
