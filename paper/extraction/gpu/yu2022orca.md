# Orca: Orca: A Distributed Serving System for Transformer-Based Generative Models
- yu2022orca / continuous-batching / 2022 / OSDI 2022

## Problem
Request-level batching makes early requests wait for later ones, or makes new requests wait until the running batch finishes. Requests also differ in prompt and output length, so padding wastes GPU work. (As described in the vLLM paper, Sec. 2.3. The Orca paper itself was not fetched in this run.)

## Mechanism
Iteration-level scheduling. After each decode step, finished requests leave the batch and new requests join it. A new request waits for one decode step, not for the whole batch. Special GPU kernels remove the need to pad (vLLM paper, Sec. 2.3). Orca submits the whole prompt of a new request as one prefill (Sarathi paper, Sec. 5.2).

## Step budget part
Requests sharing one decode step (batch size). Adding and removing requests at each decode step keeps the batch full without waiting for a batch boundary.

## Evaluated under
not found (the Orca paper has no arXiv version and its publisher page was outside the allowed sources). Later papers that re-implement Orca as a baseline: vLLM (A100, OPT-13B/66B/175B, ShareGPT and Alpaca lengths, Poisson arrivals) and Sarathi-Serve (A100/A40, Mistral-7B to Falcon-180B).

## Results
not found for Orca's own numbers. Third-party numbers: vLLM sustains 1.7x to 2.7x higher request rate than Orca (Oracle) and 2.7x to 8x higher than Orca (Max) on ShareGPT at similar latency (vLLM paper, Sec. 6.2). Sarathi-Serve sustains up to 4.0x higher load than Orca under a strict P99 TBT SLO (Yi-34B, openchat_sharegpt4).

## Limits
- Orca is not publicly available; vLLM and Sarathi re-implemented it (vLLM paper, Sec. 6.1).
- The whole prompt runs as one prefill, so a long prefill can stall running decode steps and limits how many decode tokens can share a step with prefill (Sarathi paper, Sec. 5.2).
- KV memory is reserved per request; the vLLM paper models this as buddy allocation with over-reservation, an assumption of that paper.

## Stated future work
not found

## Engine support
merged in vLLM. Sarathi-Serve states that Orca's iteration-level batching "is being used in many LLM inference serving systems today e.g., vLLM, TensorRT-LLM, and LightLLM" (arXiv 2403.02310, Sec. 2.5). The vLLM paper describes iteration-level scheduling as the batching method it builds on and calls PagedAttention complementary to it (arXiv 2309.06180, Sec. 2.3 and Sec. 9).

## Sources
- https://arxiv.org/html/2309.06180 (Sec. 2.3, 6.1, 6.2, 9, and reference list for the citation)
- https://arxiv.org/html/2308.16369 (Sec. 5.2)
- https://arxiv.org/html/2403.02310 (Sec. 5.1)
- No ledger row. DBLP was blocked by a bot check, so the BibTeX entry was built from the reference lists of the pages above.
