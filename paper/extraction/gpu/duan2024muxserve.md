# MuxServe: MuxServe: Flexible Spatial-Temporal Multiplexing for Multiple LLM Serving
- duan2024muxserve / sharing-loading / 2024 / arXiv

## Problem
Providers serve many LLMs whose popularity differs a lot. Giving each model its own GPUs wastes the GPUs of unpopular models. Taking turns on shared GPUs (temporal multiplexing) leaves compute unused during decode.

## Mechanism
LLMs are placed together on shared GPUs by popularity to share memory. Prefill and decode jobs of the co-located models are separated and run side by side to share compute, with SM shares set through CUDA MPS. A placement algorithm (greedy with enumeration) picks which models share GPUs, an adaptive batch scheduler divides the time, and a unified resource manager holds one KV cache for all models.

## Step budget part
Requests sharing one decode step (batch size). An unpopular model alone has a small batch and leaves the GPU underused; co-locating models fills that unused compute and memory.

## Evaluated under
- Hardware: 4 nodes, each with 8 A100 80GB (NVLink inside a node, 200 Gbps InfiniBand between nodes).
- Models: LLaMA-architecture models in 4 size buckets. Real workload: 16 LLMs on 32 GPUs.
- Workload: synthetic: per-model request rates from a power law with exponent alpha, Poisson arrivals, requests from ShareGPT, maximum rate 20 requests/s per model before scaling. Real: models and rates sampled from the ChatLMSYS trace, where 20% of models get 50% of traffic.
- SLO: latency target set as a multiple of single-device run latency ("SLO scale", for example 8). Metrics: rate-weighted throughput and SLO attainment.
- Baselines: spatial partitioning (each LLM on its own GPUs with vLLM) and temporal multiplexing like AlpaServe (built by the authors).

## Results
- Up to 1.8x higher throughput, or 2.9x more requests within 99% SLO attainment.

## Limits
- Per-step interference between co-located decode jobs is not measured (R09:L23).
- Aegaeon reports that MuxServe's placer refuses more than two models per GPU for memory reasons (R09:L23).
- The Prism paper says the original MuxServe is built on vLLM and supports only Llama-2 models (arXiv 2505.04021, Sec. 7.1).

## Stated future work
not found

## Engine support
research code only (github.com/hao-ai-lab/MuxServe, built on vLLM). NVIDIA Dynamo documents GPU sharing (R09:L35), and kvcached brings elastic multi-model memory sharing to vLLM and SGLang (R09:L41), but neither is MuxServe.

## Sources
- R09:L23, R09:L35, R09:L41
- https://arxiv.org/html/2404.02015 (abstract, Sec. 1, 4.1, 4.2)
- https://arxiv.org/html/2505.04021 (Sec. 7.1)
