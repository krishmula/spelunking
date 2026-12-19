# CacheGen: CacheGen: KV Cache Compression and Streaming for Fast Large Language Model Serving
- liu2023cachegen / offload-transfer / 2023 / SIGCOMM 2024
## Problem
Reusing a context's KV cache avoids prefill, but the KV tensors are large. Fetching them over a network link of a few Gbps can take longer than recomputing.
## Mechanism
A tensor encoder uses delta encoding between nearby tokens, layer-wise quantization and arithmetic coding to turn KV cache into a compact bitstream. A streaming controller picks, per chunk, an encoding level or falls back to sending text and recomputing, to keep delay within an SLO as bandwidth changes (R05:L278).
## Step budget part
Prefill repeated across requests. It makes loading stored KV faster than prefilling the context again.
## Evaluated under
NVIDIA A40 server with 4 GPUs. Models: fine-tuned Mistral-7B, Llama-34B, Llama-70B with up to 32K context. 662 contexts from LongChat, TriviaQA, NarrativeQA, WikiText (LongChat contexts about 9.2K to 9.6K tokens). Bandwidth varied, for example 2 Gbps. Baselines: KV quantization, sending text, context compression. Mostly single-request TTFT; one test varies the number of concurrent requests on one GPU (Mistral-7B).
## Results
KV size 3.5 to 4.3x smaller and fetch-plus-process delay 3.2 to 3.7x lower than the quantization baseline; 3.1 to 4.7x faster than loading text with under 2% accuracy drop. Adaptation cuts SLO violations from 81% to 8% versus the quantization baseline (R05:L278).
## Limits
Stated: with very fast GPUs and low bandwidth it "might not significantly improve over the text context baseline"; tested on A40 only; little public data on how often contexts are reused. Ledger: covers context loading only (R05:L278).
## Stated future work
"Future work includes extending CacheGen to stream KV caches incrementally." "Evaluating CacheGen on more powerful GPUs and larger LLMs is left for future work."
## Engine support
research code only (https://github.com/UChi-JCL/CacheGen, stated in the abstract). No ledger row shows a merge into an engine.
## Sources
R05:L278; https://arxiv.org/html/2310.07240; arXiv API comment "SIGCOMM'24".
