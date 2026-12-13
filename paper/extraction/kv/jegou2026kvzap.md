# KVzap: KVzap: Fast, Adaptive, and Faithful KV Cache Pruning
- jegou2026kvzap / token-eviction / 2026 / arXiv
## Problem
Pruning methods "have not yet been adopted in major inference engines due to speed-accuracy trade-offs" (abstract). The accurate method KVzip is too slow.
## Mechanism
Train a small linear or MLP model that predicts KVzip's importance score for each KV pair from the hidden state. Prune pairs below a threshold, so the compression ratio adapts to the input. Applied after attention, in both prefill and decode.
## Step budget part
Bytes read per decode step, once an engine can free the pruned pairs. The paper did not measure this.
## Evaluated under
Models: Qwen3-8B, Llama-3.1-8B-Instruct, Qwen3-32B. Benchmarks: RULER, LongBench, AIME25. Hardware: not found. No batch size, step time, throughput or memory measurement; results are accuracy versus compression ratio through the kvpress library (Hugging Face). Baselines: KVzip and 15 other pruning methods.
## Results
2 to 4x KV cache compression with negligible accuracy loss; top of the KVpress Leaderboard on RULER 4k for Qwen3-8B and Llama-3.1-8B-Instruct.
## Limits
Stated: not training-free; validated only up to 32B; wall-clock speedup and GPU memory savings "was not explored here"; pruning gives non-uniform cache lengths across heads, which needs PagedAttention kernels for variable-length blocks. Ledger: trained on prompts up to 1,250 tokens, so train-test shift is possible; adaptive ratio is untested against inputs that choose low compression (R01:L54, R07:L2).
## Stated future work
"further validation is needed on larger open-source models ... and architectures with sparse attention". "Since KVzap relies only on hidden states, pruning could also be applied before attention to directly accelerate prefilling."
## Engine support
research code only. Evaluated in NVIDIA kvpress, which runs on Hugging Face transformers, not a serving engine (R01:L52, R03:L128). The vLLM request to integrate kvpress is closed (R01:L102).
## Sources
R01:L54, R07:L2, R01:L52, R03:L128, R01:L102; https://arxiv.org/html/2601.07891.
