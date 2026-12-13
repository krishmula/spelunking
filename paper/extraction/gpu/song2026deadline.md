# SLOWeave: Deadline-Aware Adaptive Prefill Chunking for Efficient Large Language Model Serving
- song2026deadline / chunked-prefill / 2026 / arXiv

## Problem
Chunked prefill uses one fixed chunk size. Small chunks protect decode latency but pay launch cost again and again. Large chunks make prefill efficient but cause latency spikes. A fixed size also leaves latency slack unused when the SLO is loose.

## Mechanism
At each step the scheduler picks the largest prefill chunk that is predicted to finish before the earliest next-token deadline of any running request. It uses a monotone step-cost model and a logarithmic-time search. In a GPU engine the cost model is a profiled P99 lookup table indexed by decode batch size, cached context and chunk size. The existing token budget becomes an upper bound. It falls back to decode-only steps when prediction error is too high.

## Step budget part
Prefill stalling decode steps. The chunk is sized per step so prefill takes only the slack before the next token is due.

## Evaluated under
- Simulator: event-driven, 1,000 requests per run, five seeds. Workloads: chat (median 256-token prompt, 96-token output), mixed (70% chat-like, 30% with 1,800-token median prompt, 100-token output), long (1,800-token median prompt, 180-token output), bursty (two-state arrivals). Offered rates 110, 90, 60 and 70 requests/s. Exponential arrivals.
- GPU runs: one node with 8 A100-80GB and one with 8 H100-80GB. An 8B dense model on one GPU, a 70B dense model with TP 4 or 8, and a long-context 8B model. Five-minute warm-up and ten-minute measured window.
- SLO: TTFT 1,000 ms (chat, mixed), 5,000 ms (long), 1,500 ms (bursty). TPOT 10, 25 or 50 ms. Goodput counts a request only if TTFT and its own P99 TPOT both meet the SLO.
- Baselines: full-prompt prefill; fixed chunks of 64, 256, 1,024 (simulator) or 256 to 2,048 (GPU); the engine default; Sarathi-style tuned chunking.

## Results
- Simulator, 25 ms TPOT: goodput +39% on mixed and +38% on long against the best fixed chunk. At 10 ms TPOT: 3.3x and 2.4x.
- GPU, A100, 8B, mixed: goodput 67.1 requests/s against 52.7 (fixed 1024) and 38.4 (engine default); P99 TTFT 1,190 ms against 1,510 and 1,780.
- GPU, H100, 70B TP8, long: goodput 40.8 requests/s against 31.4 (fixed 1024) and 22.1 (default).

## Limits
Stated in the Limitations section:
- A finite set of models, GPUs, traces and SLOs. Real step cost can be non-smooth (kernel boundaries, tensor-parallel communication, memory pressure, prefix-cache hits).
- Assumes one shared TPOT objective and one prefill chunk per step.
- No preemption cost and no KV transfer modeled. No multi-node or cross-region runs.
- No comparison with intra-GPU prefill-decode multiplexing (R09:L124).
- The GPU section does not name the engine or the exact models.

## Stated future work
"broader deployment studies are needed to characterize calibration drift across model and hardware updates." For multi-tenant priorities, "starvation and admission control deserve separate study."

## Engine support
research code only. The paper describes an integration path for a "vLLM-style scheduler"; no ledger row shows an upstream PR.

## Sources
- R09:L124
- https://arxiv.org/html/2609.07883 (abstract, Sec. 4, 5, 5.3, Limitations)
