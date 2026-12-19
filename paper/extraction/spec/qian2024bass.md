# BASS: Batched Attention-optimized Speculative Sampling
- bibkey: qian2024bass / group: under-load / year: 2024 / venue: arXiv
## Problem
Most speculative decoding handles one sequence. In a batch, requests accept different numbers of draft tokens, and stopping at the first rejection in the batch loses the benefit.
## Mechanism
Let each sequence in the batch accept its own number of draft tokens. Custom CUDA kernels handle the ragged tensors during attention (two variants: BASS-PAD pads to the longest sequence, BASS-SPLIT splits the work). A heuristic adjusts the draft length at each step.
## Step budget part
Adds draft model forward passes for the whole batch and a verification pass over batch size times draft length positions.
## Evaluated under
- Hardware: a single A100 with 40GB memory.
- Pairs: OPT 13B target with OPT 125M or 350M draft; CodeGen-Mono 16B target with CodeGen-Mono 350M draft; a 7.8B code model.
- Tasks: XSum and HumanEval.
- Batch size: exponentially increasing batch sizes; headline result at batch 8.
- Prompt length: not found.
- Sampling: temperature 0.2, nucleus top p 0.95.
- Baselines: regular decoding with DeepSpeed and with vLLM; single-sequence speculative decoding.
## Results
For the 7.8B model at batch 8 on one A100: 5.8 ms per token per sequence, 1.1K tokens per second overall, 2.15x over optimized regular decoding. The first finished sequence is sped up 2.05x to 2.81x in one table and up to 3.23x in another.
## Limits
The authors state that "the best achievable utilization during the incremental decoding phase is 15.8% in this paper", against over 70% during context encoding. Ledger (R08:L55): no multi-GPU or production engine tests.
## Stated future work
not found. The Limitations section only says "there is clearly substantial room to innovate and improve".
## Engine support
unknown
## Sources
- Ledger rows for this paper: R08:L55
- Fetched in this run: https://arxiv.org/html/2404.15778 ; arXiv API record for arxiv:2404.15778
