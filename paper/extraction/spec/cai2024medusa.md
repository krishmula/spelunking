# Medusa: Simple LLM Inference Acceleration Framework with Multiple Decoding Heads
- bibkey: cai2024medusa / group: self-draft / year: 2024 / venue: arXiv
## Problem
Speculative decoding needs a separate draft model that is hard to obtain and maintain.
## Mechanism
Add several small decoding heads on the last hidden state; head k predicts the token k positions ahead. Candidates are combined into a sparse tree and verified in one forward pass with tree attention. Medusa-1 trains heads on a frozen model. Medusa-2 trains heads together with the model. A typical acceptance rule replaces rejection sampling.
## Step budget part
Adds a few feed-forward heads (no draft KV cache) and a wider verification pass over the candidate tree. The ledger notes a 64 node sparse tree beats a 256 node dense tree (R04:L3).
## Evaluated under
- Hardware for the speed measurements: not found (training used a single A100).
- Models: Vicuna-7B, 13B, 33B and Zephyr-7B.
- Batch size: batch 1 only. The paper says "we focus on the setting with batch size 1 for simplicity".
- Prompt length: not found.
- Sampling: typical acceptance with a temperature threshold; this mode is not lossless.
- Baseline: the default Hugging Face implementation (R08:L1).
## Results
Medusa-1 gives over 2.2x (2.18x on Vicuna-7B). Medusa-2 gives 2.3x to 2.8x (2.83x on Vicuna-7B). By category, coding reaches 3.29x and extraction 3.62x. All at batch 1.
## Limits
Experiments are batch 1 only; larger batch is only profiled in an appendix (R08:L1). Typical acceptance is lossy (R04:L3). Medusa-2 needs finetuning of the backbone with a special recipe. Ledger (R04:L3): KV handling of rejected tree tokens is not described.
## Stated future work
not found. The paper only says the ideas "can be generalized to larger batch-size settings, which are now supported by libraries like TensorRT and Huggingface TGI".
## Engine support
merged in TGI, by the paper's own statement (https://arxiv.org/html/2401.10774, conclusion). The ledger also shows LoRAX serving Medusa adapters (R05:L252).
## Sources
- Ledger rows for this paper: R04:L3, R08:L1
- Fetched in this run: https://arxiv.org/html/2401.10774 ; arXiv API record for arxiv:2401.10774
- Engine and other ledger rows: R05:L252
