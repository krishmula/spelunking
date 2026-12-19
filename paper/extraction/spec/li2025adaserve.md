# AdaServe: Accelerating Multi-SLO LLM Serving with SLO-Customized Speculative Decoding
- bibkey: li2025adaserve / group: under-load / year: 2025 / venue: arXiv
## Problem
Requests have different latency targets. Continuous batching gives every request in a batch the same step time, so tight targets force small batches.
## Mechanism
Each request gets a token tree sized to its TPOT target. Pipeline: speculate, select the minimum nodes each request needs to meet its target, spend the rest of a per-step hardware budget on the nodes with the highest expected gain, then verify. The total number of tree nodes across requests is capped by a profiled budget.
## Step budget part
Adds draft model forward passes and a verification pass whose total token count is fixed by a hardware budget and split across requests.
## Evaluated under
- Hardware: one node with four NVIDIA A100 80GB, NVLink.
- Engine: FlexFlow Serve with FlashInfer kernels.
- Models: Llama3.1-70B-Instruct with 4-way TP on 4 A100; Qwen2.5-32B-Instruct with 2-way TP on 2 A100. Drafts: LLaMA-3.2-1B-Instruct and Qwen2.5-0.5B-Instruct, on the same GPU as the target.
- Load: a real trace, cut and rescaled to different average requests per second; a mix of applications with different targets.
- Prompt length: not found.
- Sampling temperature: not found.
- Baselines: vLLM, Sarathi-Serve, vLLM with speculative decoding, vLLM with priority.
## Results
Up to 4.3x fewer SLO violations and up to 1.9x higher goodput than the best baseline. With strict TPOT targets, up to 1.38x higher goodput. The gap grows with request rate.
## Limits
Ledger (R05:L69): the budget is compute per decode step; KV memory of the trees is not counted. Ledger (R06:L43): the TPOT target is counted from the first decode step; no TTFT or queueing metric; attainment still drops as request rate rises. Ledger (R08:L52): no Limitations or Future Work section; no multi-node, separate drafter GPU or other GPU types.
## Stated future work
not found
## Engine support
research code only (FlexFlow Serve).
## Sources
- Ledger rows for this paper: R05:L69, R05:L211, R06:L43, R08:L52
- Fetched in this run: https://arxiv.org/html/2501.12162 ; arXiv API record for arxiv:2501.12162
