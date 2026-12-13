# CPU-induced slowdowns: Characterizing CPU-Induced Slowdowns in Multi-GPU LLM Inference
- chung2026characterizing / continuous-batching / 2026 / IISWC 2026

## Problem
Multi-GPU serving often slows down because the CPU cannot keep the GPUs busy, not because the GPUs are full. With few CPU cores, kernel launches are late, communication stalls and tokenization gets slow. Agent workloads make it worse: long contexts add tokenization work while prefix-cache hits remove GPU prefill work.

## Mechanism
A measurement study. It restricts CPU cores per job by affinity and measures TTFT, kernel launch delay and shared-memory broadcast contention. The mitigation it tests is giving the job more CPU cores.

## Step budget part
Idle time. The GPU waits for the host to tokenize, schedule and launch kernels.

## Evaluated under
- Hardware: H100, H200 and RTX Pro 6000 servers, 4-GPU (TP=4) and 8-GPU (TP=8). Intel CPUs, SMT off, CPU cores limited by affinity (for example 16 cores with 4 H100).
- Engine: vLLM v0.21.0 V1 engine with CUDA graphs, prefix caching, torch.compile and async scheduling on.
- Models: Llama 3.1 8B, Qwen3 30B (MoE, 3B active), Llama 3.1 70B.
- Load: a measured probe request plus periodic load at a set rate: 8 or 16 requests/s for the Llama models, 2 or 4 requests/s for Qwen3 30B.
- SLO: none stated. Baseline: the same server with fewer CPU cores.

## Results
- CPU-starved setups often time out under moderate load. Enough CPU cores cut TTFT by 1.47x to 7.11x across setups, with no extra GPU.
- Tokenization is up to about 80% of TTFT at long sequences and large batches.

## Limits
- NVIDIA GPUs with Intel CPUs and SMT off only. Results may differ on Grace Hopper or high-core-count AMD hosts.
- Numbers are for vLLM. SGLang and TensorRT-LLM were analyzed by structure only.
- Multi-GPU only; no single-GPU step budget.

## Stated future work
"full quantitative validation across frameworks remains future work." On mitigations beyond adding cores: "We therefore leave the design of practical mechanisms to future work."

## Engine support
unknown (measurement study). Related shipped fix: vLLM async scheduling is on by default (R09:L5), and this study ran with it on.

## Sources
- R09:L10, R09:L5
- https://arxiv.org/html/2603.22774 (abstract, Sec. III, Sec. IV, Sec. VI-D); arXiv comment "Accepted to IISWC 2026"
