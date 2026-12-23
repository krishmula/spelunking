# R08 frontier slice A: drafter-method papers

Pages opened 2026-12-02. Ledger rows: `a-drafters.tsv` (L1 to L26). Quotes there are verbatim from the opened page.
Dropped: StarSD (arXiv 2601.21622) and the first DDTree/DScale PDF fetches, because the PDF text could not be read. DDTree and DScale were reopened as HTML.

| paper [Lid] | evaluation boundary (hardware, batch sizes, models, engine) | author-stated gap or future work | closed by later work? | lens |
|---|---|---|---|---|
| Medusa [L1] | Batch 1 headline, Vicuna 7B-33B and Zephyr-7B, HF baseline, A100 | Focuses on batch 1 "for simplicity" [L1] | Yes. EAGLE-3 SGLang batch 64 [L5]; Meta production at batch 1 to 100+ [L15]; vLLM study [L20] | L-04 |
| Hydra [L2] | One A100-40GB, Vicuna 7B/13B, greedy, batch 1 to 8 | No limitations section; boundary is single GPU and 13B or smaller | Yes for scale in general: [L15] [L16] run EAGLE-family heads on 70B to 400B MoE | L-16 |
| EAGLE [L3] | Batch 1; throughput on one RTX 3090 (max batch 7-8); 7B-70B and Mixtral | Speedup shrinks as batch grows [L3] | Measured, not solved. [L15] and [L20] confirm the decay in production engines; Meta reports Maverick speedup still falls with batch | L-04 |
| EAGLE-2 [L4] | No hardware or batch size stated; Vicuna, LLaMA2/3 7B-70B; T=0 and T=1 | None stated | n/a. It is itself the answer to Falcon's dynamic-tree future work [L8] | L-08 |
| EAGLE-3 [L5] | One H100 in SGLang to batch 64; vLLM on A100/RTX3090; up to 70B | Could not test 405B and 671B because of GPU limits [L5] | Mostly. Llama4 Maverick in production [L15]; Qwen3-235B-A22B drafters and Kimi-K2 bundle [L16]. Large-batch serving speedup at that scale still unreported | L-16 |
| HASS [L6] | Batch 1 only, one H800, LLaMA2/3 7B-70B | Better loss than Top-K (not a systems gap) | Batch gap closed in general by [L15] [L20]; HASS-specific batch result not found | L-04 |
| GliDe with CaPE [L7] | One H800, Vicuna and Mistral 7B-33B | Future work: batch serving and very long contexts [L7]; not plug-and-play | Yes. Long context: LongSpec [L14], MagicDec [L13]. Batch: [L13] [L15]. Plug-and-play: PARD target-independent drafter [L10] | L-04 L-05 |
| Falcon [L8] | Batch 1, greedy, Vicuna and LLaMA2 7B/13B, H800 | Dynamic modification of the decoding tree [L8] | Yes, EAGLE-2 dynamic draft trees [L4] | L-08 |
| DistillSpec [L9] | Batch 1, T5 and small LM1B models | None stated | Batch and scale closed in general [L15] [L16] | L-04 |
| PARD [L10] | vLLM, batch 1 to 16, LLaMA3 family, MI250X training | None stated | Above batch 16 not found for PARD (no dedicated query run) | L-04 |
| DeepSeek-V3 MTP [L11] | Production scale, MTP depth 1, 85-90% second-token acceptance | Large deployment unit burdens small teams [L11] | Not found for small-deployment MTP. [L20] adds that MTP is limited by reusing one head | L-16 L-10 |
| DFlash [L12] | H200/B200, FA4, concurrency 1 to 32, Qwen3 4B-30B-A3B, LLaMA-3.1-8B | Large blocks raise verify cost when compute-bound; adaptive block-size scheduling left to future work [L12] | Partly. AdaFlash scales length by a manual load factor [L24]; BlockPilot picks size per request, ignores load [L25]; DScale packs verification but keeps 16-slot blocks [L22]. No batch-aware block size found | L-04 L-08 |
| MagicDec [L13] | 8xA100 TP8, batch 32 to 256, long context, LLaMA-3.1-8B | Future work: offloading and distributed settings [L13] | Partly. Nightjar offloads draft weights to host under KV pressure [L26]. Multi-node not found (query: "speculative decoding drafter long context large batch KV cache offloading distributed future work 2026") | L-05 L-10 |
| LongSpec [L14] | Up to batch 8, up to QwQ-32B | Prior drafters' KV grows with context [L14] | n/a (closer) | L-05 |
| Meta Llama at scale [L15] | 8xH100, batch 1 to 100+, Llama3.1 8B/70B, Llama4 Scout/Maverick | Speedup falls at large batch, especially Maverick; no guided decoding | Not found (MoE query in list; no batch-aware fix seen) | L-04 L-16 |
| SpecForge [L16] | 8xH200, drafters up to Qwen3-235B-A22B, serving at 8-16 concurrency | Future work: reasoning and VLM drafters, dynamic TTT | n/a (closer) | L-16 |
| Cascade [L17] | One RTX 6000 Ada, vLLM, five MoEs, single batch | Single-batch scope; speculation can slow MoEs up to 1.5x | Partly. MoESD covers medium batch [L18]; no batch-aware utility controller for MoE found | L-04 L-08 |
| MoESD [L18] | Several GPUs, medium batch, Qwen2-57B-A14B | Assumes KV cache small relative to weights [L18] | Not found (MoE and long-context queries in list; no dedicated combined query) | L-05 L-04 |
| SwiftSpec [L19] | 8xH800, single request, draft and target on separate GPU groups | EAGLE integration left to future work; int4 kernels unsuited to large batch [L19] | Not found for batched disaggregated drafting (query: "disaggregated draft model separate GPU EAGLE batched serving high throughput speculative decoding 2026 arXiv") | L-16 L-10 |
| Performance or Illusion [L20] | H100, TP4 for 70B/106B, vLLM, batch 1 to 32 | Verification dominates; future predictor should adapt to acceptance variance | n/a (closer and new gap source) | L-04 L-08 |
| Batch SD Done Right [L21] | A100-80GB, HF Transformers, 5 draft tokens | Future work: KV-cache locality in cross-batch scheduling [L21] | Not found (no dedicated query run) | L-05 L-04 |
| DScale [L22] | A100-40GB TP1, SGLang, concurrency 8-32, Qwen3 4B/8B | Other block widths left for future work [L22] | Not found | L-04 L-08 |
| DDTree [L23] | 8 H200, HF Transformers, batch unstated | Optimal tree budget shifts across hardware [L23] | Not found for batched or engine-integrated tree verification of diffusion drafts | L-08 L-16 |
| AdaFlash [L24] | SGLang, Ascend 910C | Variable-length verify scheduling not efficient on Gated DeltaNet models | Not found | L-04 |
| BlockPilot [L25] | H100, HF Transformers | Data construction cost on large models | Not found | L-04 L-08 |
| Nightjar [L26] | vLLM 0.8.2, A100/4090, TP2 on L20 | No limitations section | n/a (closer) | L-10 L-05 |

## Most promising still-open gaps

1. Batch-aware block size for block-diffusion drafters [L12]. DFlash names it. AdaFlash [L24] uses a hand-set load factor, BlockPilot [L25] ignores load, and DScale [L22] fixes width at 16.
2. Disaggregated drafter on its own GPUs for batched serving [L19] [L13]. SwiftSpec is single-request only and defers EAGLE. Nightjar [L26] only toggles and offloads. It does not place the drafter elsewhere.
3. Speculation for large MoE targets at batch > 1 [L15] [L17]. Meta reports the Maverick speedup decays with batch, and Cascade's utility controller is single-batch. No batch-aware MoE controller found.
4. MoE speculation when KV dominates (long context) [L18]. MoESD assumes small KV, and MagicDec [L13] is dense-only.
5. KV-cache locality in cross-batch speculative scheduling [L21]. It is stated as future work and was tested only in HF Transformers, not with paged KV.
6. MTP head reuse and deployment size [L11] [L20]. Depth-1 MTP reused across positions limits acceptance. No small-deployment MTP serving study found.

## Already closed (tempting but dead)

- Batch > 1 for draft heads (Medusa, HASS, DistillSpec, Falcon): [L5] [L15] [L20].
- GliDe batch serving and long context: [L13] [L14]. GliDe not plug-and-play: [L10].
- Falcon dynamic tree: [L4].
- EAGLE-3 untested above 70B: drafters for 235B to 1T-parameter targets [L16] and Maverick in production [L15].

## Search queries run

- DFlash block diffusion speculative decoding drafter arXiv
- Efficient speculative decoding for Llama at scale EAGLE production arXiv 2025
- speculative decoding mixture-of-experts utility batch size MoE drafter arXiv
- adaptive block size DFlash diffusion drafter speculative decoding 2026
- adaptive block size block diffusion drafter speculative decoding batch size dynamic draft length DFlash 2026 arXiv
- LongSpec long-context speculative decoding drafter constant memory arXiv
- SwiftSpec disaggregated speculative decoding draft target separate GPUs tensor parallel arXiv
- multi-token prediction MTP speculative decoding serving large batch limitation arXiv 2026
- disaggregated draft model separate GPU EAGLE batched serving high throughput speculative decoding 2026 arXiv
- speculative decoding drafter long context large batch KV cache offloading distributed future work 2026
