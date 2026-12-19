# StreamingLLM: Efficient Streaming Language Models with Attention Sinks
- xiao2023efficient / token-eviction / 2023 / ICLR 2024
## Problem
In long streaming use the KV cache grows without bound, and models fail past their training length. A plain sliding window fails once the first tokens leave the cache.
## Mechanism
Keep the KV of a few initial "attention sink" tokens plus a rolling window of recent tokens. Positions are assigned within the cache. Optionally pre-train with a dedicated sink token.
## Step budget part
Bytes read per decode step. The cache has a fixed size, so attention cost and memory stay constant as text grows.
## Evaluated under
1 NVIDIA A6000 with Llama-2-7B and Llama-2-13B for speed, using Hugging Face Transformers. Models for quality: Llama-2, MPT, Falcon, Pythia. Baseline: sliding window with recomputation. Single stream only; no batch size above 1 or request rate is reported.
## Results
Stable language modeling up to 4 million tokens. Up to 22.2x per-token speedup over sliding window with recomputation.
## Limits
Stated: it does not extend the context window or long-term memory, so it is not suited to tasks that need long-range dependence. Ledger: stability is perplexity, not retrieval; TensorRT-LLM's sink_token_length field is now deprecated (R03:L106, R03:L122). MLSys 2025 found its gain vanishes above batch 4 at 1024 tokens (R03:L98).
## Stated future work
"Future research efforts should target enhancing these models' capabilities to utilize extensive contexts better."
## Engine support
merged in MLX. mlx-lm ships RotatingKVCache(max_size, keep), which the ledger describes as window plus sink (R03:L124). The ledger does not show a named StreamingLLM port in vLLM or SGLang.
## Sources
R01:L41, R03:L106, R03:L122, R03:L124, R03:L98; https://arxiv.org/html/2309.17453; arXiv API comment "ICLR 2024".
