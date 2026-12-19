# DISCO (dynamic speculation lookahead): Dynamic Speculation Lookahead Accelerates Speculative Decoding of Large Language Models
- bibkey: mamou2024dynamic / group: tree-adaptive / year: 2024 / venue: arXiv
## Problem
Using the same number of draft tokens at every decode step is not optimal.
## Mechanism
A classifier decides after each draft token whether the draft model should keep going or hand over to the target for verification. The output is unchanged.
## Step budget part
Adds a small classifier call per draft token. Otherwise the same cost as a separate draft model.
## Evaluated under
- Hardware: a single A100 80GB.
- Target and draft models: not found in the text read.
- Datasets: four, including MBPP, HumanEval, CNN-DM and Alpaca.
- Batch size: not found; the ledger records a single-request setting (R04:L39).
- Prompt length: not found.
- Sampling: greedy (temperature 0).
- Baselines: the best static draft length tuned on validation data; a previously known dynamic heuristic (Gante 2023); an oracle.
## Results
Average speedup gain of 10.3% over the optimal static draft length and 31.4% over the dynamic heuristic, with the same output text. An oracle shows a potential gain of up to 39% over static lengths.
## Limits
Ledger (R04:L39): single-request setting; no batching or serving load.
## Stated future work
On methods that train a draft per dataset and use a static draft length: "we believe that DISCO can be beneficially applied to these approaches, we leave this research for future work".
## Engine support
unknown
## Sources
- Ledger rows for this paper: R04:L39
- Fetched in this run: https://arxiv.org/html/2405.04304 ; arXiv API record for arxiv:2405.04304
