# Scissorhands: Scissorhands: Exploiting the Persistence of Importance Hypothesis for LLM KV Cache Compression at Test Time
- liu2023scissorhands / token-eviction / 2023 / arXiv
## Problem
The KV cache can exceed the model size. The paper's example: at batch 128 and length 2048 it needs about 950 GB, three times the weights. That limits batch size.
## Mechanism
Hypothesis: tokens that had large attention influence at one step stay influential later. Keep the KV of those pivotal tokens and drop the rest so the cache stays under a fixed budget. No fine-tuning.
## Step budget part
Memory that limits batch size. The paper states that KV compression "translates almost linearly into an increase in the batch size".
## Evaluated under
Servers with 4 A100 40GB. OPT models up to OPT-66B. Accuracy on C4 language modeling and few-shot Hellaswag, MathQA, PIQA, Winogrande. Baseline: the uncompressed model. The fetched sections report memory and accuracy only; no throughput, step time or request-rate measurement was found.
## Results
KV cache memory down by up to 5x without loss of model quality (abstract). Can be combined with 4-bit quantization.
## Limits
Stated: largest model tested is OPT-66B; the authors cannot explain how training produces the pattern. Ledger: hypothesis tested on benign data only; later work calls the assumption fragile (R01:L46).
## Stated future work
"It may be worth investigating the relationship between repetitive attention patterns and undesired generations."
## Engine support
research code only. No engine row in the ledger.
## Sources
R01:L46; https://arxiv.org/html/2305.17118.
