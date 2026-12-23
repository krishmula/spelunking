# R08 constraints

- R identifier: R08. Started 2026-12-02. Status: closed 2026-12-02 at dossier; survivor C9'' MEASURE-FIRST, not run.
- Topic: T-02, speculative decoding optimization.
- Lenses (selected by Claude, 2026-12-02; the user supplied none): L-04 scheduling and admission control, L-05
  caching and memory hierarchy, L-08 speculative execution, L-10 load balancing and elasticity, L-16
  hardware-aware placement. Why: the user asked for gaps that papers state themselves, naming future work,
  open problems and narrow evaluation (small GPUs, no large-scale test). Those map to batch and load (L-04),
  memory and long context (L-05), the verify mechanism itself (L-08), scale-out (L-10) and hardware (L-16).
- Sampling method: the gap must be stated or clearly implied by the paper's own limitations, future-work,
  discussion or evaluation-setup sections. Unlike R07, papers are not restricted to industrial labs, and the
  sample is speculative decoding only.
- Kstack: plugin commit ed72d30.

## Goals and timeline

- Masters-thesis direction. Topic blocks of about 5 days (Krishna, 2026-10-14). One-year-thesis defaults apply:
  concrete mechanism, reproducible evaluation, strong baseline, measurable claim, open-source path, first
  kill-test within about a month.
- Nothing runs before Krishna writes a prediction (lab rule). This record designs kill-tests and does not run them.

## Compute

- Local: MacBook Air M5 (8-core GPU, 16 GB unified memory, fanless). vLLM 0.31.0 + vllm-metal, MLX 0.32.1.
  Models Qwen3 0.6B to 4B, 4-bit. vllm-metal spec decode: Gemma4 MTP, draft_model, ngram, dflash, dspark; greedy
  only, no async scheduling, no DP/PP with spec (R04 frontier/e-code.md section 6).
- Colab GPUs (vLLM on CUDA), single GPU only. Larger or multi-GPU access is unconfirmed.
- Measured (E00): Qwen3-4B 4-bit, 1k decode step = 17.6 ms weights matmul, 1.5 ms attention, 5.1 ms small kernels.

## Prior records

- R04 (T-02, L-01 to L-05): KILL, no survivor. Kills: adaptive speculation length, draft-state loss on
  preemption, suffix-cache size and eviction.
- R05 (T-02, L-06 to L-11): weak survivor C5'' (shared suffix draft cache leaks co-tenant outputs).
- R06 (T-02, L-12 to L-17): weak survivor (drafter as silent-data-corruption detector).
- R07 (four topics, lab papers): survivor R07-C2 (draft vocabulary misses on tool calls). Its spec slice read
  five lab papers: Leviathan, Chen, ReDrafter, SpecVocab, LLM-42.
- E07 (speculative verification depth by context length) is planned, foundation, not run.
- A candidate here that reduces to a prior kill or survivor is not new unless conditions changed. Prior ledgers
  are leads only; every source cited in R08 is reopened this session.

## Coverage

- Frontier (2026-12-02): four subagent slices, 127 opened sources. a-drafters (L1-L26), b-serving (L50-L76),
  c-draftfree-longctx (L100-L142), d-engines (L150-L180). Summaries in frontier/*.md.
- Pass 1: three threat-search subagents, L200-L302 (frontier/p1-*.md). Pass 2 sources reopened by me: L320-L331.
- Total 213 rows: one secondary (L328), one unverified and uncited (L220).
- By lens: L-04 and L-08 investigated in depth (batch crossover, adaptive verify, block drafters, step speculation).
  L-05 investigated (drafter KV, sparse KV, cross-adapter KV). L-16 investigated (GPU portability, unified memory,
  hybrid targets, EP). L-10 checked briefly (shared drafters, EP balance); multi-node elasticity uninvestigated.
- Uninvestigated: private fleet traces, non-NVIDIA datacenter accelerators beyond passing mentions, training-time
  speculation, sampling (non-greedy) equivalence.
- Tooling: bun is not installed; the ledger checker ran as a Python port with identical rules.
