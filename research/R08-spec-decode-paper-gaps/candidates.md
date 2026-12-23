# R08 candidates

Each card starts from a gap a paper states in its own limitations, future-work or evaluation-setup text. Engine and
production evidence (ledger rows L150 to L180) decides whether the gap still matters at scale. Lenses: L-04, L-05,
L-08, L-10, L-16.

Gaps screened out at the frontier, before cards:

- Drafter on its own GPUs for batched serving (SwiftSpec future work [L19]). MineDraft runs a drafter on an extra GPU
  beside a TP=4 target [L68]; DPara drafts on a separate GPU at batch 1 to 16 [L70]; Saguaro does async speculation
  on a separate H100 [L69]. Closed enough that no card remains.
- Shared drafter endpoints at cluster level (Saguaro future work [L69]). Done earlier by StarSD [L66] and later
  NebulaSD [L71]. Only the fairness remainder becomes C8.
- Re-enabling speculation after load-driven disable needs draft catch-up [L150]; K=0 thrash [L152]. Reduces to R04
  C3' (catch-up oracle 0.4 to 3 percent, lazy catch-up merged) plus engineering bugs.
- Prefix caching collapses DSpark acceptance [L153]. Reduces to R04 C2 (speculative prefix-cache loss, fixed upstream).
- Hybrid-model draft slots compete with recurrent state [L154]. Reduces to R04 C8 (rollback memory) and ReplaySSM
  caches SSM inputs instead of state at batch 256 to 512 [L133].
- Batch-aware length for suffix and n-gram drafters [L166] [L167]. Reduces to the R04 adaptive-length kill.
- Chunked prefill under batch-parallel speculation (MineDraft future work [L68]). Engineering.
- Output distribution under structured output plus speculation [L159]. An open RFC with a fix costing 2 to 5 percent.
- Pipeline-parallel correctness bug [L160]. Engineering.

## C1. Is speculation's high-concurrency loss at long context set by memory, not compute?

- Lens: L-05 caching and memory hierarchy, L-04 scheduling and admission control.
- Existing mechanism: a drafter keeps its own KV or state for every running request. Serving engines size the batch
  from free KV blocks. Nightjar turns speculation off and offloads drafter weights to host memory when KV runs short
  [L26]. The usual explanation for the batch crossover is verification compute [L20] [L172] [L173].
- Problem: a production team reports a block drafter on long agentic prompts gaining 29 percent at 10 users and
  losing 9 percent at 16, with flat acceptance, and says the drafter takes KV headroom and caps users [L178].
- Why now: 100k-token agent contexts and block drafters with their own context KV.
- Existing work: MoESD assumes KV is small next to weights [L18]; StarSD names draft-side memory at scale as open
  [L66]. R04 C1 found EAGLE-3 draft KV about 3 percent of KV for dense targets (scale kill), but not long-context
  block drafters.
- Exact gap: the split of the crossover between lost batch capacity (memory) and verify cost (compute).
- Research question: Can attributing speculation's loss at long context to drafter memory versus verification compute
  predict the crossover concurrency within one batch step, compared with a compute-only latency model [L173], on a
  long-context agent workload? "No" if a compute-only model already predicts the crossover within that margin, or
  drafter memory changes max batch by under 5 percent (heuristic).
- Hypothesis: at 32k+ contexts, drafter KV reduces max batch enough that the crossover moves earlier than the
  compute model predicts.
- Cheapest decisive test: count drafter KV bytes per token for EAGLE-3, DFlash and MTP from model configs, and the
  max batch with and without the drafter at 8k, 32k, 128k, from engine block counts. No timing needed for the bound.
- Biggest novelty threat: Nightjar [L26]; the latency model [L173].
- Scale risk: at TP across GPUs the KV pool grows; the share may stay constant.
- Compute: blocker none for the bound (arithmetic from configs). Local screening: config arithmetic. Ideal: one
  H100/H200 with vLLM, 32k to 128k prompts. Lower-resource: Colab GPU at 8k to 32k with a small model, preserves the
  ratio but not absolute batch. Estimate: bound in hours; timing 5 to 10 GPU-hours. Access: Colab confirmed, larger
  GPU unconfirmed.

## C2. Batch-aware block size for block-diffusion drafters

- Lens: L-04, L-08 speculative execution.
- Existing mechanism: DFlash drafts a whole block in one drafter pass; larger blocks raise verification cost when the
  target is compute-bound, and the authors leave adaptive block size to future work [L12]. DScale keeps 16-slot
  blocks [L22]; AdaFlash scales length by a hand-set load factor [L24]; BlockPilot picks a block size once per
  request after prefill and ignores load [L25].
- Problem: DFlash loses to no speculation above concurrency 8 on an MoE target [L156]; a graph-aware adaptive K for
  DFlash (K in 0, 1, 3, 7, 15) still loses at concurrency 32 [L155].
- Why now: block drafters are the newest and fastest drafter class (ICML 2026).
- Existing work: see above, plus the R04 kill of context- and request-aware K (SmartSpec and open RFCs).
- Exact gap: whether block size, unlike K for an autoregressive drafter, needs anything beyond the shipped
  cost-model policy.
- Research question: Can a load-aware block-size policy raise throughput at concurrency 8 to 32 over the shipped
  graph-aware adaptive K [L155] for DFlash, on a public target, without changing output? "No" if an oracle per-step
  block size gains under 5 percent (heuristic) over the shipped policy.
- Hypothesis: there is a band where small blocks still pay.
- Cheapest decisive test: per-step oracle over block sizes from logged acceptance and measured verify times.
- Biggest novelty threat: [L155] itself and the R04 adaptive-length kill.
- Scale risk: at high batch the oracle may pick block 0 everywhere.
- Compute: one H100-class GPU for verify timing; Colab possible for 4B targets. vllm-metal supports dflash
  (constraints.md), so local acceptance logging is possible. Access: Colab confirmed.

## C3. Verification cost of MoE speculation under expert parallelism at batch above 1

- Lens: L-16 hardware-aware placement, L-10 load balancing and elasticity.
- Existing mechanism: draft tokens activate extra experts. MoESD argues analytically that at large expert
  parallelism the small-batch inefficiency "may vanish" [L61]. MoE-Spec, AcceptMoE and Cascade measure batch 1 on one
  GPU and say batch changes the tradeoff [L63] [L64] [L17]. Meta's Maverick speedup falls with batch [L15].
- Problem: nobody measured how verify tokens change all-to-all volume and expert load imbalance under EP at batch.
  SGLang ran MTP with EP on 128 H200 at draft 2 without a cost breakdown [L73].
- Why now: wide-EP MoE serving with MTP is the production default for DeepSeek-class models [L170] [L171].
- Existing work: R06 C7p killed "speculation under EP" because nothing measurable on available hardware isolates EP
  degree.
- Exact gap: the marginal EP communication and imbalance cost per verify token at batch.
- Research question: Does the per-token cost of verify tokens under EP at batch 64 to 256 differ from a dense-model
  verify cost model by more than 10 percent (heuristic), on DeepSeek-class MoE with MTP?
- Hypothesis: imbalance from correlated draft tokens raises cost above the dense model.
- Cheapest decisive test: offline expert-routing traces with and without draft tokens, counting per-rank load.
- Biggest novelty threat: MoESD [L61], XShare [L72].
- Scale risk: this is only a scale question.
- Compute: blocker: multi-GPU EP (8+ GPUs). Routing-trace screening is possible on one GPU for a small MoE. Ideal:
  8xH100 node with DeepEP. Access: unconfirmed.

## C4. Does a KV cache computed under another LoRA adapter draft well?

- Lens: L-05, L-08.
- Existing mechanism: Callo serves a cache-miss request by drafting from its invalidated KV while the correct prefill
  runs, then verifying, in disaggregated vLLM [L65]. The authors say "Whether a cache computed before an adapter switch
  also drafts well remains open" [L65]. Direct cross-adapter KV reuse cuts warm TTFT about 16 times at 8k but costs
  quality [L76].
- Problem: multi-LoRA serving recomputes the shared prompt prefix per adapter, because KV depends on the adapter.
- Why now: Callo is from November 2026; multi-adapter agent serving is common.
- Existing work: [L76] measures the quality loss of reuse without verification. R05 C6 killed one unadapted drafter for
  multi-LoRA; this card drafts from the cache, not from a separate model.
- Exact gap: acceptance and time saved when another adapter's KV (or the base model's) drafts for adapter B.
- Research question: Can drafting from KV computed under adapter A, verified by adapter B, cut time to the first k
  correct tokens by 20 percent (heuristic) for a cache-missing adapter-B request, compared with recomputing the prefix
  and with a plain EAGLE drafter, while keeping output identical?
- Hypothesis: adapters change few layers' KV a little, so acceptance stays high.
- Cheapest decisive test: offline, teacher-forced greedy acceptance of adapter-B outputs when attention uses adapter-A
  KV, on public LoRA adapters of a small model. Runs on the Mac.
- Biggest novelty threat: [L65], [L76], and multi-LoRA KV-sharing work not yet searched.
- Scale risk: depends on how often a prefix is cached under another adapter but not the target one.
- Compute: blocker none for acceptance. Local screening: MLX or HF on Qwen3 0.6B to 4B with public LoRA adapters.
  Ideal: one GPU with vLLM multi-LoRA and Callo-style overlap. Access: Colab confirmed.

## C5. Speculative reasoning under many concurrent requests on one GPU

- Lens: L-04, L-05.
- Existing mechanism: SpecReason has a small model write reasoning steps that the base model scores and accepts or
  rewrites. Both share one GPU with statically split KV and take turns; the authors plan pipelining as future work
  [L113]. HeteroReason pipelines by moving the drafter to an FPGA [L117]. FASER overlaps draft and verify for
  token-level speculation [L139].
- Problem: step-level speculation is evaluated for one request at a time; with many requests, the base model is busy
  anyway, and the static KV split wastes memory.
- Why now: reasoning traffic dominates new serving load.
- Existing work: [L113] [L117] [L139].
- Exact gap: whether step-level speculation still pays at batch 8 to 64 on one GPU, and what KV split it needs.
- Research question: Can step-level speculative reasoning with a shared, dynamic KV pool keep at least 1.2 times
  goodput (heuristic) over plain base-model serving at batch 16 to 64, at matched accuracy?
- Hypothesis: gains shrink with batch, but a dynamic KV split recovers part of them.
- Cheapest decisive test: replay SpecReason acceptance traces through a batch step-time model.
- Biggest novelty threat: serving papers on speculative reasoning not yet searched.
- Scale risk: high; the main question is scale.
- Compute: one GPU fits a 1.5B plus 7B to 14B pair. Local screening with 0.6B plus 4B on the Mac. Access: Colab.

## C6. Weight-shared low-bit self-drafting on unified memory

- Lens: L-16.
- Existing mechanism: QSpec drafts with a low-precision activation path of the same weights; the authors name edge
  low-precision kernels as future work [L108]. ML-SpecQD names serving integration with continuous batching [L140].
  A llama.cpp study finds lower-bit self-drafts slow Qwen3.5-4B on Apple Silicon when the speed ratio is under 2.5
  times [L142].
- Problem: on the Air, the weights matmul is 17.6 of about 24 ms per step (E00); a draft that reads half the bits of
  the same weights would cut that without extra memory.
- Why now: Apple M5 and vllm-metal; nested (Matryoshka-style) quantization.
- Exact gap: a draft that reads a bit-slice of the target's own weights on unified memory.
- Research question: Can a draft that reads only the high 2 bits of the target's 4-bit weights beat the strongest
  shipped drafter (MTP or DFlash or n-gram) on TPOT at batch 1 to 4 on an M5, with identical greedy output?
- Hypothesis: half the weight bytes plus high acceptance beats 1.3 times.
- Cheapest decisive test: arithmetic from E00 plus measured acceptance of a 2-bit slice.
- Biggest novelty threat: [L108] [L142].
- Scale risk: on datacenter GPUs at batch, weight reads are amortized.
- Compute: local, runs now.

## C7. Predicting the speculation crossover across GPUs from microbenchmarks

- Lens: L-16, L-04.
- Existing mechanism: the same 27B target with DFlash K=7 gives 1.5 times at 32 users on an RTX PRO 6000, 0.62 times
  on an L40S and about 1.76 times on GB10 [L179]. A Little's-law latency model explains erosion with load on vLLM
  [L173]. Speedup falls from 1.73 to 1.21 from batch 1 to 128 [L172].
- Problem: operators turn speculation on per GPU by trial.
- Exact gap: whether a model fit on one GPU, plus that GPU's bandwidth and FLOP numbers, predicts the crossover on
  another.
- Research question: Can a roofline-parameterized latency model fit on one GPU predict the crossover concurrency on a
  second GPU within one batch step, compared with refitting [L173]?
- Hypothesis: crossover tracks the FLOP-to-bandwidth ratio.
- Cheapest decisive test: two Colab GPU types, one model, sweep concurrency.
- Biggest novelty threat: [L173], SmartSpec-style goodput models.
- Scale risk: low.
- Compute: two GPU types on Colab (T4, L4, A100 availability varies).

## C8. Fairness when one drafter serves many targets

- Lens: L-04, L-10.
- Existing mechanism: StarSD shares one drafter across many targets and says that without fairness constraints
  "some targets may experience worse tail latency under contention" [L66]. NebulaSD pools drafters and targets and
  omits contention from its model [L71]. AdaServe handles per-request SLOs with a co-located drafter [L52].
- Exact gap: the size of the tail harm and whether per-target scheduling removes it.
- Research question: Under contention, does a shared drafter raise p99 TPOT of low-acceptance targets by more than 20
  percent (heuristic) over a dedicated drafter, and does weighted drafter scheduling remove it at equal throughput?
- Hypothesis: FIFO drafter queues favour fast-accepting targets.
- Cheapest decisive test: discrete-event simulation from StarSD-style per-target acceptance and draft times.
- Biggest novelty threat: [L66] [L71], drafter-scheduling papers not yet searched.
- Scale risk: needs several targets; small targets can share one GPU.
- Compute: simulation local; validation 2 to 4 GPUs.

## C9. Sparse-KV verification of MTP drafts as a hierarchy

- Lens: L-05, L-08.
- Existing mechanism: SparseSpec self-drafts with sparse attention for long reasoning and names combining it with EAGLE-3
  or MTP into a TriForce-style hierarchy as future work [L118]. MagicDec leaves distributed and offloading settings
  open [L111].
- Exact gap: whether the hierarchy adds anything over either level alone at batch.
- Research question: Does a two-level hierarchy (MTP drafts, sparse-KV self-check, full verify) raise throughput by
  10 percent (heuristic) over the better single level at batch 16 to 64 with 32k+ contexts?
- Cheapest decisive test: analytic composition from each level's measured acceptance and cost.
- Biggest novelty threat: TriForce-style hierarchies; combination attack.
- Compute: one large-memory GPU for 32k+ at batch.

## C10. Why verification is expensive on hybrid linear-attention targets

- Lens: L-08, L-16.
- Existing mechanism: on Qwen3.5-4B (hybrid GDN) at concurrency 32, DFlash loses to no speculation even with adaptive
  K, and the PR isolates "the hybrid-GDN/FP8 target verification path" [L155]. MTP on hybrid GDN 27B-class models is
  2 to 3 times slower at batch 8 [L154]. ReplaySSM fixes rollback cost [L133].
- Problem: speculation papers measure dense-attention targets; verify cost per extra token on recurrent layers may
  not be near-free.
- Exact gap: the per-token verify cost of GDN layers relative to attention layers at batch.
- Research question: Does the marginal cost of a verify token on hybrid GDN targets exceed that on a dense target of
  the same size by more than 1.5 times (heuristic) at batch 8 to 32, and is that cost in the recurrent kernel?
- Cheapest decisive test: microbenchmark verify width 1 to 16 at batch 1 to 32 on Qwen3.5-4B vs Qwen3-4B.
- Biggest novelty threat: kernel PRs in vLLM/SGLang/FLA.
- Compute: one GPU; Colab.

## Pass 1

Threat searches ran in three parallel subagents (same model as the author), one per card group. Full attack tables,
queries and the C6 arithmetic are in frontier/p1-load.md, frontier/p1-hw.md and frontier/p1-mech.md. I reopened five
rows a subagent had read only from search-result text: L204 to L207 are confirmed and requoted where needed; L220
could not be confirmed and is marked unverified and uncited. Outcomes per attack, condensed:

### C1 pass 1: KILL

- Novelty, Kills: Adaptive DHiSparse already splits the long-context crossover into admitted sessions times TPOT
  ratio [L211]. H-Spec publishes DFlash drafter KV per token, +14 percent on dense targets and +37 to +80 percent on
  hybrids [L208]. MTP draft KV is 7.7 to 11 percent at 1M tokens [L209].
- Simplicity and Oracle, Kills: removing drafter KV entirely gains 5 to 17 percent peak throughput, already measured
  [L208]. On vLLM hybrids the big loss is a KV-pool accounting bug with a proof-of-concept fix [L212].
- Scoop: three 2026 papers and an open RFC [L200] [L208] [L211] [L212].

### C2 pass 1: KILL

- Novelty and Simplicity, Kills: D-Cut picks DFlash verify depth per batch from a profiled cost table [L202] [L203];
  RecGuide picks block size by load [L201]. Engine PRs ship per-request verify length for DFlash from a cost table and
  draft confidence [L204] [L205] [L206] [L207]. A block drafter drafts the whole block in one pass, so cutting the
  verified prefix captures the verify-side gain of a smaller block. Reduces to the R04 adaptive-length kill.

### C3 pass 1: NARROW to C3'

- Novelty, Survives narrowly: no source measures per-rank load or all-to-all cost of verify tokens under EP. The one
  SD-plus-EP cost model assumes regular all-to-all [L242].
- Simplicity, Open and leaning null: draft tokens of one request route to the same experts, cutting unique experts by
  21 to 34 percent [L240] [L72]. In memory-bound decode, cost follows activated experts [L243]. The card's
  hypothesis pointed the wrong way.
- Adjacent, Narrows: per-rank load analysis from routing traces exists without SD [L244]; engines record EPLB load
  with MTP [L248].
- Changed since R06 C7p: a one-GPU routing-trace screen is now possible and correlated routing gives a mechanism to
  test. The decisive EP measurement is still compute-blocked.

### C4 pass 1: NARROW to C4'

- Novelty, Survives: no opened source drafts on another adapter's KV and verifies under the target adapter. Callo
  states this case open [L65]; aLoRA, DroidSpeak and cross-adapter reuse reuse KV without verification [L280] [L282]
  [L76].
- Adjacent, Narrows: drafting on approximate KV and verifying on exact KV is Callo's and VeriCache's mechanism [L65]
  [L283]. Only the acceptance of adapter-mismatched KV is new.
- Simplicity, Narrows: aLoRA removes the miss for adapters that can be retrained [L280] [L281]; drafters trained on a
  base model transfer to fine-tuned targets [L285]. Already-trained standard LoRA remains.
- Combination, Narrows: an adapter perturbs every position and layer, unlike a local edit; KV patching suggests
  fine-tuned behaviour rides on template KV [L284], so acceptance may fall short of Callo's rate.
- Relevance, Survives: engines key prefix blocks by adapter, and vLLM leaves an old adapter's KV resident after a
  same-name reload [L286] [L287] [L288] [L289].
- Scale and Oracle, Open: the gain needs decode capacity while B prefills; Callo's end-to-end gain is 1.05 to 1.19
  times [L65].
- Scoop, Open, high risk: the Callo authors posed the question in November 2026.

### C5 pass 1: NARROW to C5'

- Adjacent, Kills the dynamic KV split part: elastic KV between colocated models exists [L291] [L292] [L293].
- Novelty, Narrows: SpecScale already serves speculative step-level search at 16 to 128 concurrent requests, and its
  naive speculation loses past 8 [L290].
- Simplicity, Narrows: at matched accuracy SpecReason averages about 0.96 times [L295]; aggressive thresholds give
  1.72 times but cut accuracy [L295]. The base mechanism should be confidence-gated step speculation, compared with
  token-level SD.
- Scale and Oracle, Open.

### C6 pass 1: KILL

- Novelty, Kills: BitNest drafts from one bit-plane of the target's own weights [L249]; BS-Spec loads the most
  significant bits as its draft [L250].
- Oracle, Kills: from E00, a draft reading half the weight bytes still takes about 15.4 of 24.2 ms because attention
  and small kernels do not shrink, so it is at most 1.57 times faster than the target. Even with free verification,
  1.3 times needs per-token acceptance near 0.97 with draft length 3 or more; a 2-bit prefix degrades sharply [L252]
  [L142].

### C7 pass 1: KILL

- Novelty, Kills: SpecSearch derives the critical batch from each GPU's compute-to-bandwidth ratio and picks DFlash
  settings on a GPU it was not calibrated on [L200]. Oracle, Kills: a perfect cross-GPU prediction saves only a short
  profiling run that D-Cut-style policies already do [L203] [L204].

### C8 pass 1: KILL

- Adjacent, Kills: per-tenant fair queueing and SLO ordering are standard serving components [L297] [L298] [L301].
- Simplicity, Narrows: StarSD's admission cap and SPECTRE's every-K-steps rule exist [L66] [L296].
- Relevance, Kills: shared drafters across targets appear only in research prototypes [L66] [L71] [L296].

### C9 pass 1: NARROW to C9'

- Novelty, Narrows: SpecPV chains drafts, partial-KV checks and full verification, at batch 1 and lossy [L120];
  Dustin verifies on sparse KV at batch 16, lossy [L263]. SparseSpec's camera-ready still lists the lossless MTP
  hierarchy as future work [L260].
- Combination, Narrows: TriForce, HiSpec and ECHO are hierarchies [L110] [L261] [L268]. The batch-only constraint:
  near GEMM saturation the middle level saves attention reads but not FFN work [L260].
- Oracle, Open: hierarchies add at most 1.2 to 1.28 times over the best single level at batch 1 [L262] [L261].
- Scoop, medium: SGLang work joining MTP with sparse KV [L266].

### C10 pass 1: KILL

- Novelty, Kills: HybridSpec measured verify time growing 71 percent from length 4 to 16 on a GDN-MoE target against
  4 to 6 percent on dense Qwen3-4B, located in GDN and MoE layers [L132]. An SGLang kernel PR benchmarks the GDN verify
  kernel at batch 1 to 64 [L215]; Twig measures serial GDN verify [L214].
- Simplicity, Kills: chunkwise verify kernels give 1.54 to 4.04 times [L132] and more [L214]. The remainder is
  kernel engineering.

## Narrowed cards for pass 2

### C3'. Do a request's correlated verify tokens skew per-rank expert load under EP?

- Lens: L-16, L-10. Existing mechanism: EPLB places experts from observed load [L244] [L248]; verify tokens of one
  request route to overlapping experts [L240].
- Research question: From DeepSeek-class MTP routing traces placed with EPLB (EP8 to EP64, batch 64 to 256 per
  rank), do a request's K+1 verify tokens raise per-rank max/mean token load by more than 10 percent (heuristic) over
  K+1 independent tokens? "No" if the skew is under 10 percent at every EP degree.
- Hypothesis: at large batch every expert is active, so token skew, not activated-expert count, sets the straggler.
- Cheapest decisive test: one-GPU routing traces of a small public MoE with MTP or a draft, replayed onto EPLB
  placements offline.
- Biggest novelty threat: [L240] [L242] [L244]. Scale risk: the question is only about scale.
- Compute: readiness blocked on compute for the decisive test. Local screening: routing traces of a small MoE on one
  GPU (Colab). Ideal: 8xH100 with DeepEP, DeepSeek-V3-class model. Lower-resource: offline replay; cannot show step
  time. Estimate: screen 5 to 10 GPU-hours. Access: multi-GPU unconfirmed.

### C4'. How well does KV from another adapter draft for a LoRA target?

- Lens: L-05, L-08. Existing mechanism: Callo drafts on invalidated KV with the target model while exact re-prefill
  streams, then verifies [L65]; the authors leave the adapter-switch case open [L65].
- Research question: For already-trained standard LoRA adapters, can the target adapter B drafting on KV computed
  under adapter A, the base model, or an older version of B reach greedy full-window acceptance within 10 points of
  Callo's context-edit rate, and cut time to first k verified tokens by 20 percent (heuristic) over full re-prefill
  and over an EAGLE-3 drafter, with identical output? "No" if acceptance falls more than 10 points below Callo's rate
  or the time saving is under 20 percent at 4k to 16k prefixes.
- Hypothesis: LoRA perturbs KV little at most layers, so acceptance stays near Callo's.
- Cheapest decisive test: offline teacher-forced greedy acceptance on public adapters of one base model, three
  pairings (A to B, base to B, old B to new B). Runs on the Mac.
- Biggest novelty threat: Callo [L65], VeriCache [L283], aLoRA [L280].
- Scale risk: needs spare decode capacity during B's prefill.
- Compute: runnable now for the acceptance screen (MLX or HF, Qwen3 0.6B to 4B, public LoRA adapters). Ideal: one
  GPU with vLLM multi-LoRA and Callo's overlap. Lower-resource: acceptance only; cannot show TTFT. Estimate: screen
  under a day locally. Access: Colab confirmed.

### C5'. Does confidence-gated step-level speculation still beat token-level SD at batch?

- Lens: L-04, L-05. Existing mechanism: step speculation has a small model write reasoning steps that the base model
  accepts or rewrites [L113]; confidence gating keeps accuracy [L295]; SpecScale serves step-level search at batch
  [L290].
- Research question: At matched accuracy, does confidence-gated step-level speculation give at least 1.2 times
  (heuristic) the goodput of token-level SD (EAGLE-3 or MTP) at batch 16 to 64 on one GPU? "No" if its goodput gain
  falls below 1.2 times token-level SD at batch 16.
- Hypothesis: step drafting removes base-model decode tokens instead of adding verify work, so it erodes more slowly
  with batch.
- Cheapest decisive test: replay public step-acceptance traces through a measured batch step-time model.
- Biggest novelty threat: [L290] [L295]. Scale risk: high.
- Compute: one GPU fits a 1.5B plus 7B to 14B pair; local screening with 0.6B plus 4B on the Mac. Access: Colab.

### C9'. Below GEMM saturation, does an MTP plus sparse-KV hierarchy beat SparseSpec alone?

- Lens: L-05, L-08. Existing mechanism: SparseSpec self-drafts with sparse attention and holds the GEMM batch near
  saturation [L118] [L260].
- Research question: At batch 16 to 64 with 32k+ reasoning outputs, does a lossless MTP, sparse-KV check, full
  verify hierarchy raise throughput by 10 percent (heuristic) over SparseSpec alone? "No" if the analytic bound is
  under 10 percent.
- Cheapest decisive test: compose the levels from SparseSpec's per-step attention and GEMM times and MTP acceptance.
- Biggest novelty threat: [L120] [L261] [L263]. Scale risk: the gain shrinks with batch.
- Compute: analytic bound runs now; validation needs one 80 GB GPU. Access: unconfirmed.

## Pass 2

Panel: claude-fable-5-1 and claude-opus-5-5 (medium). gpt-6.1-sol could not start its tool host and returned nothing;
grok-4.7 is unavailable (provider disabled). Both reviewers are Anthropic models, so this pass lacks cross-family
independence. Condensed reviews: pass2/fable.md, pass2/opus.md. Both reviewers ranked the four identically:
C9' > C4' > C5' > C3'. I reopened every source a verdict below rests on (L320 to L331).

### C3' pass 2: KILL

- Raised by both (strongest signal): per-step balancers already absorb per-step residue whatever its cause [L320]
  [L321]; the deployed decode imbalance at EP64 with EPLB is 1.090 slowest-rank over mean [L322], so the
  correlation term alone cannot clear the card's 10 percent bar. Engine MTP-plus-EPLB problems are accept-rate bugs,
  not skew [L323].
- Fable: clustered-sampling arithmetic gives 0.7 to 3 points of max/mean across the card's EP and batch range.
- Opus: whether MTP was on during the 1.090 measurement is not stated [L322]; that caveat does not rescue the card,
  because the arithmetic and the balancers stand without it.
- Decision: KILL on Simplicity and Oracle. Compute blocker recorded, not the reason.

### C4' pass 2: MEASURE-FIRST, low gap confidence, narrowed to C4''

- Raised by both: lossy or exact cross-adapter KV sharing already removes the re-prefill for multi-LoRA agents.
  LRAgent finds cross-adapter KV differences dominated by adapter outputs with base activations highly similar
  [L324]; PReCache names the exact cross-adapter error and shares base KV training-free [L325]; ForkKV serves it
  copy-on-write [L326]; CacheReforge measures and repairs stale-adapter drift [L327]; LiveLoRA migrates KV exactly for
  structured adapters [L328]. The lossless draft-and-verify path only matters where these lose quality.
- Raised by both: the gain is bounded by one prefix prefill per switch and Callo's own end-to-end gain is 1.05 to 1.19
  times [L65]; scoop risk is high.
- Opus: the EAGLE-3 TTFT baseline in the card is wrong, because EAGLE-3 needs target hidden states and cannot draft
  before re-prefill finishes. Accepted; removed from the question.
- Survives Novelty: neither reviewer found drafting on another adapter's KV verified under the target adapter.
- C4'' (revised question): For standard LoRA adapters, how does greedy full-window acceptance of adapter-B drafting on
  mismatched KV fall with adapter distance (base to B, A to B, B version gap 1 to 32), and does it stay high on pairs
  where training-free lossy sharing (PReCache or LRAgent-style base sharing) loses more than 3 accuracy points? "No"
  if acceptance on those pairs is under half of the exact-KV ceiling (heuristic), because then the lossless path loses
  to lossy sharing everywhere it matters.

### C5' pass 2: KILL

- Raised by both: step-level and token-level speculation compose rather than compete [L329], so the card compares
  the wrong pair. The fair baseline is token SD plus step speculation, which turns the card into tuning existing work.
- Fable: accepted draft steps must still be prefilled by the target, so at batch the bound is about 1.47 times, which
  token-level EAGLE-3 already matches on reasoning models [L172].
- Opus: the token-SD baseline swings by about 1.37 times between engines, more than the card's 1.2 times margin, and
  matched accuracy needs many seeds.
- Decision: KILL on Combination and Simplicity.

### C9' pass 2: MEASURE-FIRST, medium gap confidence, narrowed to C9''

- No rejection on merit from either reviewer. Neither found a lossless MTP, sparse-KV check, full-verify system
  measured at batch. SpecPV and Dustin are lossy [L120] [L263]; HiSpec's batched three-level verifier uses an
  early-exit middle level, not sparse KV [L261].
- Raised by both: the single-level bar is ASPIRE, about 27 percent over the strongest prior self-speculative
  baselines [L119], not SparseSpec as published. Accepted.
- Raised by both: ownership. The SparseSpec authors wrote this exact design into their discussion [L331] [L260], and
  SGLang tried MTP over its sparse KV (closed PR) [L266]. Scoop risk high.
- Opus: the MTP level is about one token deep (MiMo-7B accepts 0.88 at depth 1 and 0.18 at depth 2) [L330]. A
  maintainer called MTP over hiSparse negligible at high concurrency (Opus's reading of [L266]; I could not see that
  comment in my fetch, so it is not used as evidence).
- Fable: the new coupling is that the MTP head would read hidden states from the sparse-attention pass, not the full
  pass. Whether its acceptance survives that is cheap to measure and decides the oracle. Fable's composition from
  SparseSpec's Qwen3-8B numbers: 1.25, 1.46 and 1.63 times over SparseSpec at 1.5, 2.0 and 2.5 tokens accepted per
  sparse pass (batch 16, 32k), and about 28 percent worse near GEMM saturation. With a one-deep MTP level (about 1.9
  tokens per pass) and ASPIRE's 27 percent, the margin over ASPIRE is near the 10 percent line. That is why the
  kill-test is worth running.
- C9'' (revised question): At batch 8 to 32 with 32k-token reasoning outputs and no host offload, does a lossless
  hierarchy (MTP drafts, PillarAttn-style sparse check, full verify) raise decode throughput by at least 10 percent
  (heuristic) over ASPIRE and over EAGLE-3 alone, at identical output? "No" if MTP acceptance conditioned on
  sparse-pass hidden states falls below 1.5 tokens per sparse pass, or the analytic composition is under 10 percent
  over ASPIRE.

## Final table

| Card | Surviving question | Answered already | Strongest threat | Missing evidence | Next step | Status | Gap confidence | Resource readiness |
|---|---|---|---|---|---|---|---|---|
| C9'' | MTP plus sparse-KV plus full-verify hierarchy vs ASPIRE at batch 8-32, 32k | Single levels (SparseSpec, ASPIRE); lossy hierarchies at batch 1 | SparseSpec authors [L331]; ASPIRE [L119] | MTP acceptance on sparse-pass states; composition vs ASPIRE | Acceptance screen, then analytic bound | MEASURE-FIRST | medium | Screen runnable on Colab; decisive test blocked on an 80 GB GPU |
| C4'' | Acceptance of adapter-B drafting on mismatched KV by adapter distance | Lossy and exact cross-adapter sharing [L324] [L325] [L327] [L328]; Callo mechanism [L65] | Callo authors; PReCache | Acceptance on pairs where lossy sharing fails | Teacher-forced acceptance table on public adapters | MEASURE-FIRST | low | Runnable now on the Air |
| C3' | Verify-token skew under EP | Per-step balancers [L320] [L321] | Production moe_lb [L322] | none needed | none | KILL | n/a | was blocked on 8+ GPUs |
| C5' | Step-level vs token-level at batch | Composition [L329] | Lookahead Reasoning | none needed | none | KILL | n/a | n/a |
