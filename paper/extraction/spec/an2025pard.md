# PARD: Accelerating LLM Inference with Low-Cost PARallel Draft Model Adaptation
- bibkey: an2025pard / group: separate-draft / year: 2025 / venue: arXiv
## Problem
EAGLE style draft heads must be trained per target model. A normal separate draft needs one forward pass per draft token.
## Mechanism
Adapts a small autoregressive draft model so that it predicts several future tokens in a single forward pass (parallel draft). The draft is target independent: one draft works for a family of targets. A conditional drop-token training method cuts adaptation cost by 3x.
## Step budget part
Adds one draft model forward pass per decode step instead of several, plus the draft weights and draft KV cache. The target forward pass covers the drafted tokens.
## Evaluated under
- Hardware: one A100-40GB.
- Engine: vLLM ("all comparative experiments are conducted on the high-performance vLLM framework").
- Targets: LLaMA3.1-8B and the LLaMA3 and Qwen families; Appendix E covers DeepSeek-Qwen. Drafts: LLaMA3.2-1B and Qwen2.5-0.5B.
- Tasks: HumanEval and other code and text tasks.
- Batch size: main results at batch 1; Appendix D reports batch 1 to 16 on HumanEval.
- Sampling temperature: not found.
- Prompt length: not found.
- Baselines: autoregressive decoding, vanilla speculative decoding, EAGLE, EAGLE-3.
## Results
LLaMA3.1-8B on A100-40GB in vLLM: 264.88 tokens per second, 3.67x over autoregressive decoding, 1.72x over vanilla speculative decoding, 1.15x over EAGLE-3. On code tasks speedups range from 3.20x to 4.44x. Across batch 1 to 16 the speedup ranges from 1.33x to 3.63x; the paper says the bottleneck moves from memory-bound to compute-bound as batch size grows.
## Limits
Ledger (R08:L10): the reported batch range is 1 to 16; behavior above batch 16, with tensor parallelism, or with MoE targets is not shown.
## Stated future work
not found
## Engine support
merged in vLLM (vLLM docs list it as a speculative decoding feature (R04:L128, R04:L27)).
## Sources
- Ledger rows for this paper: R08:L10
- Fetched in this run: https://arxiv.org/html/2504.18583 ; arXiv API record for arxiv:2504.18583
- Engine and other ledger rows: R04:L128, R04:L27
