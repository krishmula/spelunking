# KVFlow: KVFlow: Efficient Prefix Caching for Accelerating LLM-Based Multi-Agent Workflows
- pan2025kvflow / prefix-reuse / 2025 / arXiv
## Problem
Agents in a workflow have fixed prompts whose KV is reused at each invocation. LRU eviction cannot see the workflow order, so it drops KV shortly before reuse, which forces recompute or a swap-in stall.
## Mechanism
The workflow is described as an Agent Step Graph. Each agent gets a steps-to-execution value. Eviction at radix-tree node level removes the entries furthest from use. Background threads prefetch the next agents' KV from CPU memory to GPU so the load overlaps with the current step.
## Step budget part
Prefill repeated across requests. It keeps reusable prefixes on the GPU when memory is tight.
## Evaluated under
Setup 1: Llama-3.1-8B on 1 A10G 24GB (PCIe 2 GB/s). Setup 2: Qwen2.5-32B on 1 H100 80GB (PCIe 64 GB/s). Workloads: a 10-agent sequential workflow with fixed prompt lengths up to 8192 tokens (setting written 8192/32/32), and many independent workflows started at once on one H100. Baselines: SGLang with GPU-only cache and SGLang with HiCache (hierarchical radix cache). Greedy decoding.
## Results
Up to 1.83x over SGLang with HiCache for a single workflow with large prompts (8192/32/32 on A10G; 2.91x over GPU-only SGLang). Up to 2.19x with many concurrent workflows.
## Limits
Ledger: needs the workflow graph in advance; not general chat; no ablation that separates eviction from prefetch; no test of mispredicted or shifting workflows; prefetch assumes a separate CPU tier (R01:L200, R03:L19, R03:L39, R03:L170).
## Stated future work
not found
## Engine support
unknown. Evaluated against SGLang; no ledger row shows a merge. The NeurIPS 2025 venue in the ledger is from a search listing and unverified.
## Sources
R01:L200, R03:L19, R03:L39, R03:L170; https://arxiv.org/html/2507.07400.
