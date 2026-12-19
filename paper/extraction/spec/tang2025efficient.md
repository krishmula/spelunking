# EAGLE at Meta scale: Efficient Speculative Decoding for Llama at Scale: Challenges and Solutions
- bibkey: tang2025efficient / group: self-draft / year: 2025 / venue: arXiv
## Problem
Speculative decoding methods are benchmarked at batch 1. Running tree attention and multi-round drafting on GPU at production batch sizes and variable traffic is hard.
## Mechanism
Training and inference changes to run EAGLE based speculative decoding for Llama models in production. Draft tree tokens are flattened into one sequence for verification. Paged KV applies to the prefix only, with separate base and draft caches and extra tree padding per block so drafted tokens do not cross block boundaries (R05:L65). The batch dimension is marked dynamic to avoid recompilation.
## Step budget part
Adds draft head forward passes (three tokens per decode step in the example), a separate draft KV cache, tree padding in the KV block allocation, and a wider verification pass.
## Evaluated under
- Hardware: 8 NVIDIA H100 GPUs.
- Targets: Llama3.3 70B, Llama4 Maverick, Llama4 Scout.
- Batch size: batch 1 for the headline latency; several larger batch sizes at 8k context; also 3 days of online traffic for Llama 3.3 70B.
- Context length: 8k in the batch sweep.
- Sampling: temperature 0, top-p 0.9; chain draft with speculation length 3 for acceptance measurements.
- Baselines: vLLM at batch 1; the same system without speculative decoding at large batch.
## Results
Llama4 Maverick decodes at about 4 ms per token at batch 1 on 8 H100, about 10% faster than the previous best known method. 10% to 30% faster than vLLM at batch 1. At large batch sizes EAGLE gives 1.4x to 2.0x.
## Limits
Ledger (R05:L65): the memory cost of tree padding and its effect on the largest batch size are not quantified. Ledger (R08:L67): no open traces and no expert parallel results. Ledger (R06:L73): no queueing, TTFT or overload findings in the abstract.
## Stated future work
not found
## Engine support
unknown (a production system inside Meta; no ledger row shows the code in an open engine).
## Sources
- Ledger rows for this paper: R05:L65, R05:L172, R06:L73, R08:L67
- Fetched in this run: https://arxiv.org/html/2508.08192 ; arXiv API record for arxiv:2508.08192
