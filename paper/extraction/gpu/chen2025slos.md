# SLOs-Serve: SLOs-Serve: Optimized Serving of Multi-SLO LLMs
- chen2025slos / scheduling / 2025 / arXiv

## Problem
Applications have different SLOs per stage (prefill, thinking, reply). Engines that share one GPU between such requests either favor prefill and break decode SLOs, or use one fixed chunked-prefill setting that fits no mix well. Bursts make it worse.

## Mechanism
A dynamic-programming scheduler plans the tokens in each batch under the SLOs. It first gives decode requests what their TPOT SLOs need, then uses the rest of the batch as the prefill budget. It can also choose a speculation length per SLO tier. It admits only requests whose SLOs can be met, sends the rest to a best-effort tier, and routes across replicas.

## Step budget part
Prefill stalling decode steps. The prefill budget of each step is what is left after the decode SLOs are met.

## Evaluated under
- Hardware: Google a2-highgpu-4g with 4 A100 40 GB (NVLink). Scaling test on a3-highgpu-8g with 8 H100 80 GB.
- Models: OPT-7B (up to 4 replicas), OPT-13B (TP 2), OPT-30B (TP 4) with OPT-125m as the draft model; ToolLlama; a distilled DeepSeek-R1-Qwen model.
- Workload: six scenarios, including chatbot, coder, summarizer, tool calling and reasoning. Arrival patterns from the Azure LLM inference traces (coding is bursty, chat is stable). Lengths from the Azure traces plus Arxiv Summary, ToolBench and others.
- SLO: per stage. Maximum TTFT slowdown against zero load for prefill, and maximum TPOT for decode, measured every 10 tokens. Capacity is the highest load per GPU with 90% SLO attainment.
- Baselines: vLLM (with and without speculative decoding), Sarathi-Serve, DistServe. All are given the output lengths for memory management.

## Results
- Capacity per GPU: 2.2x (geometric mean) over the best of Sarathi-Serve and vLLM, and 2.4x over DistServe.
- 1.76x over vLLM and 1.94x over Sarathi-Serve; SLO-adaptive speculative decoding gives 1.66x in the ablation (R04:L214).
- With four replicas: 5.44x (ToolLLM) and 6.2x (Coder) more served load.

## Limits
- Output lengths are assumed known for memory management.
- Uses an analytic acceptance model with a fixed rate, old OPT models, and no EAGLE or MTP drafters (R04:L214).
- arXiv v1 only was read.

## Stated future work
On multi-replica routing: "we leave the exploration of this to future work."

## Engine support
research code only. No ledger row shows the DP scheduler in an engine. vLLM's shipped rule is simpler: decode first, prefill gets the rest of a fixed token budget (R04:L216).

## Sources
- R04:L214, R04:L216
- https://arxiv.org/html/2504.08784 (abstract, Sec. 1, 6 setup and baselines, 8)
