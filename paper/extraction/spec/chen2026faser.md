# FASER: Fine-Grained Phase Management for Speculative Decoding in Dynamic LLM Serving
- bibkey: chen2026faser / group: under-load / year: 2026 / venue: arXiv
## Problem
Existing systems set one draft length per batch and run draft and verify one after the other. At low load drafting blocks verification. At high load verification wastes compute on tokens that will be rejected.
## Mechanism
Set the draft length per request inside a continuous batch. Prune tokens in the rejected suffix early inside the verification pass. Split verification into chunks ("frontiers") and overlap them with drafting through spatial multiplexing on the same GPU.
## Step budget part
Same extra cost as a separate draft model, minus the verification work that early pruning skips (the paper reports about 25% of verification compute skipped in one study).
## Evaluated under
- Hardware: a server with two NVIDIA H100 (96 GB each); some studies use one H100.
- Engine: vLLM.
- Pairs: Qwen3-0.6B draft with Qwen3-32B target; Llama3.2-1B with Llama3.3-70B.
- Datasets: ShareGPT, LongBench.
- Load: production traces for arrivals (the Chat trace from DynamoLLM is used in the motivation study); a motivation sweep covers batch 16 to 256.
- Prompt length: not found.
- Sampling temperature: not found.
- Baselines: SpecInfer, AdaSpec, Smurfs and other speculative systems; EAGLE and Medusa in a self-speculation study.
## Results
Up to 53% higher throughput and up to 1.92x lower latency than the best prior systems. Latency drops up to 48% on LongBench for Qwen3 and up to 42% for Llama3. Throughput gains up to 1.53x for Qwen3 and 1.49x for Llama3. Early pruning alone gives up to 19% lower latency.
## Limits
Ledger (R04:L295): the abstract does not cover draft state when a request drops to draft length 0 and resumes. Ledger (R05:L210): no tenant fairness or isolation metric. Ledger (R06:L261): whether the cost model is online or offline is unknown.
## Stated future work
not found
## Engine support
research code only (prototype on vLLM, R08:L139).
## Sources
- Ledger rows for this paper: R04:L295, R05:L210, R06:L261, R08:L139
- Fetched in this run: https://arxiv.org/html/2604.20503 ; arXiv API record for arxiv:2604.20503
