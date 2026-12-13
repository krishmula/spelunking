# Auditing prompt caching: Auditing Prompt Caching in Language Model APIs
- gu2025auditing / sharing-risks / 2025 / ICML 2025
## Problem
Cached prompts are processed faster. If a provider shares the cache across users, response time leaks whether someone else sent the same prompt. Providers did not document their sharing level.
## Mechanism
A statistical audit. Send prompts designed to be cache hits or misses, collect TTFT samples, and run a hypothesis test for a difference. Vary who sends the first prompt to tell per-user, per-organization and global sharing apart.
## Step budget part
None, it is a safety cost. Limiting sharing to one user or organization removes cross-user prefill savings.
## Evaluated under
Black-box tests on 17 commercial API providers (Anthropic, Amazon Bedrock, Azure OpenAI, Cohere, Deep Infra, DeepSeek, Fireworks AI, Google, Groq, Hyperbolic, Lepton AI, Mistral, OctoAI, OpenAI, Perplexity, Replicate, Together AI). Hardware, batch size and server load are unknown to the authors by design.
## Results
Prompt caching detected in 8 of 17 providers; global sharing across users in 7, including OpenAI. Timing also showed that OpenAI's embedding model is a decoder-only Transformer. After disclosure in October 2024, at least five providers made changes.
## Limits
Ledger: detection only, not prompt extraction; no eviction-driven or compression-driven leak; prefix or prompt caching only (R01:L3, R05:L241). The paper notes practical extraction attacks "face difficulties".
## Stated future work
"We hope that future work will continue to evaluate and audit the security and privacy of machine learning systems."
## Engine support
research code only (audit code at https://github.com/chenchenygu/auditing-prompt-caching). Related shipped defense: vLLM cache_salt, merged in PR #17045 (R01:L87).
## Sources
R01:L3, R05:L241, R01:L87; https://arxiv.org/html/2502.07776; arXiv API comment "Accepted at ICML 2025".
