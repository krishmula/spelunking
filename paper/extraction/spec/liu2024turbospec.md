# TurboSpec: Closed-loop Speculation Control System for Optimizing LLM Serving Goodput
- bibkey: liu2024turbospec / group: under-load / year: 2024 / venue: arXiv
## Problem
Speculative decoding added without tuning can make serving slower at high request rates or low acceptance, because rejected tokens waste compute that batching could have used.
## Mechanism
Define goodput as the rate of successfully generated tokens. An offline profiler fits step latency against batch size and draft length. An online predictor uses recent acceptance to estimate goodput for each draft length, and the system picks the length with the highest predicted goodput at each decode step, including length 0 (speculation off).
## Step budget part
Same extra cost as the chosen draft method (draft model, EAGLE head or prompt lookup). The verification pass covers (k+1) times the batch size positions: the paper gives 150 positions for k=2 at batch 50.
## Evaluated under
- Hardware: NVIDIA H100 80GB; L40S 48GB in the profiling and offline batch study.
- Engine: vLLM.
- Models: LLaMA 3-8B with TP=1 and LLaMA 3-70B with TP=4; profiling with Llama2-7B target and Llama-160M draft; Vicuna-7B and 13B in one study.
- Draft methods: draft model, EAGLE, prompt lookup decoding.
- Load: Poisson arrivals and a stepped trace with levels of 1, 16 and 48 requests per second, each held for 40 seconds (R08:L50).
- Lengths: fixed 256 token input and output in the profiling study. Datasets include ShareGPT and InstructCoder.
- Sampling: greedy for all queries.
- Baselines: no speculative decoding; fixed draft lengths.
## Results
Up to 3.16x lower latency than the baseline without speculation. When fixed-length speculation degrades badly under load, TurboSpec stays near the baseline (speedup about 0.97). On L40S, speculative decoding gives nearly 2x throughput at acceptance 0.9. A fixed length of 5 does poorly at high request rates.
## Limits
Ledger (R04:L31): the goodput model is per decode step and per request; it does not account for draft KV memory reducing the admitted batch, for preemption, or for sharing a step with chunked prefill. Ledger (R06:L40): it controls draft length, not admission or queueing. Ledger (R08:L50): no real traces, MoE, multi-node or disaggregation; the paper has no Limitations or Future Work section.
## Stated future work
not found
## Engine support
research code only for the goodput controller. vLLM merged a simpler form: a user-supplied table from batch size to draft length (R04:L129, R05:L145). The vLLM RFC "Automate Speculative Decoding" #4565 lists the roadmap toward runtime-only control (R04:L132).
## Sources
- Ledger rows for this paper: R04:L24, R04:L31, R04:L32, R05:L121, R05:L169, R06:L40, R08:L50
- Fetched in this run: https://arxiv.org/html/2406.14066 ; arXiv API record for arxiv:2406.14066
- Engine and other ledger rows: R04:L129, R05:L145, R04:L132
