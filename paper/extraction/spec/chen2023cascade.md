# Cascade Speculative Drafting (CS Drafting): Cascade Speculative Drafting for Even Faster LLM Inference
- bibkey: chen2023cascade / group: separate-draft / year: 2023 / venue: NeurIPS 2024
## Problem
The draft model itself decodes autoregressively, and it spends the same time on every draft position even though later positions are rejected more often.
## Mechanism
Vertical cascade: a smaller model drafts for the draft model, down to a statistical Max-Gram model, so no neural model decodes autoregressively. Horizontal cascade: use larger drafters for early positions and cheaper ones for later positions. The output distribution of the target is preserved.
## Step budget part
Adds forward passes of several draft models of different sizes per decode step, and their weights in memory. It lowers total drafting time per accepted token.
## Evaluated under
- Hardware: a single NVIDIA A40.
- Models: FLAN-T5 family (FLAN-T5-small and FLAN-T5-base as drafts); Vicuna-7B target with a 68M Vicuna draft, with tree attention.
- Tasks: GSM8K and MMLU, zero-shot.
- Batch size: not found.
- Prompt length: not found.
- Sampling: temperature 0 (greedy) by default.
- Baseline: autoregressive decoding and standard speculative decoding.
## Results
Up to 81% additional speedup over standard speculative decoding. The paper reports both a standardized walltime improvement and raw walltime.
## Limits
The authors state that "the outcome might differ on a system with different hardware configurations". Ledger (R05:L81): sequential latency focus, no serving load.
## Stated future work
Combining CS Drafting with other speculative decoding designs: "We leave the exploration of more advanced combinations as future work".
## Engine support
research code only (github.com/lfsszd/CS-Drafting).
## Sources
- Ledger rows for this paper: R05:L81
- Fetched in this run: https://arxiv.org/html/2312.11462 ; arXiv API record for arxiv:2312.11462
