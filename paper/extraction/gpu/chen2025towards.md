# MuxWise: Towards High-Goodput LLM Serving with Prefill-decode Multiplexing
- chen2025towards / phase-splitting / 2025 / arXiv

## Problem
Splitting prefill and decode across GPUs can leave one side idle or duplicate compute. Chunked prefill puts both in one step and forces a choice between meeting the SLO and using the GPU fully.

## Mechanism
Prefill and decode run at the same time inside one GPU, each on its own set of SMs, using CUDA GreenContext. A "bubble-less" engine runs prefill layer by layer so it fits around decode steps. An estimator predicts latency under contention, since GreenContext splits SMs but not memory bandwidth. An SLO-aware dispatcher sets the split. Built on SGLang 0.4.10post2.

## Step budget part
Prefill stalling decode steps. Prefill runs beside decode on separate SMs, so decode steps keep their pace.

## Evaluated under
- Hardware: a server with 8 A100-80GB (NVLink); also 8 H100 80GB and 8 H200 141GB servers.
- Models: Llama-8B and Llama-70B; Qwen3-235B (MoE, 22B active). MuxWise uses TP=8.
- Workload: ShareGPT, LooGLE, OpenThoughts, and real Conversation and Tool&Agent traces with long reused context. Request rate raised step by step.
- SLO: P99 TBT of 50 ms (Llama-8B) and 100 ms (Llama-70B). Goodput is the highest rate that meets the P99 SLO.
- Baselines: chunked prefill in SGLang with a token budget tuned offline per workload; NanoFlow; LoongServe; SGLang-PD (1:1, TP=4 each).

## Results
- 2.20x average (up to 3.06x) higher peak throughput under the SLO.
- Llama-8B: 2.6x over chunked prefill, 5.2x over NanoFlow, 2.0x over LoongServe, 1.3x over SGLang-PD.
- CUDA graphs with GreenContext cost 6.2% more GPU memory.

## Limits
- The paper says that when the SLO is loose or absent, as in offline serving, MuxWise "has no opportunity to outperform baselines such as chunked-prefill".
- Experiments use 8-GPU tensor-parallel servers with long reused context; whether the baseline had SGLang overlap scheduling on, and TP=1 short-prompt behavior, are not shown (R09:L118).
- Memory bandwidth is not partitioned, so a profiled predictor is needed (R09:L18).
- A user report on SGLang 0.5.9 with a 3080Ti saw TTFT rise and the two contexts taking turns (R09:L19). A vendor test on one B200 got 8.9% to 14.1% GPU throughput over chunked prefill (R09:L123).

## Stated future work
not found

## Engine support
merged in SGLang as PD multiplexing (PDMux) on green contexts (R09:L18, R09:L125). It requires `--disable-overlap-schedule` and chunked prefill off (R09:L19).

## Sources
- R09:L16, R09:L118, R09:L18, R09:L19, R09:L125, R09:L123
- https://arxiv.org/html/2504.14489 (v3; abstract, Sec. 3, 4.1, 4.2, 5)
