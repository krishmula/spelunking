# Sequoia: Scalable, Robust, and Hardware-aware Speculative Decoding
- bibkey: chen2024sequoia / group: tree-adaptive / year: 2024 / venue: arXiv
## Problem
Earlier tree methods do not scale to large speculation budgets and behave poorly across temperatures.
## Mechanism
A dynamic programming algorithm finds the tree structure that maximizes expected accepted tokens for a given tree size. A sampling-without-replacement verification rule works across temperatures. A hardware-aware optimizer measures the target forward pass time as a function of tree size and picks tree size and depth.
## Step budget part
Adds draft model forward passes for each tree level and a verification pass over the tree: 64 to 128 tokens on-device and 768 tokens in the offloading setting (R06:L156).
## Evaluated under
- Hardware: one A100 for the on-device setting; one L40 for offloading.
- Targets: Llama2-7B, Llama2-13B, Vicuna-33B on A100; Llama3-70B-Instruct offloaded on L40. Drafts: JackFram/Llama-68m and Sheared-Llama-1.3B.
- Datasets: C4, OpenWebText and others.
- Batch size: not stated as a setting; the comparison uses the SpecInfer tree "for batch size 1", so results read as single-request.
- Prompt length: not found.
- Sampling: several temperatures.
- Baselines: SpecInfer and SpecTr trees; Hugging Face incremental decoding (24.2 ms per token on A100); DeepSpeed Zero Inference (5.7 s per token on L40).
## Results
Up to 4.04x, 3.73x and 2.27x for Llama2-7B, Llama2-13B and Vicuna-33B on A100. Offloaded Llama3-70B-Instruct on L40: 0.60 s per token, 9.5x faster than DeepSpeed Zero Inference.
## Limits
The authors state the optimal tree "depends on the exact (average) acceptance rate vector, which depends on the draft/target model pair, temperature value, data domain", and that "The optimal tree also depends on the batch size". Ledger (R06:L156): the cost curve is profiled once offline and does not follow runtime changes such as batch changes. Ledger (R08:L54): no test under continuous batching.
## Stated future work
On whether one tree works across temperatures and domains: "we leave a more thorough analysis of this issue for future work".
## Engine support
research code only (github.com/Infini-AI-Lab/Sequoia).
## Sources
- Ledger rows for this paper: R06:L156, R08:L54
- Fetched in this run: https://arxiv.org/html/2402.12374 ; arXiv API record for arxiv:2402.12374
