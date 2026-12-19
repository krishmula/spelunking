# Nightjar: Dynamic Adaptive Speculative Decoding for Large Language Models Serving
- bibkey: li2025nightjar / group: under-load / year: 2025 / venue: arXiv
## Problem
Under high load speculation stops paying, and the idle draft model still takes GPU memory that the KV cache could use for a larger batch. The cost of restarting speculation was not measured before.
## Mechanism
A multi-armed bandit planner with batch size as context picks the draft length for each batch, including 0 (off). When speculation is off and free KV blocks stay under a threshold, the draft weights move to host memory and the freed GPU memory joins the KV pool. The planner charges a switching cost for the draft prefill needed to rebuild draft KV when speculation turns back on.
## Step budget part
Same extra cost as a separate draft model when on. When off under memory pressure, the draft weights leave the GPU; turning back on costs an extra draft prefill pass.
## Evaluated under
- Hardware: one RTX 4090 (24GB) for the 7B pair; one A100 (40GB) for the 13B pair; a multi-GPU test for larger models.
- Engine: vLLM (0.8.2 per R08:L26).
- Pairs: DeepSeek-R1-Distill-Qwen-7B with DeepSeek-R1-DRAFT-Qwen2.5-0.5B; Vicuna-13B with vicuna-68m.
- Datasets: ShareGPT, Alpaca, SpecBench.
- Load: dynamic request arrival rates; stress traces with bursts, oscillation and multiple peaks (R06:L289).
- Prompt length: not found.
- Sampling temperature: not found.
- Baselines: no speculation; standard speculative decoding with fixed lengths; DSD; BanditSpec.
## Results
Up to 14.76% higher throughput and up to 20.18% lower latency than standard speculative decoding. Averaged over six 7B and 13B settings, 27.29% more throughput than decoding without speculation, and 22.89% and 19.76% more than DSD and BanditSpec. Standard speculation loses up to 30.25% throughput against no speculation at high load (R05:L61). P99 end-to-end latency on the burst trace: 16146.50 ms against 17238.36 ms without offload (R06:L289).
## Limits
The authors state: "A current limitation is that the switching-cost estimates are obtained from offline profiling and queried through a deployment-specific lookup table." Ledger (R04:L202, R04:L203): the memory action moves draft weights only, not per-request draft KV; the decision is per batch, not per request; no preemption measurements; 7B and 13B dense targets only. Ledger (R05:L168): numbers changed across arXiv versions.
## Stated future work
"Future work will focus on online calibration for new hardware environments and on extending Nightjar to multi-GPU and distributed serving."
## Engine support
research code only (prototype on vLLM).
## Sources
- Ledger rows for this paper: R04:L42, R04:L61, R04:L105, R04:L202, R04:L203, R05:L61, R05:L103, R05:L130, R05:L168, R06:L45, R06:L181, R06:L289, R08:L26
- Fetched in this run: https://arxiv.org/html/2512.22420 ; arXiv API record for arxiv:2512.22420
