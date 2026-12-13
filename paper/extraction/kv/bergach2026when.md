# SRFT int4 KV cache: When Quantization Is Free: An int4 KV Cache That Outruns fp16 on Apple Silicon
- bergach2026when / kv-quantization / 2026 / arXiv
## Problem
KV quantization is usually seen as trading speed for memory, because dequantization adds work. The paper asks whether that holds on unified memory.
## Mechanism
One fused Metal kernel: sign-randomized FFT rotation, per-channel scale, per-group abs-max, int4 nibble packing. Exposed as a Hugging Face Cache subclass so generate() runs unchanged.
## Step budget part
Bytes read per decode step. The paper's reason: a 3x smaller cache moves 3x less per decode step, which outweighs the kernel's roughly 25 ns per vector.
## Evaluated under
1 Apple M1, 8-core GPU, 16 GB unified memory, PyTorch MPS. Models: SmolLM2 135M/360M/1.7B, Qwen2.5-1.5B, Gemma-3 1B. Prefix lengths 256 to 4096 tokens. Perplexity on 8192 Cosmopedia tokens. Baseline: fp16 cache in Hugging Face transformers. The batch size of the end-to-end latency test was not found; the ledger describes it as batch-1 style (R03:L211).
## Results
Gemma-3 1B: 3 to 8% lower ms per token than fp16 across 256 to 4096-token prefixes. Qwen2.5-1.5B: 0.7 to 2.6% lower up to 1K prefix. 3x persistent memory compression. Fused kernel at 24.6 ns per vector (182 GFLOPS) at head dim 128.
## Limits
Stated: the usual trade-off returns on GPUs with separate memory; Qwen's 4-bit per-token perplexity gap is reduced (+7975 to +638.6) but not closed. Ledger: single author; Hugging Face integration, not a paged batched engine; batch sizes not stated (R03:L211).
## Stated future work
Closing the remaining Qwen gap "likely requires clip-aware quantization or a learned bin mapping, left to future work".
## Engine support
research code only. Related shipped features: mlx-lm QuantizedKVCache and server --kv-bits (R03:L124, R03:L166) and vllm-metal TurboQuant (R03:L127); an open mlx-lm issue reports higher peak memory with quantized KV (R03:L167).
## Sources
R03:L211, R03:L124, R03:L166, R03:L127, R03:L167; https://arxiv.org/html/2605.05699.
