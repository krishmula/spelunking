# Speculative Sampling (SpS): Accelerating Large Language Model Decoding with Speculative Sampling
- bibkey: chen2023accelerating / group: foundations / year: 2023 / venue: arXiv
## Problem
Sampling from very large models is slow and memory bandwidth bound. Each token needs one full call of the target model.
## Mechanism
A faster draft model generates a short continuation of K tokens. The target model scores the continuation in parallel. A modified rejection sampling scheme keeps the target distribution "within hardware numerics".
## Step budget part
Adds K draft model forward passes per decode step plus a target forward pass over K+1 positions. The draft was a 4B model trained for this purpose, so it also needs its own weights and serving hardware.
## Evaluated under
- Hardware: 16 TPU v4 for Chinchilla 70B; the paper notes a 7B model reaches its lowest latency on 4 TPU v4.
- Target: Chinchilla 70B. Draft: a 4B model with 8 layers, trained with the same tokenizer and dataset.
- Batch size: batch 1 only ("We run the tasks at batch size 1 with SpS and ArS").
- Draft length: K=4.
- Sampling: XSum with nucleus p=0.8; HumanEval with p=0.95 and temperature 0.8.
- Prompt length: not found.
- Baseline: auto-regressive sampling (ArS) of the same target.
## Results
2x to 2.5x decoding speedup on Chinchilla 70B at batch 1 with K=4; HumanEval reached almost 2.5x. Benchmark scores were at parity with the baseline.
## Limits
The paper frames the method as one that "complements many existing techniques for reducing latency in the small batch size setting". It notes outputs are not bit-identical to the baseline because of numerics and different random seed handling. Ledger (R07:L16): longer draft windows can increase latency variance; the paper does not establish the best draft length at mixed serving load.
## Stated future work
not found
## Engine support
merged in vLLM and llama.cpp, as the generic draft model mode (R04:L128, R04:L153). No ledger row ties the engine feature to this paper by name.
## Sources
- Ledger rows for this paper: R07:L16
- Fetched in this run: https://arxiv.org/html/2302.01318 ; arXiv API record for arxiv:2302.01318
- Engine and other ledger rows: R04:L128, R04:L153
