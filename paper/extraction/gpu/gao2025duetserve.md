# DuetServe: DuetServe: Harmonizing Prefill and Decode for LLM Serving via Adaptive GPU Multiplexing
- gao2025duetserve / phase-splitting / 2025 / arXiv

## Problem
Running prefill and decode together on a GPU lets prefill slow decode tokens. Running them on separate GPUs fixes that but wastes resources through duplicated models and KV transfer.

## Mechanism
The engine runs in the shared (aggregated) mode by default. When a model predicts that the time between tokens will degrade, it turns on SM-level spatial multiplexing on the same GPU and gives prefill and decode separate SM sets. Parts: an attention-aware roofline model that predicts step time, an optimizer that picks the SM split, and an execution engine with look-ahead decode that removes CPU-GPU sync. Written from scratch (about 3,000 lines of Python, libsmctrl).

## Step budget part
Prefill stalling decode steps. It isolates decode on its own SMs only when a prefill would stretch the step past the SLO.

## Evaluated under
- Hardware: one server with two H100 80 GB (NVLink).
- Models: Qwen3-8B (TP=1, one H100) and Qwen3-14B (TP=2).
- Workload: Azure Code (19,366 requests, mean prompt 2047, mean output 28), Azure Conversation (8,819; 1155; 211), Mooncake Conversation (1,000 sampled; 12035; 343). Poisson arrivals, QPS swept (for example QPS 16).
- SLO: a TBT limit; the exact value was not found in the parts read.
- Baselines: vLLM v0.10.1 with chunked prefill and an 8192 token budget; SGLang-Chunked with an 8192 budget; SGLang-Default; Dynamo v0.5.1 with 1 prefill GPU and 1 decode GPU.

## Results
- Up to 1.3x total throughput while keeping TBT low.
- Azure Code, Qwen3-8B: TBT stays under 150 ms at QPS 16, while vLLM and SGLang-Chunked exceed 200 ms and SGLang-Default passes 680 ms.

## Limits
- The 8192 token budget of the baselines is not tuned (R09:L117).
- No result against a tuned budget with overlap scheduling on, no goodput under a combined TTFT and TPOT SLO, and no recorded arrival timestamps (R09:L117).
- A vLLM forum test found tuned chunk sizes (256 to 1024) were never beaten by 1 prefill + 1 decode GPU at short inputs (R09:L76). A green-context microbenchmark on H200 regressed under heavy prefill from L2 cache interference (R09:L77).

## Stated future work
not found

## Engine support
research code only. A similar SM-level split was proposed for TensorRT-LLM and the PR was closed unmerged on 2026-08-11 (R09:L123). SGLang ships the related PDMux (R09:L18).

## Sources
- R09:L74, R09:L117, R09:L76, R09:L77, R09:L123, R09:L18
- https://arxiv.org/html/2511.04791 (v2; abstract, Sec. 2, 5.1, 5.2)
