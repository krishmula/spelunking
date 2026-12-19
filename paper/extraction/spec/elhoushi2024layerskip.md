# LayerSkip: Enabling Early Exit Inference and Self-Speculative Decoding
- bibkey: elhoushi2024layerskip / group: self-draft / year: 2024 / venue: ACL 2024
## Problem
A separate draft model costs memory and complexity. Early exit alone loses accuracy.
## Mechanism
Train with layer dropout and an early exit loss so that early layers predict well through the shared output head. At inference, draft by exiting at layer E, then verify and correct with the remaining layers. Draft and verify share one KV cache plus an exit query cache.
## Step budget part
Adds draft forward passes through the first E layers only; no extra model. Verification reuses the early-layer activations, so the remaining layers are the only extra work. The paper claims a smaller memory footprint than other speculative decoding approaches.
## Evaluated under
- Hardware: NVIDIA H100 for most tables; A100 for a finetuned Llama1 7B HumanEval run; one task-specific run on CPU.
- Models: Llama2 7B and 13B (continual pretraining), Llama 1.5B and 7B (pretraining from scratch, finetuning).
- Tasks: CNN/DM, XSUM, HumanEval, TOPv2.
- Batch size: not found in the paper text read; the ledger records it as a batch 1 evaluation (R04:L13).
- Output length: at most 512 generated tokens in the comparison with Draft & Verify.
- Sampling: greedy decoding.
- Baselines: autoregressive decoding and Draft & Verify.
## Results
Up to 2.16x on CNN/DM summarization, 1.82x on coding, 2.0x on TOPv2 semantic parsing; range 1.34x to 2.16x by task. One reported set of token acceptance rates: 76.0% at exit layer 6, 97.2% at layer 12, 98.9% at layer 18.
## Limits
The authors state the method "requires finetuning a model or pretraining it with our recipe", that the new hyperparameters need tuning to avoid a drop in last layer accuracy, and that pretraining with layer dropout needs a higher learning rate. Ledger (R04:L13, R05:L82): batch 1 evaluation; no batch or serving study; no rollback cost of the shared KV for rejected tokens in paged serving.
## Stated future work
"In the future, we would like to increase the accuracy of early-exit layers in order to obtain better speedups during self-speculative decoding. We can also explore dynamic conditions to determine a different exit layer for each token".
## Engine support
research code only (github.com/facebookresearch/LayerSkip; no ledger row shows it in vLLM, SGLang, TGI, llama.cpp or MLX).
## Sources
- Ledger rows for this paper: R04:L13, R04:L119, R05:L82, R08:L105
- Fetched in this run: https://arxiv.org/html/2404.16710 ; arXiv API record for arxiv:2404.16710
