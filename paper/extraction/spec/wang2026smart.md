# SMART: When is it Actually Worth Expanding a Speculative Tree?
- bibkey: wang2026smart / group: tree-adaptive / year: 2026 / venue: ECCV 2026
## Problem
Trees built to maximize likelihood or accepted tokens ignore cost. Drafting and verifying big trees can grow super-linearly, so speedup turns negative as batch size grows or the GPU saturates.
## Mechanism
Treat tree growth as a sequence of decisions. Expand a node only when its marginal benefit to cost ratio exceeds the current tree-level speedup, under a per-request budget B = B_verify / b where b is the batch size. Training-free; plugs into EAGLE-3 and MSD.
## Step budget part
Same extra cost as the host method (draft head forward passes and a tree verification pass), but the tree is cut to fit a verification token budget.
## Evaluated under
- Hardware: RTX Pro 6000 and L40S.
- LLMs: LLaMA-3.1-Instruct-8B, LLaMA-3.3-70B, Vicuna-1.3-13B, DeepSeek-R1-Distill-LLaMA-8B. Multimodal models: LLaVA-1.5-7B, LLaVA-1.5-13B, Qwen2-VL-7B-Instruct.
- Tasks: MT-Bench, HumanEval, GSM8K and multimodal benchmarks.
- Batch size: batch 1 up to batch 32 on RTX Pro 6000 and up to batch 12 on L40S.
- Prompt length: not found.
- Sampling: temperature 0 and temperature 1.
- Baselines: EAGLE-3 and MSD, plus SPS, EAGLE, EAGLE-2, GRIFFIN.
## Results
Average additional speedup of 20.0% on multimodal models and 15.4% on LLMs. EAGLE-3 plus SMART gains 19.6% at temperature 0 and 15.4% at temperature 1 on average across LLMs. The MSD baseline degrades from 2.20x at batch 1 to 0.82x at batch 32 on RTX Pro 6000, and from 1.82x at batch 1 to 0.90x at batch 12 on L40S. At batch 16 on RTX Pro 6000 a verification budget of 200 tokens is best.
## Limits
The authors state: "Due to limited compute resources, we only evaluate SMART on RTX Pro 6000 and L40S GPUs, and do not include other data-center accelerators such as A100, H100, or H200." Ledger (R06:L157): whether calibration is offline or online is unclear from the abstract.
## Stated future work
not found
## Engine support
unknown
## Sources
- Ledger rows for this paper: R06:L157
- Fetched in this run: https://arxiv.org/html/2604.09731 ; arXiv API record for arxiv:2604.09731
