# Draft & Verify: Lossless Large Language Model Acceleration via Self-Speculative Decoding
- bibkey: zhang2023draft / group: self-draft / year: 2023 / venue: ACL 2024
## Problem
Speculative decoding needs an auxiliary draft model, which costs training and memory.
## Mechanism
Draft with the target model itself while skipping a chosen set of intermediate layers. Verify the draft with the full model in one forward pass. The skipped layer set is found offline by Bayesian optimization. An adaptive rule stops drafting early based on confidence.
## Step budget part
Adds draft forward passes through a subset of the target layers. No extra weights and no extra memory, per the paper.
## Evaluated under
- Hardware: A100-40GB for LLaMA-2-13B, LLaMA-2-13B-Chat and CodeLLaMA-13B; an A100-80GB is also used.
- Models: LLaMA-2 and its variants (13B models are named; LLaMA-2-70B is discussed).
- Tasks: CNN/DM, XSum, HumanEval.
- Batch size: not found; the authors list batched decoding as something still to adapt.
- Prompt length: not found.
- Sampling: temperature 0.0 and 0.2.
- Baseline: autoregressive decoding of the same model.
## Results
Speedups from 1.210x to 1.992x at temperatures 0.0 and 0.2 on summarization. 1.345x and 1.456x on HumanEval. A static draft length of K=4 gives only 1.44x.
## Limits
The authors state that Bayesian optimization of the skipped layers "may require several hours" (offline, once per model), and that without training only a limited number of layers can be skipped before acceptance drops. Ledger (R04:L15): skipped-layer KV for drafted tokens must be filled at verify time; batch behavior unknown.
## Stated future work
"For future work, we aim to explore more sophisticated model compression strategies to further accelerate the drafting stage for low-resource scenarios." Also: "we can refer to FlashAttention and vLLM and similar works to further adapt our technique for batched decoding."
## Engine support
research code only (code released through OpenReview; no ledger row shows engine adoption).
## Sources
- Ledger rows for this paper: R04:L15, R08:L104
- Fetched in this run: https://arxiv.org/html/2309.08168 ; arXiv API record for arxiv:2309.08168
