# semi-PD: semi-PD: Towards Efficient LLM Serving via Phase-Wise Disaggregated Computation and Unified Storage
- hong2025semi / phase-splitting / 2025 / arXiv

## Problem
Full prefill-decode splitting stops interference but duplicates weights and needs KV transfer between GPUs. Shared serving has neither cost but lets the phases interfere.

## Mechanism
Compute is split and storage is shared. Prefill and decode run as two processes on the same GPU, each given a percentage of the SMs through CUDA MPS. One memory manager holds the weights and the KV cache for both and handles their asynchronous access. A controller picks the (prefill %, decode %) split from the SLOs. MPS cannot change the split of a live process; how the paper resizes was not captured in this run.

## Step budget part
Prefill stalling decode steps. Each phase has its own SM share on the same GPU, so prefill does not stretch decode steps.

## Evaluated under
- Hardware: A: 8 A100 80GB (NVLink). B: four nodes of 8 A100 40GB, 200 Gbps. C: 8 H200 141GB. D: 8 A800 80GB.
- Models: Llama3 8B (TP=1) and 70B (TP=4) on A; Llama 405B (TP=8, PP=4) on B; DeepSeek-V2-Lite 16B on one A100/A800; DeepSeek-V3 671B (TP=8, FP8) on C.
- Workload: ShareGPT (chat), LongBench (long context), MATH-500. Request rate swept.
- SLO: TTFT and TPOT limits at about 7.5x (tight) and 10x (loose) the latency of a single request. Reports P90 and P99.
- Baselines: DistServe and vLLM (Llama models); SGLang (DeepSeek models); NVIDIA Dynamo (cluster scale).

## Results
- Request latency lower by 1.27x to 2.58x (DeepSeek models).
- 1.55x to 1.72x more requests served with more than 90% of requests inside the latency limits (Llama models).

## Limits
- Reports latency and SLO attainment, not how many SMs or how much compute sat idle before (R09:L15).
- MPS cannot resize the SM share of a running process.
- arXiv v1 only.

## Stated future work
not found

## Engine support
research code only. The authors built it on DistServe and on SGLang; no ledger row shows it merged. SGLang's shipped intra-GPU split is PDMux on green contexts, not MPS (R09:L18).

## Sources
- R09:L15, R09:L18
- https://arxiv.org/html/2504.19867 (abstract, Sec. 1, 7.1)
