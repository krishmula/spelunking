# Latency model for speculative decoding under load: An Interpretable Latency Model for Speculative Decoding in LLM Serving
- bibkey: kong2026interpretable / group: under-load / year: 2026 / venue: arXiv
## Problem
Speedups are reported at batch 1 or fixed batch. In a real server the batch size is not set by the user; it emerges from the request rate and the scheduler.
## Mechanism
Sweep request rate on a live vLLM server. Use Little's Law to infer the effective batch size. Split per-request cost into a load-independent part and a load-dependent part for prefill, drafting and verification. Fit the coefficients and study how draft length k and acceptance rate change them.
## Step budget part
A model, not a method. Its finding on cost: speculation usually lowers the load-independent cost and raises the load-dependent cost, because verification processes more tokens per decode step.
## Evaluated under
- Hardware: a single NVIDIA A100 SXM; 4 A100 for Llama-3.1-70B-Instruct; 8 A100 for Qwen3-235B-A22B; a single H100 as a cross-check.
- Engine: vLLM 0.13.0 driven by GuideLLM 0.5.2.
- Models: Llama-3.1-8B-Instruct, Llama-3.1-70B-Instruct, gpt-oss-20b, the Qwen3 family.
- Load: from one request at a time up to the highest stable request rate before preemption.
- Lengths: 16 combinations of prefill and decode length.
- Draft length 1 to 10; acceptance rate forced to values from 50% to 100% by overriding rejection sampling.
- Sampling temperature: not found.
- Baseline: the same server without speculative decoding.
## Results
The model describes measured mean latency in the stable regime before saturation. Speedup is largest at low load and erodes as request rate rises unless acceptance is high. The paper concludes that "draft lengths that perform well at batch size one [are] suboptimal under realistic serving load". The fit also holds on H100 and approximates p95 latency. Ledger (R06:L39) gives the fitted form: speedup = (1/C1,R)(1+(1-C2,R) r/(1-r)), with C2,R above 1 for most settings.
## Limits
The authors state the formulation "is not intended to describe the saturation boundary, where preemption and scheduler effects can cause latency to vary sharply". Ledger (R06:L39): mean latency only; no queueing delay, TTFT, overload or preemption regime. Ledger (R08:L74): no expert parallel or disaggregated serving.
## Stated future work
"Extending the framework to explicitly model latency distributions is an important direction for future work." The paper also suggests a server could use the model to pick k online as load or acceptance changes.
## Engine support
research code only (a measurement study on stock vLLM; no engine change).
## Sources
- Ledger rows for this paper: R04:L47, R04:L217, R05:L104, R06:L39, R08:L74, R08:L173
- Fetched in this run: https://arxiv.org/html/2605.15051 ; arXiv API record for arxiv:2605.15051
