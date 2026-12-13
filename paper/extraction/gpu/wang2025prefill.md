# TaiChi: Prefill-Decode Aggregation or Disaggregation? Unifying Both for Goodput-Optimized LLM Serving
- wang2025prefill / phase-splitting / 2025 / arXiv

## Problem
It is unclear whether running prefill and decode together (aggregation) or apart (disaggregation) is better. The paper shows it depends on the SLO: aggregation wins with a tight TTFT and loose TPOT; disaggregation wins with a strict TPOT and loose TTFT. With balanced SLOs neither gives the best goodput.

## Mechanism
One architecture with two kinds of instance: prefill-heavy (fast prefill, decode with more interference) and decode-heavy (little interference, slow prefill). Three sliders set the ratio of the two kinds and the prefill chunk size of each. Latency shifting moves GPU time from requests that will meet their SLO to those at risk. Built on vLLM with chunked prefill and KV transfer over NCCL.

## Step budget part
Prefill stalling decode steps. The chunk size per instance type sets how much prefill may share each decode step.

## Evaluated under
- Hardware: 8 A100-80GB on NVLink, one node.
- Models: several instances of Qwen2.5-14B and Qwen2.5-32B (TP=2). FP16.
- Workload: ShareGPT (requests over 2048 tokens dropped) and ArXiv Summarization (over 16,384 dropped). Poisson arrivals at varied rates.
- SLO (TTFT, TPOT): ShareGPT (3 s, 110 ms) and (4 s, 70 ms); ArXiv Summarization (4 s, 70 ms) and (6 s, 50 ms).
- Baselines: PD aggregation and PD disaggregation, both as implemented in vLLM.

## Results
- Up to 77% higher goodput under balanced SLOs.
- TTFT up to 13.2x lower than PD disaggregation and TPOT up to 1.69x lower than PD aggregation.

## Limits
- Does not cover intra-GPU SM multiplexing or overlap scheduling (R09:L78).
- Single node with several instances; the paper cites "single-node limitations".
- Needs at least two instances, so it does not apply to one GPU with one instance.

## Stated future work
No research future work found. The authors "plan to open-source it in the near future."

## Engine support
research code only (built on vLLM, not released when read). Its two endpoints, chunked prefill and PD disaggregation, are both in vLLM (R04:L216, R05:L47).

## Sources
- R09:L78, R04:L216, R05:L47
- https://arxiv.org/html/2508.01989 (abstract, Sec. 1, 4.1)
