# Pass 1 threat search: C3, C6, C9

New rows L240 to L269 are in `p1-hw.tsv`. Existing ledger rows are cited by their ids.

## C3. Verification cost of MoE speculation under expert parallelism at batch above 1

What changed since R06 C7' (killed): C7' asked whether MTP gain changes with EP degree. That needed 8+ GPUs and could not
isolate EP degree. C3 asks about the marginal cost of each verify token, and a routing-trace screen runs on one GPU.
Since then, two papers show that a request's draft tokens route to the same experts (L240, L72). That gives a
mechanism the trace screen can test. The decisive EP measurement is still blocked on compute, as C7' was.

- 1 Novelty: Survives, narrowly. No source measures per-rank load or all-to-all cost from verify tokens under EP. L240 is
  TP-only at batch 1 to 128, L241 is single-device, and L242 models SD plus EP but assumes all-to-all traffic is
  regular. L61 and L73 do not break down the cost.
- 2 Adjacent work: Narrows. Per-rank load analysis from routing traces at EP64 already exists without SD (L244). The
  vLLM engine records EPLB load with MTP (L248). Adding draft tokens to that pipeline is engineering.
- 3 Combination: Narrows. L240 already models the expert overlap of verify tokens from routing statistics. Mapping that
  model onto an EPLB placement is "A applied to B", unless per-rank skew differs from the unique-expert effect.
- 4 Simplicity: Open, and leaning toward the null result. The baseline that verify tokens cost (k+1) times an ordinary
  token is textbook (L245) and built into engine buffer sizing (L247). In memory-bound EP decode, cost follows activated
  experts and not tokens (L243). Correlation lowers the activated-expert count (L240, L72), which is the opposite
  direction to the card's hypothesis.
- 5 Scale: Open. At batch 64 to 256 per rank, nearly every expert is active, so the activated-expert effect fades and
  token skew can matter. No data covers this regime.
- 6 Oracle: Open. No bound exists on how much correlated verify tokens raise the per-rank maximum load over the mean.
  Engine effects such as buffer sizing changed step time 6x in one PR (L246), so a 10 percent effect is hard to isolate
  end to end.
- 10 Scoop: low. Recent MoE-SD work stays on single devices (L240, L241, L63, L64).

Queries run: speculative decoding / MTP + expert parallelism all-to-all cost of verify tokens and load imbalance; MTP
plus wide EP DeepEP dispatch/combine cost per verify token; SD plus EP straggler and correlated routing across nodes;
DeepEP num_max_dispatch_tokens_per_rank with MTP/EAGLE issues; vLLM/SGLang MTP plus EPLB imbalance regressions. I also
fetched the full text of L240 (no EP in either half) and L242 §3.2 and §4.1.3 (modeled, assumes regular all-to-all).

Recommended verdict: **NARROW**, MEASURE-FIRST, low gap confidence. Smaller question: from DeepSeek-class MTP routing
traces placed with EPLB (EP8 to EP64, batch 64 to 256 per rank), do a request's K+1 correlated verify tokens raise
per-rank max/mean token load by more than 10 percent (heuristic) over K+1 independent tokens? Kill C3 if they do not.

## C6. Weight-shared low-bit self-drafting on unified memory

- 1 Novelty: Kills the mechanism. BitNest drafts from a W4 bit-plane of its own W8 weights. It stores the planes
  separately so the draft reads only the base plane (L249). BS-Spec loads the most significant bits of the weights as
  its draft (L250), and ELMoE-3D does the same in hardware (L251). What remains untested is a 4-bit target with a
  2-bit draft on Apple, against shipped drafters.
- 2 Adjacent work: Narrows. Bit-prefix checkpoints exist in Any-Precision LLM (L253), MatQuant (L254) and Any-Rate (L252).
- 4 Simplicity: Kills on the Air's workloads. n-gram drafting gives 3.12x on repetitive text with a 4-bit Qwen3-4B on
  an M5 (L257). For free text, every drafter lost throughput with a 4-bit Qwen3-4B on Apple (L255, L142). Shipped
  drafters with a good verify kernel reach 2x or more on larger targets (L256, L259).
- 5 Scale: Kills. The effect exists only at batch 1 on a 4B 4-bit target. That is the regime where L255 finds
  speculation does not pay.
- 6 Oracle: Kills (arithmetic below).
- 10 Scoop: BitNest (Oct 2026) and BS-Spec (Oct 2026) are recent. Any remaining space is Apple kernel engineering.

### Oracle arithmetic (MacBook Air M5, Qwen3-4B 4-bit, 1k context, E00)

- Target step T = 17.6 weights matmul + 1.5 attention + 5.1 small kernels = 24.2 ms.
- A draft that reads half the weight bytes, at best: D = 8.8 + 1.5 + 5.1 = 15.4 ms. Attention and small kernels do not
  shrink, so c = D/T = 0.636 and the draft runs at most 1.57x faster than the target.
- I assumed verifying K+1 tokens costs one target step. That is optimistic: stock MLX is flat only up to 4 tokens (L258).
- Tokens per round τ = (1 - α^(K+1)) / (1 - α). Speedup = τ·T / (K·D + T).

| α \ K | 1 | 2 | 3 | 4 | 6 |
|---|---|---|---|---|---|
| 0.70 | 1.04 | 0.96 | 0.87 | 0.78 | 0.63 |
| 0.80 | 1.10 | 1.07 | 1.01 | 0.95 | 0.82 |
| 0.90 | 1.16 | 1.19 | 1.18 | 1.16 | 1.08 |
| 0.95 | 1.19 | 1.26 | 1.28 | 1.28 | 1.25 |
| 1.00 | 1.22 | 1.32 | 1.38 | 1.41 | 1.45 |

If dequantizing the 2-bit planes costs 15 percent more, the α = 1 row falls to 1.18 to 1.36, and α = 0.95 peaks at
1.21. Clearing 1.3x needs per-token acceptance of about 0.97 or higher, with K of 3 or more and free verification.
The ceiling is 1.57x even at α = 1 with infinite K. A 2-bit slice cannot reach that acceptance. BitNest's much
stronger W4 draft against a W8 target averages 0.952 (L249). 2-bit prefixes "degrade sharply" (L252), and Q2_K raises
perplexity by 267 percent (L142). **The oracle does not clear 1.3x.**

Queries run: self-speculative decoding with nested / any-precision / Matryoshka / bit-plane drafts that share weights;
any-precision or MatQuant as a draft; Apple Silicon / MLX self-speculation with a lower-bit draft of Qwen3. I fetched
BitNest (A6000 and Jetson, batch 1, W4/W8 only, no EAGLE/MTP baseline) and the BS-Spec abstract.

Recommended verdict: **KILL**. Someone already built the mechanism (L249, L250), and on the Air the 21 percent of the
step spent in small kernels caps the draft at 1.57x faster than the target, so 1.3x needs acceptance a 2-bit slice
cannot give.

## C9. Sparse-KV verification of MTP drafts as a hierarchy

- 1 Novelty: Narrows. SpecPV (L120) already chains EAGLE-3 drafts, partial-KV verification, and periodic full
  verification. I fetched it: it runs at batch 1 on one GPU and is approximate, not lossless. Dustin verifies draft
  tokens on sparse KV at batch 16 and 32k context, also lossy and without a final full pass (L263). I found no
  lossless MTP, sparse-KV check, full verify hierarchy at batch. SparseSpec's MLSys camera-ready still lists it as
  future work (L260).
- 3 Combination: Narrows. TriForce is this hierarchy with a small model or n-gram at the bottom level (L110). HiSpec
  (L261) and ECHO (L268) build three-level or two-loop verifiers with early-exit middle levels. The constraint that
  appears only at batch is this: SparseSpec holds the GEMM batch near saturation (L260), so the middle level saves
  sparse-attention reads but not FFN FLOPs. SparseSpec also found TriForce's extra level hurt at batch because the
  bottom level accepted few tokens (L118).
- 4 Simplicity: Narrows. The single level is strong and improving: SparseSpec accepts 6.16 of 8 tokens (L118). Vegas
  adds 1.15 to 1.29x (L267), and ASPIRE adds about 27 percent (L119). A windowed MTP drafter alone gives 1.28 to 1.44x
  per step (L264).
- 5 Scale: Narrows. The gain shrinks as batch nears GEMM saturation, and FFN-bound regimes reduce sparse gains (L260).
  The question holds only below saturation at batch 16 to 64.
- 6 Oracle: Open. Hierarchies add at most 1.2x over the best single level in HSD (L262) and 1.28x on average in
  HiSpec (L261). Both of those are at batch 1 or short context. Next action: compose the two levels analytically from
  SparseSpec Table 2 (5.2 ms attention, 8.9 ms GEMM per step on Qwen3-8B) and MTP acceptance on reasoning traces.
- 10 Scoop: medium. The SparseSpec authors named it, and SGLang is joining MTP with hiSparse KV (L266, closed PR), as
  are L265 and L264.

Queries run: hierarchical speculative decoding combining sparse-KV self-speculation with EAGLE/MTP; three-level MTP
then sparse verify then full verify; EAGLE/MTP drafts verified first with sparse attention at batch; SparseSpec plus MTP
implementations. I fetched SpecPV (EAGLE-3 drafter, no batch evaluation, approximate) and Dustin.

Recommended verdict: **NARROW** to MEASURE-FIRST. Smaller question: below GEMM saturation (batch 16 to 64, 32k+
reasoning outputs), does a lossless MTP, PillarAttn, full-verify hierarchy beat SparseSpec alone by 10 percent or more
(heuristic)? Run the analytic composition first and kill C9 if the bound is under 10 percent.
