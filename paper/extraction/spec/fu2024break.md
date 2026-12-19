# Lookahead Decoding: Break the Sequential Dependency of LLM Inference Using Lookahead Decoding
- bibkey: fu2024break / group: lookup-draft / year: 2024 / venue: arXiv
## Problem
Draft models are hard to obtain and do not generalize. Decoding is memory bandwidth bound, so GPU compute sits unused.
## Mechanism
A lookahead branch runs Jacobi-style parallel guesses over a window of future positions and collects n-grams into a pool. A verification branch checks n-grams from the pool whose first token matches the last token. Both run in one forward pass with a special attention mask. Lookahead Parallelism spreads the branches across GPUs.
## Step budget part
No draft model. Each forward pass of the target processes (W+G)*(N-1) extra input tokens. The paper gives 120x, 80x and 56x extra FLOPs per decode step for 7B, 13B and 34B models. The n-gram pool is per-request state (R04:L9).
## Evaluated under
- Hardware: S1 uses A100 80GB (7B, 13B, 34B on a single A100; 70B on 2 A100 with pipeline parallelism). S2 is a DGX with 8 A100 40GB. RTX 3090 is shown for comparison.
- Models: LLaMA-2 family models of 7B, 13B, 34B and 70B size.
- Tasks: MT-Bench and code completion tasks.
- Batch size: batch 1 only (the tuned configuration is "for single batch serving").
- Prompt length: not found.
- Sampling: greedy for the main results; sampling is also tested.
- Baselines: Hugging Face greedy search, with and without FlashAttention; prompt lookup in transformers v4.37.
## Results
1.8x on MT-Bench for the 7B model with FlashAttention; 1.5x to 2.3x across datasets; up to 4x on code completion with Lookahead Parallelism on multiple GPUs. With sampling, 1.46x to 1.60x.
## Limits
The authors state: "Lookahead Decoding needs large surplus FLOPs to obtain high speedups. Running in compute-bound environments (e.g., serving with a large batch size) may cause slowdowns." Speedup is lower on GPUs with less compute such as RTX 3090. Ledger (R08:L100): it does not measure Apple GPUs.
## Stated future work
not found
## Engine support
research code only (github.com/hao-ai-lab/LookaheadDecoding; LMSYS blog R04:L9).
## Sources
- Ledger rows for this paper: R04:L10, R04:L114, R08:L100
- Fetched in this run: https://arxiv.org/html/2402.02057 ; arXiv API record for arxiv:2402.02057
- Engine and other ledger rows: R04:L9
