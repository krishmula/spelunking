# MagicDec: Breaking the Latency-Throughput Tradeoff for Long Context Generation with Speculative Decoding
- bibkey: sadhukhan2024magicdec / group: under-load / year: 2024 / venue: arXiv
## Problem
The common view is that speculative decoding only helps at small batch size. With long contexts and large batches the KV cache, not the weights, is the bottleneck.
## Mechanism
Analyze how the bottleneck moves with batch size and sequence length. Use a draft with a sparse KV cache: either the target model itself with a compressed KV (self-speculation with StreamingLLM or SnapKV) or a small model with a compressed KV. A theoretical model picks the drafting strategy and draft length.
## Step budget part
Adds draft forward passes that read a fixed small KV budget (512 tokens for StreamingLLM, 2049 for SnapKV, R04:L22) instead of the full context. The paper notes draft models can take 38% to 140% of the target memory footprint at large batch.
## Evaluated under
- Hardware: 8 A100 with 8-way tensor parallelism for the main sweeps; 8 H100; L40 and H100 for a hardware comparison.
- Models: LLaMA-3.1-8B, LLaMA-2-7B-32K, LLaMA-3.1-70B.
- Engine: a self-implemented backend for the main results; also MLC-LLM.
- Batch size: batch 32 to 256.
- Prompt length: 4k up to 100k tokens.
- Dataset: PG-19. Each run generates 96 tokens per request.
- Sampling: greedy.
- Baseline: autoregressive decoding of the same model.
## Results
Up to 2.51x for LLaMA-3.1-8B (SnapKV draft, 100k context, batch 41, 8 H100). On A100 with a StreamingLLM draft: at 32k context 1.22x at batch 32 rising to 1.35x at batch 128; at 8k context 0.95x to 1.01x; at 4k context 0.90x at batch 32 falling to 0.76x at batch 256 (R04:L22). The critical sequence length is about 4k.
## Limits
The authors state that speculation improves throughput only beyond a critical sequence length. Ledger (R04:L22, R04:L34): static draft KV budgets; no interaction with paged KV, prefix caching or preemption; nothing on short-context large batch or admission control. Ledger (R08:L51): prefill is not addressed; speedup is better on high-end GPUs.
## Stated future work
"Future work can explore the adoption of speculative decoding on offloading and distributed setting to reduce the communication overhead, thus better utilize the resource of commodity devices." (R08:L51)
## Engine support
research code only (self-implemented backend and MLC-LLM; ledger R03:L129 notes it is not shown in an upstream engine).
## Sources
- Ledger rows for this paper: R03:L129, R04:L22, R04:L34, R04:L117, R04:L194, R05:L120, R06:L182, R06:L200, R08:L13, R08:L51, R08:L111
- Fetched in this run: https://arxiv.org/html/2408.11049 ; arXiv API record for arxiv:2408.11049
