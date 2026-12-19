# EAGLE-3: Scaling up Inference Acceleration of Large Language Models via Training-Time Test
- bibkey: li2025eagle / group: self-draft / year: 2025 / venue: arXiv
## Problem
EAGLE gains little from more training data because its draft head must predict features.
## Mechanism
Drop feature prediction and predict tokens directly. Fuse low, middle and high layer features of the target into the input of a single decoder layer. Train with "training-time test", which simulates multi-step drafting during training.
## Step budget part
Adds forward passes of a single-layer draft head and its KV cache (about 1/36 of the target KV for Qwen3-4B by layer count, R04:L210), storage of three layers of target features per request, and a wider verification pass.
## Evaluated under
- Hardware: one H100 for the SGLang runs; the vLLM run is labelled RTX 3090 in the text and A100 in the table caption; hardware for the main latency tables: not found.
- Targets: Vicuna-13B, LLaMA-Instruct 3.1 8B, LLaMA 3.3 70B, and reasoning models.
- Engines: SGLang v0.4.4 and vLLM for the batch tests, run with a chain of length 3 and no tree.
- Batch size: main results at batch 1; SGLang batch 2 to 64; vLLM batch 2 to 56.
- Dataset for batch tests: MT-Bench. Prompt length: not found.
- Sampling: temperature 0 and temperature 1.
- Baselines: vanilla autoregressive decoding; the same engine without speculative decoding for batch tests.
## Results
Up to 6.5x at batch 1 (range 3.0x to 6.5x), about 1.4x over EAGLE-2. Acceptance length on MT-bench 6.65, 6.13, 5.63 for Vicuna-13B, L3.1-8B, L3.3-70B (R04:L6). SGLang on H100, L3.1-8B: 1.81x at batch 2, 1.62x at batch 8, 1.48x at batch 16, 1.32x at batch 32, 1.38x at batch 64; EAGLE-1 falls to 0.93x at batch 24. vLLM: 1.75x at batch 2 down to 1.01x at batch 56; EAGLE-1 0.71x at batch 56 (R04:L6, R04:L35).
## Limits
The authors state "Due to the GPU constraint, we are unable to test EAGLE-3 on the 405B and 671B models". Ledger (R04:L6, R04:L35, R05:L124): no draft KV size; short context, one model, one dataset for the batch tests; hardware labelling is inconsistent; it does not show where the gain reaches zero.
## Stated future work
not found
## Engine support
merged in SGLang and vLLM. The paper thanks the SGLang team "for merging and evaluating EAGLE-3 in the SGLang environment"; SGLang PR #12002 merged EAGLE3 with DP attention (R05:L155); vLLM docs list it as a speculative decoding feature (R04:L128, R04:L27).
## Sources
- Ledger rows for this paper: R04:L6, R04:L35, R04:L210, R05:L124, R08:L5
- Fetched in this run: https://arxiv.org/html/2503.01840 ; arXiv API record for arxiv:2503.01840
- Engine and other ledger rows: R05:L155, R04:L128
