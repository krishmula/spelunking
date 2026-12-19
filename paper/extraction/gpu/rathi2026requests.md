# Feather: Requests of a Feather Must Flock Together: Batch Size vs. Prefix Homogeneity in LLM Inference
- rathi2026requests / continuous-batching / 2026 / arXiv

## Problem
Engines fill each decode step with as many requests as GPU memory allows. With shared prompt prefixes, a smaller batch where all requests share one prefix can make more tokens per second than a larger mixed batch, because KV reads have better locality. Prefix-aware schedulers also spend a lot of CPU time finding shared prefixes with radix-tree walks.

## Mechanism
Feather is a scheduler that uses reinforcement learning to trade batch size against prefix sameness when it forms a batch. A Chunked Hash Tree (C++) finds shared prefixes fast and avoids tree walks. It works at batch formation only and is a thin layer on vLLM and SGLang.

## Step budget part
Requests sharing one decode step (batch size). It picks which requests share a decode step, and shows that the largest batch is not always the fastest.

## Evaluated under
- Hardware: 1 RTX 6000 Ada (48 GB, 96 MB L2). 1 A100-80GB for the PAT comparison.
- Models: Qwen 0.5B, 1.5B, 8B; Llama 3 8B; LongChat 13B.
- Batch size: maximum batch size fixed at 500. vLLM 0.13.0 with FlashAttention-2.
- Workload: L-Eval (2.7K to 210.5K tokens) and LongBench (4K to 10K tokens), lengths pruned per experiment. Poisson arrivals. Shared prefix lengths 1K to 10K tokens.
- SLO: none. Metric is decode and end-to-end throughput.
- Baselines: vLLM FCFS; SGLang FCFS, LPM and DFS-Weight; DynamicBatching and PAT on vLLM. Prefix caching on for all.

## Results
- 2x to 10x higher end-to-end throughput than vLLM FCFS and the other baselines for shared prefixes of 1K to 10K tokens. 10x over vLLM FCFS at 100 prefix groups.
- No worse than the baseline when there is too little prefix sharing.
- SGLang LPM and DFS-Weight batch formation took 46.62 s (31.2%) and 92.15 s (51.8%) of run time in their test (R03:L45).

## Limits
- One GPU only. Datacenter or workstation GPU setting (R03:L45).
- Throughput only; no TTFT or TPOT SLO is evaluated.
- Gains need prefix-sharing workloads.

## Stated future work
"As future work, we aim to more tightly integrate Feather with prefix-aware attention kernels." Also: "we plan to extend this approach to distributed and multi-GPU settings."

## Engine support
research code only. The authors built it as a layer on vLLM and SGLang; no upstream PR was found in the ledger.

## Sources
- R03:L45
- https://arxiv.org/html/2605.06046 (abstract, Sec. 3 setup, Sec. 5.1, conclusion)
