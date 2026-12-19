# Marconi: Marconi: Prefix Caching for the Era of Hybrid LLMs
- pan2024marconi / prefix-reuse / 2024 / MLSys 2025
## Problem
Recurrent layers update state in place, so a cached state cannot be rolled back to a shorter prefix. Only exact-match hits work, and naive per-block checkpointing floods the cache with large entries that are rarely reused.
## Mechanism
Radix tree of states. Admission keeps only states likely to be reused: the branch point found at a prefix's second occurrence, and end-of-round states for conversations. Eviction scores entries by FLOPs saved per byte plus recency, with the weight tuned by a fast grid search.
## Step budget part
Prefill repeated across requests. A hit skips prefill for the matched tokens.
## Evaluated under
AWS p4d.24xlarge with 8 A100-40GB; TTFT results use Jamba-1.5-Mini (12B active, 52B total) served with vLLM on 4 A100-40GB. Workloads: LMSys and ShareGPT conversations, plus SWEBench (R03:L38). Baselines: vanilla (no prefix cache), vLLM+ (authors' extension, checkpoint every 32-token block), SGLang+ (authors' extension with Marconi's admission, LRU eviction). Main metric is token hit rate, so batch size is not reported.
## Results
Up to 34.4x higher token hit rate, and 71.1% or 617 ms lower TTFT (abstract). Average hit-rate gain over vLLM+ is 4.5x, 7.3x, 34.4x on LMSys, ShareGPT, SWEBench (R03:L38).
## Limits
Ledger: hybrid models only; second-hit admission and FLOP-per-byte eviction are untested on pure-attention models; baselines are the authors' own extensions; predates vLLM's align-mode Mamba prefix caching; checkpoint interval is not studied (R03:L24, R03:L38, R03:L81, R03:L183). No adversarial or shifted-mix test (R01:L199).
## Stated future work
not found
## Engine support
research code only (authors extended vLLM and SGLang for the baselines). vLLM later documented its own Mamba align-mode prefix caching (R03:L185); the ledger does not link it to this paper.
## Sources
R01:L199, R03:L24, R03:L38, R03:L81, R03:L183, R03:L185; https://arxiv.org/html/2411.19379; arXiv API comment "MLSys 2025 camera-ready version".
