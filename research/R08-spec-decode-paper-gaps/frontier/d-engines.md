# R08 frontier slice d: engines, engineering posts, measurement studies

Opened 2026-12-02. 31 sources (L150 to L180), ledger in `d-engines.tsv`. Engine issues are single-user reports unless a maintainer comments; treat them as existence proofs, not rates.

| Source | What it shows at scale | Paper-style limitation it confirms or closes | Lens |
|---|---|---|---|
| [L150] vLLM #25112 | V1 had no working batch-size auto-disable; maintainer: re-enabling spec needs a draft catch-up prefill, "non-trivial" | "adaptive on/off under load" -> confirmed open (state catch-up) | L-04 |
| [L151] vLLM #65312 | GLM-5.3, 8xH20 TP8, batch 256: static MTP k=5 107 tok/s vs 1943 with spec off above batch 8 | "batch 1 only" -> confirmed: spec loses at high batch on compute-bound GPUs | L-04, L-16 |
| [L152] vLLM #49548 | Per-batch-size K table thrashes when prefills inflate batch count; drops to PIECEWISE graphs; drafter still runs at K=0; ends below no-spec | "switching cost of adaptive K ignored" -> confirmed | L-04, L-08 |
| [L153] vLLM #49369 | DSpark halves throughput at batch ~200 (B300) and 5.4x loss at conc256 (8xH20) with healthy acceptance; prefix caching forced off; "In production we keep DSpark off" | "acceptance = speedup" -> killed at high batch; "spec x prefix cache" -> confirmed open | L-04, L-05 |
| [L154] vLLM #55533 | Hybrid GDN + MTP: draft slots share the mamba state budget, scheduler runs 3 of 8 sequences, MTP 2-3x slower | "dense attention only" -> confirmed: hybrid-model memory accounting untested | L-05 |
| [L155] vLLM PR #52559 | DFlash K15 on H200: 0.66x of no-spec at conc 32; cost-model adaptive K does not recover it; verify kernel is the cost | "adaptive K solves load" -> partly killed | L-04, L-08 |
| [L156] vLLM #42505 | DFlash slower than no-spec above concurrency 8 and below paper speedup at batch 1 | "single-GPU batch-1 eval" -> confirmed | L-04 |
| [L157] vLLM RFC #48202 | Adaptive K is batch-uniform; per-request K needs a new contract across proposer, runner, scheduler, async path | "per-request K in batched serving" -> confirmed open | L-04, L-08 |
| [L158] vLLM PR #29821 | Spec + async scheduling + structured output merged; 1.62x at concurrency 10 | "no structured output / no CPU overlap" -> closed | L-04 |
| [L159] vLLM RFC #62818 | Grammar trimming of drafts changes the output distribution; fix costs 2-5% at conc 96 | "lossless under constraints" -> confirmed open | L-08 |
| [L160] vLLM #52071 | Spec under PP gives wrong tokens unless async scheduler bookkeeping is on | "no pipeline parallel" -> confirmed fragile | L-16, L-10 |
| [L161] vLLM PR #19970 | Mid-2025 async scheduling excluded spec, structured output, PP | history; closed by L158 | L-04 |
| [L162] SGLang #4616 | Maintainer guidance: spec good below concurrency 32, "degrades quickly" above; then incompatible with DP attention | "batch>1 untested" -> confirmed | L-04 |
| [L163] SGLang PR #6081 | MTP + DP attention works; CUDA graphs first cut acceptance; speed depends on DP balance | "no DP / EP" -> closed functionally, perf open | L-10, L-16 |
| [L164] SGLang #16274 | DP attention cut EAGLE accept length 2.35 -> 1.48 on GB300 | "acceptance is model-only" -> killed: parallel config moves it | L-10 |
| [L165] SGLang #30296 | GLM-5.2 spec crashes with sparse (DSA) attention when attention TP >1 | "no TP / sparse attention" -> confirmed | L-16 |
| [L166] ArcticInference #185 | Suffix decoding loses above concurrency 20; maintainer names batch-aware K as future work | "batch>1 untested" -> confirmed | L-04 |
| [L167] Snowflake SuffixDecoding blog | CPU drafter cost lost to n-gram at conc 64; fixed to ~10% overhead; parallel and async tree updates left as future work | "drafter overhead ignored" -> confirmed, partly closed | L-05, L-04 |
| [L168] TRT-LLM MTP blog | Headline 2.16x MTP on 8xB200 is batch 1 | engine marketing also batch 1 -> confirms the gap is common | L-08 |
| [L169] TRT-LLM disagg blog | DeepSeek-R1 GB200 PD disaggregation with MTP: disagg speedup 1.6-2.5x; "MTP provides a larger speedup at higher concurrencies" | "no PD disaggregation" -> closed | L-10, L-16 |
| [L170] LMSYS MTP blog | MTP + EP + PD on 128 H200, 128 req/rank: +14.2% with draft 2; advises short drafts near capacity | "no large EP" -> closed (small gain) | L-04, L-10 |
| [L171] LMSYS GB300 long-context | 128K/8K: max TPS/GPU 226.2 no-MTP vs 224.2 MTP on GB300; MTP buys per-user speed | "long context untested" -> MTP neutral on peak throughput | L-05, L-16 |
| [L172] Liu et al., Performance or Illusion? | vLLM study: EAGLE 1.73x -> 1.21x from batch 1 to 128; erosion larger at 70B TP4; verify dominates | "batch 1, prototype engines" -> confirmed and quantified | L-04, L-08 |
| [L173] Kong et al., latency model | Spec cuts fixed cost, raises load cost; batch-1-optimal K is wrong under load | "K tuned at batch 1" -> confirmed | L-04 |
| [L174] Agrawal et al., evaluating inference systems | Spec 1.3x better median TPOT but 1.16x worse P99 | "mean-only metrics" -> confirmed | L-04 |
| [L175] Meta, Llama at scale | EAGLE 1.4-2.0x at large batch in Meta production | "spec useless at high batch" -> closed with engineering | L-08, L-16 |
| [L176] AVELIN production trace | 29 h live agentic traffic, H200 MoE, MTP3: 66% acceptance, 56-76% across 10 s windows, flat with load up to 13 | "acceptance on benchmarks only" -> closed for one server; drift confirmed | L-08 |
| [L177] GreyLabs | Sparse MoE H100, 75-128 in flight, JSON, near-greedy: +60-87% throughput | "spec hurts at high batch" -> killed for sparse MoE + predictable output | L-04, L-16 |
| [L178] PrimaLabs | Block drafter K7 on MoE B200, 100k+ prompts: 1.29x at conc 10, 0.91x at conc 16; drafter eats KV headroom | "drafter memory cost ignored" -> confirmed | L-04, L-05 |
| [L179] Rangel | Same 27B+DFlash: at 32 users 1.5x (RTX PRO 6000), 0.62x (L40S), ~1.76x (GB10) | "one GPU type" -> confirmed: crossover depends on hardware | L-16 |
| [L180] PayPal EAGLE3 study | Acceptance flat across concurrency 1-32; gamma=5 helps only at conc <=4 | acceptance vs batch -> closed (flat); K vs batch confirmed | L-04 |

## Open problems engines admit

1. Turning speculation off and back on under load without losing draft state: catch-up prefill or mixed batches is "non-trivial" [L150]; the shipped K table thrashes and still runs the drafter at K=0 [L152].
2. Per-request draft length inside one batch has no contract across proposer, scheduler, async path [L157]; batch-uniform adaptive K still loses at conc 32 [L155].
3. Speculation vs memory: prefix caching collapses acceptance [L153], hybrid-model state budget starves the batch [L154], drafter KV cost caps users [L178].
4. Lossless guarantee under structured output is broken by draft trimming [L159].
5. Speculation x parallelism stays fragile: PP correctness [L160], sparse attention + attention TP crash [L165], DP attention moves acceptance [L164].
6. Batch-aware speculation length for model-free drafters and parallel/async suffix-tree updates are named future work [L166, L167].

## Queries run

- Exa: "vLLM GitHub issue speculative decoding slower at high batch size throughput degradation"
- Exa: "SGLang issue EAGLE speculative decoding data parallel attention DP MTP DeepSeek large batch"
- Exa: "engineering blog speculative decoding in production at scale acceptance rate real traffic results"
- Exa: "vLLM speculative decoding async scheduling structured output support issue RFC"
- Exa: "Snowflake Arctic Inference suffix decoding production speculative decoding blog"
- Exa: "TensorRT-LLM speculative decoding MTP DeepSeek-R1 throughput large batch disaggregated serving blog"
- Exa: "measurement study speculative decoding under realistic serving load throughput batch size negative result arXiv"
- Exa: "LMSYS SGLang blog speculative decoding large scale expert parallelism MTP deployment GB200 throughput"
- Every cited page then opened with Exa web_fetch. `gh` CLI was not installed, so GitHub pages were read through the fetcher.
