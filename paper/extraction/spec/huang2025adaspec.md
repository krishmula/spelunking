# AdaSpec: Adaptive Speculative Decoding for Fast, SLO-Aware Large Language Model Serving
- bibkey: huang2025adaspec / group: under-load / year: 2025 / venue: SoCC 2025
## Problem
Speculative decoding systems use one draft length for a whole batch and do not adapt to load, hardware or latency targets.
## Mechanism
A theoretical model predicts the efficiency of a draft length from batch size, context length and acceptance. The system sets the draft length per request at each decode step, with drafting and verification algorithms that respect a latency target.
## Step budget part
Same extra cost as a separate draft model. The paper notes that older vLLM split KV memory equally between draft and target caches (R04:L106).
## Evaluated under
- Hardware: one L40 or one A100 40GB for the 7B target; 4 A100 40GB for the 33B target; 8 A100 40GB for the 70B target.
- Engine: vLLM.
- Pairs: Vicuna-7B-v1.5 with Vicuna-68M; Vicuna-33b-v1.3 with Vicuna-160M; Llama-3.3-70B-Instruct with Llama-3.2-1B-Instruct.
- Load: real traces (BurstGPT and Mooncake, 10 minute windows, R06:L44).
- Latency target: P90 TPOT of autoregressive decoding (R06:L44).
- Prompt length: not found.
- Sampling: greedy is the main case discussed.
- Baselines: autoregressive decoding; fixed draft lengths of 1, 3 and 5; threshold-based dynamic speculative decoding.
## Results
Up to 66% speedup over other speculative systems while meeting targets. 1.23x to 1.79x over autoregressive decoding. 7% to 18% over fixed draft lengths. 20% improvement on one L40 and 15% on one A100. Per-request length beats batch-level dynamic speculation by 9% to 58% (R05:L265).
## Limits
Ledger (R06:L44): moderate request rate windows only; P90 TPOT, not TTFT or P99; no overload or queue buildup study. Ledger (R08:L58): no Limitations section; no MoE and no disaggregation.
## Stated future work
not found
## Engine support
research code only (github.com/cerebellumking/AdaSpec, built on vLLM).
## Sources
- Ledger rows for this paper: R04:L37, R04:L106, R05:L265, R06:L44, R08:L58
- Fetched in this run: https://arxiv.org/html/2503.05096 ; arXiv API record for arxiv:2503.05096
