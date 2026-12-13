# Elastic KV vs chunked prefill: Elastic KV Cache for LLM Serving: A Working Reclamation Mechanism, and Why Chunked Prefill Already Closes the Gap
- sivashanmugam2026elastic / chunked-prefill / 2026 / arXiv

## Problem
An engine sizes its KV cache once at startup and sets aside memory for the largest prefill step. During decode-heavy periods that reserve sits idle, yet it cannot be given to the KV pool because a large prefill needs it. More KV memory would allow a larger batch size.

## Mechanism
An elastic KV cache lends the prefill reserve to the KV pool during decode periods and takes it back before prefill, using the scheduler's one-step-ahead view. It maps two physical handles into one contiguous virtual range per layer with CUDA virtual memory, so the attention kernel is unchanged. The paper then tests the simple alternative: a smaller prefill chunk (`max_num_batched_tokens`), which needs a smaller reserve.

## Step budget part
Requests sharing one decode step (batch size). Both the controller and a smaller prefill chunk free memory for more KV, which is what limits batch size.

## Evaluated under
- Hardware: 1 A100-SXM4-40GB.
- Model and engine: Qwen2.5-7B-Instruct float16, vLLM 0.23.0, `gpu_memory_utilization=0.9`, `max_model_len=32768`, prefix caching and CUDA graphs on, async engine.
- Workload: 40 background decode requests with long outputs (batch 40), then six prompts of about 25K tokens injected 1.5 s apart.
- SLO: none. Metric is TTFT of the injected prompts and KV capacity in tokens.
- Compared: chunk 8192 (A), chunk 32768 (B), elastic controller at 32768 with a 3 GiB reserve lent to KV.

## Results
- TTFT median: 4.97 s (A), 4.91 s (B), 4.90 s (elastic). TTFT max: 6.07, 5.79, 5.76 s.
- KV capacity: 375K tokens (A), 314K (B), 364K (elastic).
- So the small chunk costs about 1% median TTFT and gives the most KV. The controller does not beat it.
- The reserve is released in a few ms and taken back in tens of ms, with no OOM. A static commit of the same memory crashes on prefill bursts.

## Limits
- One GPU, one model, one engine version.
- CUDA only; internal prefill reserve, not OS memory pressure or Macs (R03:L222).
- The paper says tensor parallelism dilutes the reserve, so large models do not benefit either.

## Stated future work
not found (Sec. 6 lists where the method "could still help" but states no planned work).

## Engine support
merged in vLLM for the winning baseline: `max_num_batched_tokens` with chunked prefill is a standard vLLM setting (R04:L216). The elastic controller itself is research code only.

## Sources
- R03:L222, R04:L216
- https://arxiv.org/html/2608.23658 (abstract, Sec. 5, 6)
