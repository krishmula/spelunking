# FastServe: Fast Distributed Inference Serving for Large Language Models
- wu2023fast / scheduling / 2023 / arXiv

## Problem
Serving engines run requests FCFS and to completion. A long request at the head of the queue blocks short ones behind it (head-of-line blocking), which raises latency for interactive use.

## Mechanism
Preemption at each output token. A skip-join Multi-Level Feedback Queue (MLFQ) scheduler uses the prompt length to pick the first queue for a new request and skips higher-priority queues to avoid demotions. A proactive KV cache manager moves the state of preempted requests between GPU memory and host memory ahead of need. It also supports models spread over several GPUs.

## Step budget part
Requests sharing one decode step (batch size). It chooses which requests hold the slots of each decode step so short requests are not stuck behind long ones.

## Evaluated under
- Hardware: two AWS p4d.24xlarge, each with 8 A100 40 GB on NVLink, for end-to-end runs. One A100 40 GB for design-choice runs.
- Models: OPT-13B (1 GPU), OPT-66B (4 GPUs), OPT-175B (16 GPUs), FP16.
- Workload: ShareGPT and Alpaca lengths, Poisson arrivals at varied rates.
- SLO: 10x the time of one decode step, set to 0.3 s. Metric is average and P95 per-token latency (end-to-end latency divided by output length) and the highest throughput under the SLO.
- Baselines: FasterTransformer, vLLM, and FastServe with FCFS.

## Results
Up to 31.4x higher throughput than vLLM under the same average latency requirement and up to 17.9x under the same tail latency requirement.

## Limits
- No worst-case analysis of offload thrash under memory pressure, and no tenant isolation (R01:L216).
- Models and baselines are from 2023 (OPT family, early vLLM).
- Learning to Rank reports that MLFQ must run every new request for some time before it has information to schedule on, which causes head-of-line blocking at high rates (arXiv 2408.15792, Sec. 5.2).

## Stated future work
not found

## Engine support
unknown for MLFQ. Related shipped features: vLLM V1 has priority scheduling with priority-ordered preemption (R09:L37), and preempted requests are recomputed, not swapped to host memory (R03:L71). SGLang has priority scheduling and preemption thresholds (R09:L83).

## Sources
- R01:L216, R09:L37, R03:L71, R09:L83
- https://arxiv.org/html/2305.05920 (abstract, Sec. 6.1, 6.2, 8)
- https://arxiv.org/html/2408.15792 (Sec. 5.1, 5.2)
