# Pass 2 review: claude-opus-5-5 (effort medium, confirmed by host)

Full text lives in the child thread "R08 pass 2 reviewer (Opus)". Condensed verdicts and leads:

- C3': KILL. Production DeepInfer decode at EP64-128 with EPLB reports moe_lb 1.090 (not stated whether MTP was on);
  per-step balancers (Relief) absorb residue; LMSYS says MTP improves balance by raising batch; adjacent-token routing
  correlation weakest in DeepSeek-V3 (Patterns behind Chaos). Combination, Simplicity, Scale kill.
- C4': NARROW, MEASURE-FIRST, low confidence. Neighbours: Shared-Prefix KV reuse (lossy), CacheReforge (stale-adapter KV
  drift KL, 5.44% layer recompute repair), LiveLoRA (exact migration for structured adapters), vLLM Uno PR (LoRA drafter
  on base KV, mirror image). Card flaw: EAGLE-3 needs target hidden states, so it is no TTFT baseline. New question:
  how acceptance falls with adapter distance (base->B, A->B, version gap 1-32), reported against CacheReforge KL.
- C5': KILL as posed. Lookahead Reasoning shows step-level and token-level compose; fair baseline is both; token-SD
  baseline swings 1.37x by engine (EAGLE-3 SGLang vs vLLM), larger than the 1.2x margin; matched accuracy needs many seeds.
- C9': NARROW, MEASURE-FIRST. Baseline should be ASPIRE (~27% over prior self-spec), not SparseSpec. SGLang maintainer
  called MTP over hiSparse "mostly negligible" at high concurrency. MiMo-7B MTP acceptance 0.88 at depth 1, 0.18 at
  depth 2. Question: batch 16-64 without host offload, MiMo-7B-RL, beat ASPIRE by 10%.
- Ranking: C9' > C4' > C5' > C3'.
