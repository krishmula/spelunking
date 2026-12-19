# SpecDec++: Boosting Speculative Decoding via Adaptive Candidate Lengths
- bibkey: huang2024specdec / group: tree-adaptive / year: 2024 / venue: COLM 2025
## Problem
The draft length K is set by simple heuristics, which is not optimal.
## Mechanism
Model the choice of draft length as a Markov Decision Process. The optimal policy is a threshold rule: stop drafting when the probability of at least one rejection exceeds a threshold. A small acceptance prediction head on the draft model estimates that probability at each draft token.
## Step budget part
Adds a small prediction head on the draft model; the paper says its cost is negligible. Otherwise the same cost as a separate draft model.
## Evaluated under
- Hardware: 2 NVIDIA A100-80G; the 70B target is split across both and the 7B draft sits on one.
- Pair: llama-2-chat 7B draft and llama-2-chat 70B target, in bfloat16. An appendix adds Gemma models.
- Datasets: Alpaca, HumanEval, GSM8K.
- Batch size: not found; the ledger records it as a batch 1 style evaluation (R04:L38).
- Prompt length: not found.
- Sampling temperature: not found.
- Baseline: speculative decoding with the best fixed K.
## Results
Alpaca: 2.04x against 1.90x for the fixed K baseline (7.2% better). GSM8K: 2.26x against 2.07x (9.4%). HumanEval: 2.23x against 2.00x (11.1%). An oracle that knows acceptance in advance would reach 2.92x on the same pair.
## Limits
The paper says it "focuses on the algorithmic aspects of speculative decoding with few assumptions on the system/hardware level implementations". Ledger (R04:L38): a single 7B and 70B pair; no serving batch effects.
## Stated future work
"We leave for future work the adaptation of our analysis and technique to the large-batchsize, long-context settings."
## Engine support
research code only (github.com/Kaffaljidhmah2/SpecDec_pp).
## Sources
- Ledger rows for this paper: R04:L38
- Fetched in this run: https://arxiv.org/html/2405.19715 ; arXiv API record for arxiv:2405.19715
