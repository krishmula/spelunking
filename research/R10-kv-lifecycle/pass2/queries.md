# Reviewer search terms as returned

## gem


1. `"Defeating Nondeterminism" OR "batch invariance" LLM inference KV cache prefix caching divergence 2025 2026`
2. `hybrid Mamba GDN prefix caching state checkpoint numerical drift OR divergence OR determinism vllm OR sglang 2026`
3. `vllm OR sglang OR tensorrt-llm hybrid Mamba GDN KV cache fp8 block_size page_size pool 2026`
4. `"unify_kv_cache_spec_page_size" OR "hybrid_kv_cache_manager" OR "mamba_page_size" vllm PR 2026`
5. `NIXL OR UCX OR Mooncake disaggregated KV transfer stalled read OR wedged peer OR circuit breaker OR per-peer budget vllm sglang 2026`
6. `RDMA stalled read pinned memory destination buffer QP reset OR bulkhead OR per-peer credit fault tolerance`
7. `site:github.com/vllm-project/vllm OR site:github.com/sgl-project/sglang mamba OR gdn prefix cache determinism OR drift OR mismatch`
8. `site:thinkingmachines.ai "Defeating Nondeterminism in LLM Inference"`
9. `site:github.com/vllm-project/vllm "55196" OR "64508" OR "unify_kv_cache_spec_page_size" OR "mamba_page_size"`
10. `site:github.com/sgl-project/sglang "HybridLinearKVPool" OR "mamba" "kv_cache_dtype" OR "radix" "page_size"`
11. `site:github.com/vllm-project/vllm "59874" OR "59971" OR "nixl" "wedged" OR "circuit" OR "invalidate"`
12. `site:github.com/ai-dynamo/nixl "cancel" OR "stuck" OR "timeout" OR "PROC" OR "invalidate"`
13. `site:arxiv.org "LubeRDMA" OR "SHIFT" RDMA failover OR stalled OR QP reset 2025 2026`
14. `"HybridLinearKVPool" sglang github OR "mamba_full_memory_ratio" sglang github`
15. `vllm "mamba" "fp8" "block_size" OR "align" "prefix caching" 0% hit rate github issue 2026`
16. `"Defeating Nondeterminism in LLM Inference" "batch-invariant" vllm OR sglang PR OR blog 2025 2026`
17. `site:lmsys.org deterministic inference batch invariant SGLang 2025 2026`
18. `"bulkhead" OR "per-peer" "in-flight" bytes OR credits RDMA OR RPC OR NIXL circuit breaker tail latency`

## astra


Searches included the following phrases and combinations.

- **C4** `2026 arxiv GDN recurrent checkpoint restore prefix cache logprob ranking flips branch scoring hybrid LLM`, `site:github.com sglang mamba GDN radix cache logprob drift scoring recompute 2026`, `does restoring recurrent state change branch ranking LLM cache path margin flips recompute`, `activation patching causal tracing hidden state substitution logit difference`, `HPC lossy checkpoint restart numerical reproducibility error`, `recurrent state GDN quantization error state cache restoration logits`.
- **C5** `2026 arxiv hybrid mamba FP8 kv cache block size prefix hits throughput workload checkpoint alignment`, `site:github.com vllm mamba fp8 kv prefix cache larger block size decouple`, `sglang hybrid recurrent checkpoint interval radix cache page size production throughput`, `can quantizing KV cache reduce goodput coarser checkpoint boundaries hybrid models`, `database page size compression buffer pool tradeoff workload page granularity`, `hybrid KV cache group block sizes mamba different block sizes alignment prefix 2026 PR`.
- **C6** `site:github.com vllm NIXL pull wedged timeout quarantine per peer circuit breaker KV blocks`, `2026 arxiv disaggregated serving RDMA KV transfer failures stragglers production isolation credits`, `site:github.com ai-dynamo nixl cancel transfer quiescence RDMA timeout`, `can per peer in flight byte limits bound stalled RDMA reads connection reset drain completions`, `RDMA credits RPC outstanding requests flow control`, `Ceph messenger per peer throttle bytes inflight limit`, `Envoy cluster circuit breakers maximum active requests per host`.


## grok

C4: hybrid GDN Mamba recurrent checkpoint restore branch ranking reversal logprob drift prefix cache 2026
 restored recurrent state vs recomputed state hybrid LLM serving decision invariance 2026 preprint
 SGLang hybrid GDN radix cache selected logprob drift repeated branch scoring
 PrefixChain compact prefix caching hybrid LLMs checkpoint compression decision 2026
 Run Exact Rest Compressed slot-efficient recurrent state caching hybrid 2026
 Same Request Different Answer Quantization Amplifies Cache-Induced Divergence LLM Serving hybrid
 compressed recurrent checkpoint restore ranking reversal tool choice hybrid LLM 2026.

C5: vLLM fp8 KV cache hybrid Mamba GDN memory benefit checkpoint boundary SLO goodput 2026
 narrower KV cache dtype hybrid recurrent checkpoint spacing recoverable prefix hit units 2026
 Native Dual Pools or Shared Paging hybrid LLM serving 2026 arxiv
 fp8 KV cache coarsens Mamba checkpoint block size hybrid prefix hit rate goodput reversal
 predeployment model predict hybrid KV dtype checkpoint coarsening SLO goodput 2026
 vLLM prefix-match-unit enable-mamba-shared-prefix-checkpoint hybrid 2026.

C6: NIXL stalled KV transfer destination bytes peer budget circuit breaker vLLM 2026
 vLLM pull 59874 timeout stalled KV loads holds timed out handles
 RDMA in-flight destination buffer reuse after timeout transport quiescence KV cache disaggregation
 per-peer credit outstanding RDMA destination buffer budget disaggregated LLM KV transfer 2026
 TCP congestion window per-connection outstanding bytes stalled connection collateral
 vLLM 59874 merged NIXL pull timeout kv_load_timeout current main
 NIXL destination quarantine unresolved bytes collateral healthy traffic stalled READ 2026.

