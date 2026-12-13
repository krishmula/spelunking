# SuffixDecoding: Extreme Speculative Decoding for Emerging AI Applications
- bibkey: oliaro2024suffixdecoding / group: lookup-draft / year: 2024 / venue: NeurIPS 2025
## Problem
Agent workloads send repetitive requests with long predictable outputs. Draft model methods do not exploit this.
## Mechanism
Keep a global suffix tree over previous outputs and a per-request suffix tree over the current prompt and output. At each decode step, match the recent tokens in the trees and propose a continuation. The draft length adapts: more tokens when the match score is high, fewer when it is low. A hybrid mode falls back to EAGLE-3 when the score is low.
## Step budget part
No draft model forward pass. Adds CPU lookup (about 11 to 12 microseconds per token) and update (about 4 microseconds), and host memory for the tree (1,670 MB at 27M tokens to 6,150 MB at 572M tokens, R04:L12). The verification pass is wider.
## Evaluated under
- Hardware: AWS p5.48xlarge with 8 H100 80G; each baseline ran on one H100.
- Target: Llama-3.1-8B-Instruct.
- Benchmarks: Spec-Bench, AgenticSQL, SWE-Bench (OpenHands).
- Batch size: batch 1 for the main comparisons ("on a single H100 GPU with batch size 1"). One end-to-end test runs 8 tasks at once on vLLM with 4 H100, 4-way tensor parallelism and prefix caching.
- Prompt length: not found.
- Sampling temperature: not found.
- Baselines: vanilla decoding, EAGLE-2, EAGLE-3, Token Recycling, and other model-based and model-free methods.
## Results
AgenticSQL: mean 5.3x over vanilla decoding, 2.8x over EAGLE-2/3, 1.9x over Token Recycling. Mean accepted tokens per step 6.24 on AgenticSQL and 7.55 on SWE-Bench against 3.16 for EAGLE-3 (R04:L12). Hybrid on Spec-Bench: 2.5x against 2.4x for EAGLE-3 and 2.2x for Token Recycling. Hybrid tree variant on AgenticSQL: 4.1x.
## Limits
Ledger (R04:L12, R04:L237): eviction is proposed (LRU) but no eviction policy is evaluated; scaling with batch size or request rate is not reported; sharing the global tree across tenants, persistence, and multi-node consistency are not treated. Ledger (R08:L102): it does not show the global tree is safe or efficient under multi-tenant batch load.
## Stated future work
Appendix B says "it is also straightforward to incorporate cache eviction (e.g. LRU) into Suffix Decoding" but does not evaluate it (R04:L12). The paper calls some open items "interesting and important directions for future work"; the exact list was not captured.
## Engine support
merged in vLLM. vLLM docs expose suffix decoding options (R04:L241, R04:L128). It also ships in Arctic Inference (R04:L108, R04:L109). A GPU suffix decoding RFC is open in vLLM (R04:L110).
## Sources
- Ledger rows for this paper: R04:L12, R04:L107, R04:L188, R04:L237, R05:L126, R08:L102
- Fetched in this run: https://arxiv.org/html/2411.04975 ; arXiv API record for arxiv:2411.04975
- Engine and other ledger rows: R04:L241, R04:L128, R04:L108, R04:L109, R04:L110
