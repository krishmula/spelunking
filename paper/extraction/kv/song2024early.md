# Early Bird (timing side channels): The Early Bird Catches the Leak: Unveiling Timing Side Channels in LLM Serving Systems
- song2024early / sharing-risks / 2024 / arXiv (comment says accepted by IEEE TIFS)
## Problem
Shared prefix caches make a request faster when another user's prompt shares its prefix. A co-tenant can measure that and learn other users' prompts or the system prompt.
## Mechanism
Attack. The attacker sends candidate prompts and measures TTFT; a classifier decides hit or miss. A token-by-token search extends the recovered prefix. Batches of unrelated requests evict the cache to reset state. A second attack targets semantic caches. Proposed mitigation: share prefixes only in units of k tokens; anonymize PII for semantic caches.
## Step budget part
None, it is a safety cost. The mitigation gives up part of the prefill saving from prefix reuse.
## Evaluated under
1 Lenovo server with 2 Intel Xeon E5-2678 v3, 100 GB DDR4 and 2 NVIDIA A100 80GB. Systems attacked: SGLang (KV cache), GPTCache (semantic cache), and online services in black-box tests (R01:L1). Model list: not found in the fetched sections. Request load during attack: not found.
## Results
99% accuracy in detecting per-token KV cache hits; 89.0% average prompt recovery accuracy. With sharing in units of k tokens, recovery drops from 91.5% (k=1) to 49.0% (k=4) (R03:L57). In a weaker setting the attack recovers 81 tokens with 519 guesses.
## Limits
Ledger: eviction is used only to reset state, not as a leak signal; no leakage through KV compression or eviction policies; the hit-rate cost of coarser sharing units is not measured (R01:L1, R03:L57).
## Stated future work
"Extending such noise-reduction strategies to remote LLM scenarios remains an avenue for future research."
## Engine support
research code only for the paper's k-token mitigation; no ledger row shows it merged. The leak itself was reported to SGLang in issue #1504 (R01:L103). vLLM assigned CVE-2025-46570 to the same class of leak and merged cache salting, a different defense, in PR #17045 (R01:L89, R01:L87).
## Sources
R01:L1, R03:L57, R05:L289, R01:L103, R01:L89, R01:L87; https://arxiv.org/html/2409.20002.
