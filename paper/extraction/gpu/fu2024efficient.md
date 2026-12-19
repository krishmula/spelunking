# Learning to Rank: Efficient LLM Scheduling by Learning to Rank
- fu2024efficient / scheduling / 2024 / arXiv

## Problem
Output length is treated as unknown, so engines use FCFS. Long requests then block short ones and lower throughput and service quality.

## Mechanism
A small predictor learns to rank the requests in a batch by output length, with a ranking loss. Exact length is not predicted. The scheduler uses the ranks to approximate shortest-job-first, with a starvation counter and a priority quantum so long requests still run. Built on vLLM v0.4.1.

## Step budget part
Requests sharing one decode step (batch size). It orders the queue so the slots of each decode step go to requests expected to finish soon.

## Evaluated under
- Hardware: one DGX with 8 A100 40 GB on NVLink.
- Models: Llama-3 8B on 1 GPU; Llama-3 70B on 8 GPUs with tensor parallelism. FP16/BF16.
- Workload: ShareGPT and LMSYS-Chat-1M. 10k prompts to serve and 10k to train the predictor per dataset and model. Arrival rates swept; results quoted at 64 requests/s. Sampling temperature 1.0.
- SLO: none. Metric is average and P90 per-token latency (chat) and requests/s (offline generation).
- Baselines on vLLM: FCFS, MLFQ (as in FastServe), Perception Only (the LLM predicts its own length), and a classifier (as in S3).

## Results
- Chat: 2.8x lower P90 latency. At 64 requests/s, mean latency up to 6.9x better than FCFS and 1.5x to 1.9x better than Perception Only.
- Synthetic data generation: 6.5x higher throughput.

## Limits
Stated in Sec. 6:
- Kendall's Tau does not always track end-to-end latency (two rankings with Tau 0.5 differed by 1.8x in latency).
- The scheduler works with continuous batching and paged attention only; chunked prefill and prefill-decode splitting are not integrated.
From the ledger: benign benchmarks; predictor robustness to shifted prompts is not tested; no tenant isolation (R01:L214).

## Stated future work
"How to integrate the scheduler with the latest optimizations, such as chunk-prefill and prefill-decode disaggregation, has still not been fully studied. We will leave them as future work."

## Engine support
research code only (github.com/hao-ai-lab/vllm-ltr, a vLLM fork). vLLM upstream has FCFS and priority policies (R09:L37); no ledger row shows a learned-rank policy merged.

## Sources
- R01:L214, R09:L37
- https://arxiv.org/html/2408.15792 (abstract, Sec. 4.3, 5.1, 5.2, 6)
