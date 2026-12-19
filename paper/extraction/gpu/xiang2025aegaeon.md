# Aegaeon: Aegaeon: Effective GPU Pooling for Concurrent LLM Serving on the Market
- xiang2025aegaeon / sharing-loading / 2025 / SOSP 2025

## Problem
A model market hosts many models and most get few requests. The paper's slides show over 90% of models get under 2% of requests, and a dedicated GPU serves under 0.2 requests/s against over 2 requests/s for single-model serving. Earlier pooling systems fit only 2 to 3 models per GPU, and scaling per request causes head-of-line blocking when many models are active.

## Mechanism
Token-level model autoscaling. The scheduler can preempt and swap the active model on a GPU between prefill and decode steps, not only between requests. It cuts the cost of each swap (engine re-initialization and KV swap) so switching is cheap enough to do often.

## Step budget part
Model loading time. Swapping models at token granularity only pays off because the load and re-init time per swap is cut (97% lower autoscaling cost).

## Evaluated under
not found. The paper is on the ACM site only, which was outside the allowed sources. The ledger gives the baselines (ServerlessLLM and MuxServe) and a beta production deployment, but not the GPU model, models, traces or SLO.

## Results
- 2x to 2.5x higher request arrival rate, or 1.5x to 9x more goodput, than ServerlessLLM and MuxServe (R09:L21).
- 97% lower autoscaling cost (R09:L21).
- Beta production: GPUs needed fell from 1,192 to 213, an 82% saving (R09:L21, R09:L47).

## Limits
From the ledger:
- No per-step GPU busy time or step budget (R09:L21).
- The production gain is a vendor self-report on sporadic long-tail models, and the 82% is against one model per GPU (R09:L21, R09:L47).
- No comparison with MPS or MIG spatial sharing (R09:L21).
- It does not show that the fleet of one popular model is underused (R09:L47).
The Prism paper classes Aegaeon as time sharing, "ideal for handling sporadic requests" (arXiv 2505.04021).

## Stated future work
not found

## Engine support
unknown. The related shipped feature is vLLM sleep mode for fast model switching on one GPU (R09:L36); no ledger row links it to Aegaeon.

## Sources
- R09:L21, R09:L47, R09:L36
- https://arxiv.org/html/2505.04021 (text and reference list)
- Not in pool with a bibkey (bib_status UNCHECKED). DBLP was blocked by a bot check, so the BibTeX entry was built from the reference lists of arXiv 2505.04021 and arXiv 2509.06261, which give author initials only.
