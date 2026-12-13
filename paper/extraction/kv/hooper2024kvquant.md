# KVQuant: KVQuant: Towards 10 Million Context Length LLM Inference with KV Cache Quantization
- hooper2024kvquant / kv-quantization / 2024 / NeurIPS 2024
## Problem
At long context the KV cache is the largest memory user, and earlier quantizers lose accuracy below 4 bits.
## Mechanism
Four parts: per-channel key quantization; quantizing keys before RoPE; non-uniform datatypes weighted by per-layer sensitivity; and per-vector dense-and-sparse quantization that stores outliers separately. Key calibration is offline; value scaling is computed online. Custom CUDA kernels.
## Step budget part
Bytes read per decode step. The paper calls small-batch generation memory-bandwidth bound, so fewer KV bytes shorten the attention read; the smaller cache also allows longer context.
## Evaluated under
Models: LLaMA, Llama-2, Llama-3, Mistral; perplexity on Wikitext-2 and C4. Kernel latency on 1 A6000 with LLaMA-2-7B-32K at several sequence lengths. Memory claims computed for 1 A100 80GB and an 8-GPU system. Baseline: fp16 KV and earlier quantizers. Kernel-level timing only; no batch size above 1, request rate or end-to-end serving result was found.
## Results
Under 0.1 perplexity loss at 3 bits on Wikitext-2 and C4. LLaMA-7B with up to 1M context on 1 A100 80GB and 10M on 8 GPUs. Key and value matrix-vector kernels up to about 1.7x faster than fp16 at 4 bits on LLaMA-7B.
## Limits
Stated: latency results cover memory-bandwidth-bound generation, not prompt processing; the end-to-end implementation copies data when the sparse outlier matrix grows. Ledger: perplexity, not task accuracy; no continuous batching or paged layout; outlier storage could grow under adversarial input (R01:L48, R03:L103).
## Stated future work
"In future work, we plan to optimize this by doing blocked allocation to avoid overheads from reallocating memory."
## Engine support
research code only. No engine row in the ledger; shipped engine quantizers are FP8, NVFP4 or group-wise integer (R03:L101, R03:L120, R03:L124).
## Sources
R01:L48, R03:L103, R03:L101, R03:L120, R03:L124; https://arxiv.org/html/2401.18079; arXiv API comment "NeurIPS 2024".
