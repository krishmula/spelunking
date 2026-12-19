# KIVI: KIVI: A Tuning-Free Asymmetric 2bit Quantization for KV Cache
- liu2024kivi / kv-quantization / 2024 / ICML 2024
## Problem
With larger batch sizes and longer contexts the KV cache dominates memory, and loading it leaves the compute cores idle, which limits speed (abstract).
## Mechanism
Study of element distributions shows keys should be quantized per channel and values per token. KIVI applies this at 2 bits with no tuning. A small window of the most recent tokens (residual length 32 or 128) stays in full precision so quantization runs in groups.
## Step budget part
Memory that limits batch size. The paper also argues fewer KV bytes are loaded per step.
## Evaluated under
1 NVIDIA A100 80GB. Models: Llama-2, Falcon, Mistral families; throughput test on Llama-2-7B. Quality on normal-context tasks and LongBench. Throughput workload: synthetic requests with ShareGPT-like lengths (prompt 161, output 338 on average); batch size is raised until out of memory. Baseline: FP16 KV cache in the authors' Hugging Face based stack.
## Results
2.6x less peak memory including weights; up to 4x larger batch size; 2.35x to 3.47x throughput on that workload (abstract, conclusion).
## Limits
Ledger: throughput measured in the authors' Hugging Face stack, not a paged engine; an MLSys 2025 study finds KIVI's gains shrink there and outputs lengthen 1.69x (R03:L102, R03:L98). No adversarial test of the outlier-channel assumption (R01:L47).
## Stated future work
"In the future, we will further optimize the implementation to reduce the overhead of quantization process during the prefill and decoding phase."
## Engine support
research code only. Engines ship other KV quantizers: FP8 in vLLM (R03:L101, R01:L168), FP8 and experimental NVFP4 in SGLang (R03:L120), group-wise 8-bit default in mlx-lm (R03:L124, R03:L166). No ledger row shows KIVI's 2-bit scheme merged.
## Sources
R01:L47, R03:L102, R03:L98, R03:L101, R01:L168, R03:L120, R03:L124, R03:L166; https://arxiv.org/html/2402.02750; arXiv API comment "ICML2024".
