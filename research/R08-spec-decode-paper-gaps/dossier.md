# Can an MTP head draft on top of sparse self-speculation without losing its acceptance?

2026-12-02 · Status: MEASURE-FIRST · Gap confidence: medium (pass 2 had no non-Anthropic reviewer) · Survivor: R08-C9''

## Record and scope

- R08, topic T-02 speculative decoding optimization. Lenses selected by Claude because the user supplied none: L-04
  scheduling and admission control, L-05 caching and memory hierarchy, L-08 speculative execution, L-10 load
  balancing and elasticity, L-16 hardware-aware placement.
- Method: every candidate started from a gap a paper states in its own limitations, future-work or evaluation-setup
  text. Engine issues and production posts decided whether the gap still matters at scale.
- Coverage: 213 opened sources (one secondary, one marked unverified and uncited). The frontier spans four slices:
  drafter methods, serving systems, draft-free and long-context methods, and engines with production studies.
  Pass 1 searched threats for all ten cards. Pass 2 reviewers were Fable 5.1 and Opus 5.5. GPT-6.1 Sol failed to
  start its tools and Grok is disabled, so the panel had no cross-family reviewer. Private serving fleets and
  unreleased systems are outside the evidence.
- Prior records: R04 killed adaptive speculation length, draft-state loss and suffix-cache sizing; several R08 gaps
  reduced to those and were screened out. R07-C2 (draft vocabulary on tool calls) and E07 are unrelated. SpecMem
  [L129] weakens R05's survivor C5''; that is logged in decisions.tsv for a later recheck.
- Constraints: masters thesis, first kill-test within about a month, MacBook Air M5 16 GB plus single Colab GPU.
  Nothing runs before Krishna writes a prediction.

## Summary

Long reasoning outputs make decode memory-bound on attention: every new token rereads a KV cache tens of thousands
of tokens long. SparseSpec answers this by letting the model draft its own tokens with sparse attention and checking
them with full attention [L118]. ASPIRE later beat SparseSpec-class systems by about 27 percent [L119]. A small MTP
head could draft several tokens cheaply on top of that sparse pass, so one sparse pass would yield more than one
token. The SparseSpec authors describe exactly this three-level design and leave it as future work [L331]. Nobody
has measured whether the MTP head still drafts well when it reads hidden states from a sparse-attention pass instead
of a full one. The first experiment measures that acceptance and composes it with measured pass costs. If the bound
does not beat ASPIRE by 10 percent, the idea dies before any system work.

Precisely: the open fact is MTP acceptance conditioned on sparse-attention hidden states, and the open question is
whether a lossless MTP, sparse-check, full-verify hierarchy beats the best single level (ASPIRE or EAGLE-3) at batch
8 to 32 with 32k-token outputs below GEMM saturation.

## Research question

At batch 8 to 32 with 32k-token reasoning outputs and no host offload, does a lossless three-level hierarchy (MTP
drafts, sparse-attention self-check, full-attention verify) raise decode throughput by at least 10 percent
(heuristic) over ASPIRE and over EAGLE-3 alone, with identical greedy output?

The answer is "no" if MTP acceptance conditioned on sparse-pass hidden states yields under 1.5 tokens per sparse
pass, or the composed bound is under 10 percent over ASPIRE at every batch from 8 to 32.

## Background

Sparse self-speculation, in plain words: the model generates k tokens while looking at only a small chosen part of
its KV cache, which is fast because attention dominates at long context. Then one full-attention pass checks all k
at once and keeps the prefix that matches what full attention would have produced. Output is identical to normal
decoding. SparseSpec chooses the sparse part from the attention scores of the last full pass (PillarAttn) and
refreshes it at every verify [L118] [L260].

The weak point is that each sparse draft step is still a full forward pass through all layers' weights. At batch
the weights reads (GEMM) dominate a sparse step, so drafting costs almost as much compute as decoding [L260]. The
authors note that sparse attention helps less when FFN dominates [L260].

An MTP head predicts the next one or more tokens from the model's last hidden state at almost no cost. Used as a
drafter it lets one forward pass produce more than one token. MiMo-7B's MTP head accepts 0.88 at depth 1 but only
0.18 at depth 2 [L330], so it is about one token deep.

The hierarchy puts MTP on top: MTP proposes tokens, a sparse pass checks them into a buffer, and once enough are
buffered a full pass verifies the buffer [L331]. Correctness holds by the same argument as TriForce's hierarchy:
every committed token passes the full verify [L110].

The unresolved coupling: in the hierarchy the MTP head reads hidden states produced by the sparse pass. Those states
are an approximation. If the head's acceptance falls on them, the middle level yields about one token per pass and
the hierarchy is SparseSpec plus overhead.

## What prior work already answers

| Work | What it solves | What it leaves open | Source |
|---|---|---|---|
| SparseSpec | Lossless sparse self-speculation at batch for reasoning | MTP hierarchy, stated as future work | [L118] [L260] [L331] |
| ASPIRE | Per-request asynchronous sparse self-speculation, about 27% over prior self-speculation | No learned drafter on top | [L119] |
| TriForce | Lossless hierarchy with a small model and sparse KV, batch 6 at most | MTP heads, serving batch | [L110] |
| SpecPV | Drafts, partial-KV checks, periodic full verify | Batch 1, approximate | [L120] |
| Dustin | Draft tokens verified on sparse KV at batch 16, 32k | No final full verify, lossy | [L263] |
| HiSpec, ECHO | Batched lossless multi-level verification | Middle level is early exit, not sparse KV | [L261] [L268] |
| Hierarchical SD theory | Optimal stacking of drafters | Gains up to about 1.2x over best single level at batch 1 | [L262] |
| Windowed-MTP, Adaptive DHiSparse | MTP or learned drafters over sparse KV at batch | Lossy against dense, or two levels only | [L264] [L265] |

## The gap

I did not find public work that measures a lossless MTP, sparse-check, full-verify hierarchy at serving batch, or
that measures MTP or EAGLE head acceptance when the head reads sparse-attention hidden states. The closest threats
are the SparseSpec authors, who specified the design [L331], and an SGLang attempt to run MTP over its sparse KV
that closed without merging [L266].

## Why now

Reasoning and RL rollouts produce 10k to 100k-token outputs at batch, where attention reads dominate decode [L118].
Native MTP heads now ship with open reasoning models [L330]. Batched sparse self-speculation became practical in
the last year [L118] [L119].

## Hypotheses

1. MTP acceptance on sparse-pass hidden states stays within 0.05 of acceptance on full-pass states, because
   PillarAttn keeps the tokens that carry most attention mass. Shows as near-equal acceptance in a paired replay.
2. With about 1.9 tokens per sparse pass, the composed throughput beats SparseSpec by about 1.4 times and ASPIRE by
   10 percent or more at batch 16 and 32k. Fable's composition gives 1.25, 1.46 and 1.63 times over SparseSpec at
   1.5, 2.0 and 2.5 tokens per pass (pass2/fable.md); this is a reviewer's estimate, not evidence.
3. The gain disappears near GEMM saturation, because the hierarchy adds FFN rows per committed token.

## Evidence against

- Ownership: the SparseSpec authors wrote the design and have the code [L331]. Scoop risk is high. Answer: none;
  the first test is cheap, so the risk is a lost week, not a lost year.
- The single-level bar moved: ASPIRE improves about 27 percent over prior self-speculation [L119]. The comparator is
  ASPIRE, not SparseSpec. Hypothesis 2 is borderline against it.
- MTP is about one token deep [L330], which caps the middle level near 1.9 tokens per sparse pass.
- Hierarchies elsewhere add at most about 1.2 times over the best single level [L262].
- At high concurrency the regime may not exist: frontier deployments avoid sparse KV at decode when capacity is not
  binding (Opus's reading of the DeepInfer Q&A, not separately verified), and SparseSpec uses host offload to reach
  large batch [L118].

## Experiments already run

| Experiment | Setup | Result | What it changed |
|---|---|---|---|
| none | | | No experiment ran in R08. |

## Validation plan

Proposed work; no E record exists yet. Thresholds are heuristics, logged in decisions.tsv before any run.

**Step A, acceptance screen.** MiMo-7B-RL (native MTP) on 20 to 50 long reasoning traces (AIME or MATH), contexts
8k to 32k where memory allows. At each position record:

- `a_full`: MTP depth-1 draft equals the full-attention greedy token, with the head reading full-pass states.
- `a_sparse`: MTP depth-1 draft equals the sparse-pass greedy token, with the head reading sparse-pass states.
- `a_sf`: sparse-pass greedy token equals full-pass greedy token. This reproduces SparseSpec's acceptance as a
  calibration check.

Use PillarAttn-style top-k selection from the previous full pass at SparseSpec's sparsity, in plain PyTorch.
Tokens per sparse pass is 1 plus the expected accepted MTP tokens under `a_sparse`.

**Step B, analytic bound.** Compose tokens per sparse pass, `a_sf` and measured per-pass costs into throughput at
batch 8, 16 and 32 at 32k. Measure costs with a single-GPU microbenchmark of full and sparse attention plus GEMM, or
take them from SparseSpec's tables, rechecked. Compare with ASPIRE's reported speedup in the matching setting and
with EAGLE-3 alone.

**Decision rules (heuristic):**

- KILL if tokens per sparse pass < 1.5, or the bound is < 1.10x over ASPIRE at every batch from 8 to 32.
- PIVOT if the bound clears 1.10x only at batch 8 or only below 16k context: narrow to a small-batch latency claim.
- GO (build a prototype on SparseSpec's code) if the bound is ≥ 1.10x over ASPIRE at batch 16 and 32k and ≥ 1.10x
  over EAGLE-3 alone.

What it cannot support: a timed system claim. The bound treats verification as ideal and ignores scheduling and KV
slot bookkeeping, which the SGLang attempt shows is non-trivial [L266].

## Compute requirements

- Resource readiness: Step A and Step B run now on Colab; the decisive timed test is blocked on an 80 GB GPU.
- Blocker: batch 16 at 32k on a 7B to 8B target needs about 77 GB of KV (Fable's estimate). The Air cannot hold it,
  and Colab T4 or L4 cannot either.
- Local screening: the Air can run the acceptance screen only if an MTP model and sparse attention can be written in
  MLX (Gemma4 MTP is supported by vllm-metal; unconfirmed for this use). A Mac acceptance number does not establish a
  CUDA throughput result.
- Ideal: one H100 or H200 80 GB, MiMo-7B-RL, the SparseSpec codebase, ASPIRE if released, EAGLE-3 baseline, batch 8
  to 32, 32k outputs.
- Lower-resource: Colab A100 40 GB at batch 8 and 16k. It keeps the memory-bound regime but cannot speak for batch 32.
- Estimates (assumption-labelled): Step A under 5 GPU-hours; Step B a few hours; timed validation 20 to 40 GPU-hours
  plus engineer-weeks of integration.
- Access: Colab confirmed; 80 GB unconfirmed. Next action: ask whether an H100 or A100 80 GB can be booked before the
  GO decision. Do not book or spend without approval.

## Learning before implementation

- Read SparseSpec sections 3 and 4 and the MTP paragraph of its discussion [L118] [L331]: how PillarAttn picks the
  sparse set and why verify scores make the refresh free.
- Read ASPIRE's cost model [L119]: why per-request verify timing beats a synchronized batch.
- Read TriForce's correctness argument [L110]: why buffering through a middle level stays lossless.
- Recheck in the source two numbers the plan rests on that came via reviewers: SparseSpec's 6.16 of 8 accepted and
  its per-step attention and GEMM split.
- Open doubt: whether `a_sparse` is the right acceptance. The middle level accepts against the sparse model, so `a_sf`
  sets how much of the buffer survives the full verify. Both enter the bound.

## Evaluation plan

- Baselines: ASPIRE (strongest single level) [L119], SparseSpec [L118], EAGLE-3 or native MTP alone, plain decoding.
- Workloads: AIME, MATH and LiveCodeBench reasoning traces with 16k to 32k outputs; public RL-rollout prompts.
- Metrics: decode throughput, TPOT, tokens per sparse pass, `a_sparse`, `a_sf`, p95 completion time.
- Constraint: identical greedy output to plain decoding.
- Scale needed for the final claim: one 80 GB GPU at batch 8 to 32. Multi-GPU is not needed.

## Plan

1. Week 1: Krishna writes a prediction for `a_sparse` versus `a_full`. Run Step A on Colab. Decision: KILL if fewer
   than 1.5 tokens per sparse pass.
2. Week 2: Step B analytic bound against ASPIRE. Decision: GO, PIVOT or KILL by the rules above.
3. Weeks 3 to 8 if GO: prototype on SparseSpec's code; timed batch sweep on an 80 GB GPU.
4. Months 3 to 12: scheduling of the three levels per request (ASPIRE-style), integration into vLLM or SGLang, paper.

## Risks and threats

- Scoop: the SparseSpec group publishes it. Response: check their repo and arXiv before Step B; if published, keep the
  acceptance-under-sparse-states measurement only if they did not report it.
- Scale: the regime vanishes at high concurrency. Response: restrict the claim to the capacity-bound mid-batch band.
- Feasibility: no 80 GB GPU. Response: Steps A and B still decide the question; the timed claim waits.

## Second survivor: C4''

MEASURE-FIRST, gap confidence low, runnable now on the Air. Question: for standard LoRA, how does greedy full-window
acceptance of adapter-B drafting on mismatched KV fall with adapter distance (base to B, A to B, version gap 1 to
32), and does it stay high where training-free lossy sharing loses more than 3 accuracy points? The Callo authors
pose the case [L65]. LRAgent, PReCache, ForkKV, CacheReforge and LiveLoRA already remove most of the re-prefill
lossily or exactly [L324] [L325] [L326] [L327] [L328]. Heuristic decision rule: KILL if acceptance on those pairs is
under half the exact-KV ceiling; continue if at least 0.8 of it.

## Candidates considered

- C1 drafter memory at long context: answered by Adaptive DHiSparse and H-Spec [L211] [L208].
- C2 load-aware block size for DFlash: D-Cut and four engine PRs [L202] [L204] [L205] [L206] [L207].
- C3 verify-token skew under expert parallelism: per-step balancers and production imbalance data [L320] [L322].
- C5 step-level speculative reasoning at batch: composes with token-level speculation [L329].
- C6 low-bit self-drafting on the Air: BitNest and BS-Spec exist [L249] [L250]; E00 arithmetic caps it.
- C7 crossover prediction across GPUs: SpecSearch [L200].
- C8 fairness for a shared drafter: standard fair queueing; no deployment shows it [L297] [L66].
- C10 verify cost on hybrid targets: measured and fixed by HybridSpec and kernel PRs [L132] [L215].
- Nine further author-stated gaps were screened out at the frontier (candidates.md header).

## References

- [L110] TriForce, COLM 2024. https://arxiv.org/html/2404.11912
- [L118] Accelerating Large-Scale Reasoning Model Inference with Sparse Self-Speculative Decoding, arXiv 2025. https://arxiv.org/html/2512.01278
- [L119] ASPIRE, arXiv 2026. https://arxiv.org/abs/2609.17943
- [L120] SpecPV, arXiv 2025. https://arxiv.org/abs/2512.02337
- [L260] SparseSpec, MLSys 2026. https://proceedings.mlsys.org/paper_files/paper/2026/file/66a026c0d17040889b50f0dfa650e5e0-Paper-Conference.pdf
- [L261] HiSpec, arXiv 2025. https://arxiv.org/abs/2510.01336
- [L262] Fast Inference via Hierarchical Speculative Decoding, arXiv 2025. https://arxiv.org/abs/2510.19705
- [L263] Dustin, arXiv 2026. https://arxiv.org/abs/2606.24957
- [L264] Windowed-MTP, arXiv 2026. https://arxiv.org/abs/2607.21535v2
- [L265] Adaptive DHiSparse, arXiv 2026. https://doi.org/10.48550/arxiv.2610.13708
- [L266] SGLang PR #23239, MTP with hiSparse. https://github.com/sgl-project/sglang/pull/23239
- [L268] ECHO, EMNLP 2026. https://aclanthology.org/2026.emnlp-main.177.pdf
- [L330] vLLM PR #25136, MiMo-7B MTP. https://github.com/vllm-project/vllm/pull/25136
- [L331] SparseSpec arXiv HTML, discussion section. https://arxiv.org/html/2512.01278
- C4'' and killed-candidate sources: see ledger.tsv rows cited above.
