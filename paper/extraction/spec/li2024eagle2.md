# EAGLE-2: Faster Inference of Language Models with Dynamic Draft Trees
- bibkey: li2024eagle2 / group: self-draft / year: 2024 / venue: arXiv
## Problem
Static draft trees assume acceptance depends only on position. Acceptance also depends on context.
## Mechanism
The EAGLE draft head is well calibrated: its confidence approximates the acceptance rate. EAGLE-2 grows the draft tree by expanding the highest value nodes, then reranks all nodes and keeps the top m for verification. No extra training.
## Step budget part
Same extra cost as EAGLE (draft head forward passes and a wider verification pass). The tree shape now changes per decode step.
## Evaluated under
- Hardware: not found (the ledger also records that the page states no hardware, R08:L4).
- Targets: Vicuna 7B, 13B; LLaMA2-Chat 7B, 13B, 70B; LLaMA3-Instruct 8B, 70B.
- Tasks: six tasks including MT-bench, HumanEval, CNN/DM.
- Batch size: not found.
- Prompt length: not found.
- Sampling: temperature 0 and temperature 1.
- Baselines: vanilla autoregressive decoding (1.00x), standard speculative sampling with Vicuna-68M, Medusa, Lookahead, PLD, EAGLE.
## Results
Speedup ratios of 3.05x to 4.26x, 20% to 40% faster than EAGLE-1; overall range 2.5x to 5x, with up to 5x on code generation. On MT-bench about 2x faster than Medusa and about 2.3x faster than Lookahead.
## Limits
Ledger (R08:L4): the paper states no hardware or batch size and has no limitations section; it says nothing about batch size above 1 or serving.
## Stated future work
not found
## Engine support
unknown for the dynamic tree itself. vLLM and SGLang list the EAGLE family (R04:L128, R04:L46), and SGLang has a PR for tree drafting with top-k above 1 (R05:L102), but no ledger row names EAGLE-2.
## Sources
- Ledger rows for this paper: R04:L5, R08:L4
- Fetched in this run: https://arxiv.org/html/2406.16858 ; arXiv API record for arxiv:2406.16858
- Engine and other ledger rows: R04:L128, R04:L46, R05:L102
