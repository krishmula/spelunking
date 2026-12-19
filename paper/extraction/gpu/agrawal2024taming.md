# Sarathi-Serve: Taming Throughput-Latency Tradeoff in LLM Inference with Sarathi-Serve
- agrawal2024taming / chunked-prefill / 2024 / arXiv

## Problem
Batching helps decode a lot, because a decode step handles one token per request and leaves compute unused. But engines that add a new request's whole prefill to a running batch pause the running decode steps (a generation stall). Operators must pick between throughput and low tail latency. Uneven step times also cause pipeline bubbles.

## Mechanism
Chunked prefill splits a prompt into near-equal chunks. Stall-free batching first admits all running decode requests, then fills what is left of a per-step token budget with prefill chunks. So new requests join without pausing decode. The token budget is set from the TBT SLO. Built on vLLM with paged chunked prefill using FlashAttention v2 and FlashInfer kernels.

## Step budget part
Prefill stalling decode steps. A capped prefill chunk shares each decode step, so no step is stretched by a whole prompt.

## Evaluated under
- Hardware: Azure NC96ads v4 (4 A100 80 GB, pairwise NVLink) for Mistral-7B (1 GPU), Yi-34B (TP-2) and Falcon-180B (TP4-PP2 over 8 A100 on 100 Gbps ethernet). A server with 8 A40 48 GB for LLaMA2-70B (TP4-PP2).
- Workload: lengths from openchat_sharegpt4 (prompt median 1730, P90 5696; output median 415, P90 834) and arxiv_summarization (prompt median 7059, P90 12985; output median 208, P90 371). Request rate swept to find capacity.
- SLO: P99 TBT at 5x (strict) and 25x (relaxed) the time of one decode step at 4k prefill length and batch 32 with no prefill interference. Strict/relaxed: Mistral-7B 0.1/0.5 s, Yi-34B 0.2/1 s, LLaMA2-70B 1/5 s, Falcon-180B 1/5 s.
- Baselines: vLLM and Orca schedulers (2024 versions, in the same codebase).

## Results
- Capacity under the SLO against vLLM: 2.6x for Mistral-7B on 1 A100; up to 3.7x for Yi-34B on 2 A100; up to 5.6x for Falcon-180B with pipeline parallelism (abstract).
- Strict SLO, Yi-34B, openchat_sharegpt4: up to 4.0x the load of Orca and 3.7x of vLLM.
- LLaMA2-70B, openchat_sharegpt4: up to 6.3x over Orca and 4.3x over vLLM.

## Limits
- The baseline is the vLLM of its day (R09:L12).
- It does not measure the compute or memory bandwidth left unused inside a mixed batch (R09:L12).
- A smaller token budget under a strict SLO "reduces system efficiency marginally".
- No measured comparison with splitting prefill and decode across GPUs.

## Stated future work
"We leave a quantitative comparison between Sarathi-Serve and disaggregation-based solutions for future work."

## Engine support
merged in vLLM. Chunked prefill is the default in vLLM V1: decode requests are scheduled first and prefill gets what remains of `max_num_batched_tokens` (R04:L216). SGLang ships chunked prefill too (R09:L118, R09:L125).

## Sources
- R09:L12, R04:L216, R09:L118, R09:L125
- https://arxiv.org/html/2403.02310 (abstract, Sec. 2.5, 4.4, 5, 5.1, 6)
