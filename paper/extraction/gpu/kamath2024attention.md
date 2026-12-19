# POD-Attention: POD-Attention: Unlocking Full Prefill-Decode Overlap for Faster LLM Inference
- kamath2024attention / chunked-prefill / 2024 / ASPLOS 2025

## Problem
Hybrid batches (prefill chunks plus decode tokens in one step) help the weights matmuls, but attention stays inefficient. Existing attention kernels are tuned for prefill and decode separately and run one after the other, so compute sits unused during decode attention and memory bandwidth sits unused during prefill attention.

## Mechanism
One GPU attention kernel for hybrid batches. Each thread block (CTA) decides after it lands on an SM whether to do prefill or decode work, so both run at the same time on the same SM. Extra tuning: tile sizes, two CTAs per SM, virtual decode CTAs, and a limit on prefill splits. Built on FlashAttention and integrated into Sarathi-Serve.

## Step budget part
Prefill stalling decode steps. It shortens the attention part of a step that carries both a prefill chunk and decode tokens.

## Evaluated under
- Hardware: A100 80 GB. Yi-6B on 1 A100; Llama-2-7B and Llama-3-8B on 2 A100 with tensor parallelism.
- Offline: 16K-token prompts; chunk size 512 (Yi-6B) or 1K (Llama models); outputs of 2K (Yi-6B), 1K (Llama-3-8B), 256 (Llama-2-7B) tokens.
- Online: two workloads of 2K requests each, context 4K to 32K tokens. An internal enterprise workload (mean context 10.5K, P:D 0 to 40, mean 331 decode tokens) and arXiv-Summarization (mean context 9.5K, P:D 0 to 50, mean 470 decode tokens). Load given in QPS.
- SLO: none fixed; reports TTFT, TBT, request latency and share of requests with stalls.
- Baselines: original vLLM scheduler (prefill first, separate batches) and Sarathi-Serve, both with FlashAttention v2.6.1.

## Results
- Attention in hybrid batches is up to 59% faster (mean 28%) than separate prefill and decode kernels.
- Offline throughput with Sarathi+POD: 22%, 20% and 19% higher than Sarathi-Serve and 27%, 13% and 12% higher than vLLM for the three models.
- vLLM P99 TBT reaches 1.76 s (internal workload) and 1.36 s (arXiv workload) because of stalls; Sarathi-based systems avoid these.

## Limits
- Attention only. The end-to-end gain depends on attention's share of the step and on how much hybrid batching is used (R09:L13).
- A100 with FlashAttention v2 only; no Hopper or FlashAttention-3 support.
- Chunking raises attention time because of repeated KV loads (Sec. 5.2).

## Stated future work
"we leave extending POD-Attention support to FA-3 and Hopper architecture for future work" (also R07:L30).

## Engine support
research code only. Code is in github.com/microsoft/vattention (pod_attn), integrated in Sarathi-Serve. No ledger row shows a merge in vLLM or SGLang. The MuxWise paper says SGLang uses FlashInfer "to fuse them into a single kernel" for prefill and decode attention and expects it "to deliver performance similar to POD-attention" (arXiv 2504.14489v3, Sec. 4.1), so a similar fused kernel ships in SGLang, but it is not this code.

## Sources
- R09:L13, R07:L30
- https://arxiv.org/html/2410.18038 (abstract, Sec. 5, 5.2, 5.3.2, appendix A)
- https://arxiv.org/html/2504.14489 (Sec. 4.1)
