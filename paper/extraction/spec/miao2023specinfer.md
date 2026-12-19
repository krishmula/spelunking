# SpecInfer: Accelerating Generative Large Language Model Serving with Tree-based Speculative Inference and Verification
- bibkey: miao2023specinfer / group: tree-adaptive / year: 2023 / venue: ASPLOS 2024
## Problem
With a single drafted sequence, the chance that the draft matches the target decays exponentially with length.
## Mechanism
One or more small speculative models (SSMs) produce a token tree: each node is a candidate token sequence. The target verifies the whole tree in one forward pass with a topology-aware causal mask and a tree-shaped KV cache. Multi-step speculative sampling keeps the output distribution for stochastic decoding.
## Step budget part
Adds SSM forward passes and a verification pass over all tree nodes (tree width up to 5, depth 8 in the tables), plus KV for all tree nodes stored in tree form (R04:L2).
## Evaluated under
- Hardware: two AWS g5.12xlarge instances, each with four NVIDIA A10 24GB GPUs, connected by 100 Gbps Ethernet.
- Targets: LLaMA-7B, OPT-13B, OPT-30B, LLaMA-65B. SSMs: LLaMA-68M and OPT-125M.
- Batch size: several, including batch 1, 2 and 4 or more.
- Speculation length 8. Prompt length: not found.
- Sampling: greedy and stochastic decoding.
- Baselines: vLLM, Hugging Face TGI and FasterTransformer for distributed inference; an offloading baseline for single-GPU inference.
## Results
1.5x to 2.8x over existing systems for distributed inference and 2.6x to 3.5x for offloading-based inference. Average verified tokens per decode step with LLaMA-7B and LLaMA-68M at depth 8: 2.2 to 2.7 at width 1 and 2.9 to 3.9 at width 5 for greedy; 1.6 to 1.8 and 2.2 to 2.4 for stochastic (R04:L2).
## Limits
The authors state that the "performance improvement over existing systems reduces as the batch size (i.e., number of concurrent requests) increases", and that at batch 4 and above a wide tree raises verification latency, so a tree width of 2 or 3 is best. Ledger (R04:L2): the text does not say how KV of rejected branches is freed; no paged KV or multi-tenant memory accounting.
## Stated future work
"We acknowledge that dynamically expanding a token tree from an SSM is an opening research problem beyond the scope of this paper, which we leave as future work." Other ways to combine several SSMs (voting, bagging, stacking) are also left as future work.
## Engine support
research code only (built on FlexFlow, github.com/flexflow/FlexFlow).
## Sources
- Ledger rows for this paper: R04:L2, R08:L53
- Fetched in this run: https://arxiv.org/html/2305.09781 ; arXiv API record for arxiv:2305.09781
