# DFlash: Block Diffusion for Flash Speculative Decoding
- bibkey: chen2026dflash / group: separate-draft / year: 2026 / venue: ICML 2026
## Problem
Autoregressive drafting is serial and caps practical speedup at about 2x to 3x.
## Mechanism
A small block diffusion model (5 layers by default, 8 for Qwen3 Coder) drafts a block of tokens (block size 16, or 10 in SGLang runs) in one forward pass. Hidden features from several target layers are fused and injected into the key and value projections of every draft layer, and stored in the draft KV cache.
## Step budget part
Adds one draft forward pass per decode step, draft weights, and a draft KV cache built from target features. The target verifies a whole block per request, so the verification batch is wider. The authors note this raises verification cost when the GPU is compute-bound.
## Evaluated under
- Hardware: NVIDIA H200 for the main tables; a single B200 for the SGLang runs.
- Engine: Transformers backend for main results; SGLang with Spec-v2 overlap scheduling for serving runs.
- Targets: Qwen3-4B, Qwen3-8B, Qwen3-Coder-30B-A3B-Instruct, LLaMA-3.1-8B-Instruct.
- Batch size: main tables are single-request; SGLang runs sweep batch 1 to 32 (reported as concurrency).
- Output length: at most 2048 generated tokens. Prompt length: not found.
- Sampling: greedy (temperature 0) and sampling.
- Baselines: autoregressive decoding and EAGLE-3.
## Results
Over 6x lossless speedup on some tasks, up to 2.5x higher than EAGLE-3. Average 4.9x under greedy decoding on Qwen3. Ledger (R04:L16): Qwen3-8B greedy acceptance length 6.49 and 4.86x, against EAGLE-3 at 2.96 to 3.40 and 1.76x to 2.02x. SGLang on B200: 5.1x at batch 1 falls to 2.8x at batch 32; LLaMA-3.1-8B falls from 2.4x to 1.6x; EAGLE-3 with 60 draft tokens is below 1x at batch 32.
## Limits
The authors state "large blocks can increase verification cost under compute-bound settings (e.g., large batch sizes)". Ledger (R04:L16): no draft KV memory figure; no treatment of preemption or rollback of the draft KV. Ledger (R08:L12): nothing above 30B or with tensor parallelism.
## Stated future work
"We leave adaptive block-size scheduling to future work."
## Engine support
merged in SGLang (docs and PRs treat DFLASH as a built-in mode: R05:L97, R04:L70) and usable in vLLM (dynamic speculative decoding docs say it was tested with DFlash: R04:L129).
## Sources
- Ledger rows for this paper: R04:L16, R04:L193, R04:L232, R05:L226, R08:L12
- Fetched in this run: https://arxiv.org/html/2602.06036 ; arXiv API record for arxiv:2602.06036
- Engine and other ledger rows: R05:L97, R04:L70, R04:L129
