# R08 frontier slice C: draft-free, self-speculative, long-context and new-workload speculation

Ledger: `c-draftfree-longctx.tsv` (L100 to L142). Every row was opened on 2026-12-02 (arXiv abs and HTML via curl, one PDF via Exa fetch). Venues are given only where the arXiv comment field states one.

## Gap table

| paper [Lid] | evaluation boundary | author-stated gap or future work | closed by later work? | lens |
|---|---|---|---|---|
| Lookahead Decoding [L100] | Tuned for single batch serving on A100; smaller gain on RTX 3090 | Needs surplus FLOPs; large batch or FLOP-poor GPUs may cause slowdowns [L100] | Partly. Large-batch draft-free speculation is shown by AgSpec at batch 16 [L128]. Lookahead itself on FLOP-poor devices: not found, queries: "Jacobi lookahead n-gram large batch", "lookahead decoding Apple Silicon". Reduces to the killed adaptive-speculation-length result | L-16 |
| REST [L101] | Datastore built offline from corpora | Build the datastore from the LLM's own outputs; large-scale retrieval; smaller datastore [L101] | Yes: SuffixDecoding global tree of past outputs [L102]. Datastore size reduces to the killed suffix-cache sizing result | L-05 |
| SuffixDecoding [L102] | Main comparisons batch 1, one H100, Llama-3.1-8B; global tree shared across requests | Conclusion states no gap. Boundary: batch 1 and a shared global tree | Yes: AgentSpec batch inference with block-scoped caches [L127]; AgSpec batch 16 [L128]; cross-user leakage measured and fixed by per-user scope in SpecMem [L129] | L-05 |
| Token Recycling [L103] | Greedy, batch 1 | Static tree; dynamic tree as future work [L103] | Dynamic trees are generic. Batch: not checked separately | L-08 |
| Draft&Verify [L104] | HF, batch 1 | Adapt to batched decoding via vLLM and FlashAttention [L104] | Yes: DREX batched early exit in vLLM [L137] | L-04 |
| LayerSkip [L105] | Needs finetuning; single-stream | Dynamic exit layer per token [L105] | Partly: CLaSp dynamic per-round skip [L138]; batching via DREX [L137] | L-08 |
| SWIFT [L106] | Batch 1, HF | None stated beyond the boundary | Batching for layer-skip-style drafts: DREX [L137] | L-04 |
| Kangaroo [L107] | Single-sequence verification | None stated | Generic batch gap, see DREX [L137] | L-04 |
| QSpec [L108] | GPU, W4A4 draft and W4A16 verify | Edge low-precision kernels; weak at single request; vLLM integration [L108] | Not found for unified-memory GPUs. A secondary study finds lower-bit self-drafts slow Qwen3.5-4B by about 25% on Apple Silicon [L142]. ML-SpecQD also leaves continuous-batching integration open [L140]. Queries: "quantized self-speculative decoding serving engine Apple Silicon" | L-16 |
| QuantSpec [L109] | Edge long-context is the motivation, but the evaluation ran on 8x A6000 | No explicit future work in conclusion | Edge verification bandwidth is studied on a simulated NPU by Glimpse [L141]. Not found on shipping unified-memory GPUs | L-16 |
| TriForce [L110] | Batch up to 6 at 19K; 2x RTX 4090 offload | None stated | Yes: MagicDec [L111], SparseSpec batched [L118], ASPIRE non-synchronized batch [L119] | L-05 |
| MagicDec [L111] | Decode only; better on high-end GPUs | Prefill not handled; speculation for offloading and distributed settings to cut communication [L111] | Offloading yes: SpecStream [L121]. Prefill integration and TP-communication reduction: not found, queries: "long-context speculative decoding distributed offloading 2026" (one query only, weak) | L-10, L-16 |
| LongSpec [L112] | Batch up to 8 | Only generic future directions | n/a | L-05 |
| SpecReason [L113] | Two A6000, TP 2, vLLM 0.8.2; small and base models co-located with statically partitioned KV; models take turns | Pipeline small-model decoding with base-model inference [L113]; finer verification thresholds | Not found for one GPU under multi-request load. Pipelining exists on FPGA+GPU (HeteroReason [L117]) and for token-level speculation (FASER [L139]). Queries: "speculative reasoning serving batching scheduling", "step-level speculative reasoning serving goodput SLO" | L-04, L-05 |
| Speculative Thinking [L114] | Math datasets | Stability of "\n\n" cues across model families [L114] | ML question, not checked | L-08 |
| Lookahead Reasoning [L115] | Single request, async variant | Smarter step segmentation; faster verifiers [L115] | Verifier cost: ConfSpec, no external judge [L116] | L-08 |
| SparseSpec [L118] | Long-output reasoning; H100 | Limitation: short contexts are compute-bound. Future work: MTP+sparse hierarchical speculation [L118] | MTP+sparse hierarchy: not found, queries: "hierarchical speculative decoding MTP sparse attention". HiSpec and HSD (seen only in search results, not opened) are related hierarchies | L-05 |
| EfficientRollout [L126] | RL rollouts; chain verification; RTN W4 drafter | Tree verification under dynamic batch; better quantizers; sparse-attention drafting when KV dominates [L126] | Sparse self-drafting for RL rollouts: not found (narrow search). RL speculation in general is crowded: DAS [L122], TLT [L123], ReSpec [L124], SPEC-RL [L125] | L-05, L-08 |
| AgentSpec [L127] | vLLM, 5 workloads | Needs agent-to-server interface and semantic-block metadata [L127] | n/a | L-04 |
| SpecMem [L129] | Multi-user tool-call streams | Keep draft stores live, gate side effects | n/a. Bearing: it measures cross-user leakage under a global store and closes it with per-user scope, which weakens prior survivor C5'' | L-05 |
| STree [L130] / SpecLA [L131] | Single request; SpecLA one GDN-1.3B on H100 | STree: overhead at short input | Serving batch for SSM/GDN speculation: ReplaySSM, batch 256 to 512 in vLLM [L133] | L-08, L-16 |
| HybridSpec [L132] | Single-request greedy; batched appendix with B up to 4 and one shared length | None explicit | Large batch: ReplaySSM [L133]. Per-request length at serving batch reduces to the killed adaptive-length result | L-04 |
| Component-aware self-spec [L134] | Greedy, acceptance only | Sequential hybrids give very low acceptance | ML question | L-08 |
| MMFlash [L135] | Concurrency up to 32 | Speedup narrows when compute-bound | Load-adaptive VLM verification: Uni-LaSpec [L136] | L-04 |

## Most promising still-open gaps

1. Step-level speculative reasoning with the small and base models on one GPU under multi-request load. The KV is statically partitioned, the models take turns, and pipelining is left as future work [L113]. Only FPGA [L117] and token-level [L139] analogues were found. L-04/L-05.
2. A weight-shared quantized self-draft on unified-memory GPUs. QSpec names edge kernels as future work [L108]. ML-SpecQD names serving-engine integration [L140]. A llama.cpp study finds separate lower-bit copies slow on Apple Silicon [L142]. A draft that reads a subset of the target's own bits was not tested on Metal. L-16.
3. MTP+sparse-KV hierarchical self-speculation for long reasoning outputs, named as future work by SparseSpec [L118] and not found built. L-05/L-08.
4. Sparse-attention or quantized self-drafting for long-context RL rollout tails [L126]. This is weak because the RL-speculation area is crowded [L122-L125] and the search was narrow. L-05.
5. Long-context speculation in distributed settings to cut communication [L111]. Offloading is closed [L121]. TP communication was checked with one query only. L-10.
6. Draft-free speculation (lookahead, n-gram) on FLOP-poor hardware [L100]. This is weak and may reduce to the killed adaptive-length result. L-16.

Tempting gaps already closed: batch-1 SuffixDecoding and its shared global tree [L127][L128]; co-tenant leakage from a shared draft store [L129], which weakens C5''; batched layer-skip and early exit [L137]; long-context batching and offload [L118][L119][L121]; SSM and hybrid speculation at serving batch [L133]; VLM speculation under load [L136]; RL rollout speculation [L122-L126]; REST's self-generated datastore [L102].

## Search queries run (Exa)

- arXiv paper speculative decoding for reinforcement learning rollout generation long-tail
- arXiv speculative decoding for hybrid Mamba linear attention SSM target models
- arXiv speculative decoding vision language models multimodal draft serving
- arXiv speculative reasoning step-level small model large model serving system batching multiple requests scheduling
- arXiv long-context speculative decoding sparse KV self-speculation batched serving distributed offloading 2026
- arXiv speculative decoding agentic workloads tool calls multi-turn agent serving n-gram suffix draft
- arXiv layer-skipping self-speculative decoding batched serving continuous batching throughput vLLM
- arXiv speculative reasoning pipelined draft and target models concurrent serving many requests SpecReason throughput
- arXiv Jacobi lookahead n-gram speculative decoding large batch compute-bound serving throughput
- arXiv serving system for step-level speculative reasoning ... goodput, SLO
- ReplaySSM speculative decoding Mamba hybrid large batch serving
- quantized self-speculative decoding low-precision draft same weights serving engine continuous batching or Apple Silicon edge
- hierarchical speculative decoding MTP draft verified by sparse attention then full attention long reasoning generation
