# Speculative Decoding: Fast Inference from Transformers via Speculative Decoding
- bibkey: leviathan2022fast / group: foundations / year: 2022 / venue: ICML 2023
## Problem
Decoding K tokens takes K serial forward passes of a large model. The paper wants several tokens per forward pass with no change to the outputs.
## Mechanism
A small approximation model drafts gamma tokens one at a time. The target model scores all of them in one parallel forward pass. A modified rejection sampling rule (speculative sampling) accepts a prefix of the draft and resamples the first rejected position, so the output distribution equals the target distribution. No retraining and no architecture change.
## Step budget part
Adds gamma draft model forward passes per decode step, and the target forward pass covers gamma+1 positions instead of 1. The paper states the method raises the number of arithmetic operations in exchange for fewer serial target runs. The ledger notes the added state is a whole separate draft model with its own KV cache (R04:L1).
## Evaluated under
- Hardware: a single TPU-v4.
- Target: T5-XXL (11B). Drafts: existing smaller T5 checkpoints, including T5-base (250M) and T5-small (77M).
- Tasks: WMT EnDe translation and CNN/DM summarization.
- Batch size: batch 1 only. The paper says "We measure walltime improvements with a batch size of 1".
- Prompt length: not found.
- Sampling: temperature 0 (argmax) and temperature 1.
- Baseline: the standard T5X implementation.
## Results
2x to 3x walltime speedup over T5X on T5-XXL at batch 1, with identical outputs. T5-small (77M) gave the highest speedup among the tested drafts. Acceptance and speedup were higher at temperature 0 than at temperature 1.
## Limits
The authors state that latency improves "through increased concurrency at the cost of an increased number of arithmetic operations", so the method "is not helpful for configurations where additional computation resources are not available". They only tested draft models of the same architecture as the target. Ledger (R04:L1): says nothing about batched serving, paged KV, memory cost of the draft KV, or preemption; the speedup is single-request latency.
## Stated future work
Changing gamma during decoding: with unbounded compute the improvement factor "can be up to ~60% higher" than with a fixed gamma, and "We leave exploring this for future work". Custom draft models (custom architectures, non-autoregressive models, distillation) are named as a route to larger gains.
## Engine support
merged in vLLM and llama.cpp, as the generic draft model mode. vLLM docs list "draft model" (R04:L128); llama.cpp llama-server supports a draft model (R04:L153). The ledger does not show a row that ties those features to this paper by name.
## Sources
- Ledger rows for this paper: R04:L1
- Fetched in this run: https://arxiv.org/html/2211.17192 ; arXiv API record for arxiv:2211.17192
- Engine and other ledger rows: R04:L128, R04:L153
