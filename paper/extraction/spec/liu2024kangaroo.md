# Kangaroo: Lossless Self-Speculative Decoding via Double Early Exiting
- bibkey: liu2024kangaroo / group: self-draft / year: 2024 / venue: arXiv
## Problem
Training a separate draft model is costly. A self-draft that uses many layers is too slow to be a good draft.
## Mechanism
A fixed shallow sub-network of the target plus a small trained adapter is the draft. The remaining layers act as the verifier. Drafting stops as soon as the draft confidence for the current token falls below a threshold (the second early exit).
## Step budget part
Adds forward passes through the shallow layers and a 67M parameter adapter. The paper notes the self-draft latency "may no longer be negligible compared to the large model".
## Evaluated under
- Hardware: NVIDIA V100 GPUs.
- Target: Vicuna-7B.
- Benchmark: Spec-Bench.
- Batch size: batch 1 only ("Under single-sequence verification").
- Prompt length: not found.
- Sampling: greedy setting described; other temperatures not found.
- Baselines: other self-drafting methods on Spec-Bench, including Medusa-1.
## Results
Speedups up to 1.68x on Spec-Bench at batch 1. It outperforms Medusa-1 with 88.7% fewer additional parameters (67M against 591M).
## Limits
Ledger (R08:L107): the headline result is single-sequence only; batch behavior is not shown.
## Stated future work
not found
## Engine support
research code only (github.com/Equationliu/Kangaroo).
## Sources
- Ledger rows for this paper: R08:L107
- Fetched in this run: https://arxiv.org/html/2404.18911 ; arXiv API record for arxiv:2404.18911
