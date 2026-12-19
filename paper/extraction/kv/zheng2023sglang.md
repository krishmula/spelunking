# SGLang (RadixAttention): SGLang: Efficient Execution of Structured Language Model Programs
- zheng2023sglang / prefix-reuse / 2023 / arXiv
## Problem
Programs that make many LLM calls share prompt prefixes, but engines discard the KV cache after each request and prefill the shared part again.
## Mechanism
RadixAttention keeps the KV cache of prompts and generations in a token-level radix tree. Leaves are evicted in LRU order. A cache-aware scheduler sorts waiting requests by matched prefix length. Theorem 3.1: DFS order of the tree is optimal for offline batches (R03:L44).
## Step budget part
Prefill repeated across requests. Shared KV also frees memory, which the paper says allows a larger batch size.
## Evaluated under
Mostly AWS G5 with NVIDIA A10G 24GB: 1 A10G for 7B models, several A10G with tensor parallelism for larger ones (8 A10G for Mixtral-8x7B); 4 A100 80GB for Llama-70B; 1 A100 for LLaVA-Next-34B. Models: Llama-2 7B to 70B, Mixtral-8x7B, LLaVA. Workloads: MMLU 5-shot, HellaSwag 20-shot, ReAct agents, tree-of-thought, JSON decoding, multi-turn chat, RAG. Baselines: Guidance v0.1.8 (llama.cpp), vLLM v0.2.5, LMQL v0.7.3. Batch size is not fixed; throughput is measured on many concurrent program calls.
## Results
Up to 6.4x throughput versus the baselines (abstract). Cache hit rate 50% to 99% on the benchmarks; scheduling reaches about 96% of the optimal hit rate on average (R03:L44).
## Limits
Optimality proof holds only for offline batches. Benchmarks are structured programs with heavy sharing, not production traces; no overload, workload-shift or multi-tenant test (R01:L198, R03:L44). Cache-aware scheduling can starve requests (stated).
## Stated future work
Stated directions: "adapting RadixAttention to operate across multiple levels of the memory hierarchy (e.g., DRAM, Disk)", "enabling fuzzy semantic matching within RadixAttention", "fixing starvation in cache-aware scheduling".
## Engine support
merged in SGLang (R03:L14 blog, R03:L34 eviction policy docs, R01:L104 radix_cache.py). The paper footnote also says RadixAttention was partially integrated into vLLM as an experimental feature.
## Sources
R01:L198, R03:L15, R03:L44, R03:L14, R03:L34, R01:L104; https://arxiv.org/html/2312.07104.
