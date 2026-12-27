# R17 frontier: pipeline parallelism for LLM inference

Records: 18 full, 26 screen, in [pipeline.jsonl](/Users/krishna/dev/spelunking/research/R17-distributed-parallelism/frontier/pipeline.jsonl). Short aliases: PR42187 = vLLM PR 42187, I41682 / I41685 / I50853 / I57755 = vLLM issues, SGLangPP = LMSYS chunked-PP blog (2026-01-15). My own arithmetic is marked "(calc)".

## 1. Taxonomy

**Where PP loses time (author-measured unless noted)**
- Fill/drain: with W work units and P stages the idle fraction is (P-1)/(W+P-1) (2610.05305, SGLangPP). In decode W is the batch or micro-batch count, and a request cannot re-enter stage 0 until its token is sampled on the last stage (PR42187).
- Inter-batch imbalance: mixed prefill/decode micro-batches of different cost (2403.02310, 2308.16369, 2506.10470, 2504.14775).
- Intra-prompt imbalance: later chunks attend a longer prefix, so chunk time grows (2608.26523, SGLangPP, 2409.17264).
- Inter-stage imbalance: last stage carries sampling or the LM head (2506.22033, 2512.00719, 2611.36722).
- Engine gaps: CPU input prep, activation/metadata coupling, serialized chunks, admission bursts (2506.22033, 2504.14775, I41682, I50853).
- Not a bubble but PP-specific: weights are re-read once per micro-batch, so decode at 1/PP of the batch per pass wastes bandwidth (2503.06433); small chunks reload weights (2611.34615).

**Solution families**
1. Uniform micro-batches: chunked prefill, token budgets (2308.16369, 2403.02310, 2504.14775, 2611.36722). Assumes enough requests.
2. Temporal phase separation for offline work (2506.10470), prefill/decode disaggregation (2403.01876).
3. Long-prefill shaping: stream chunks through stages (2409.17264), dynamic chunk size (SGLangPP), fixed chunks with virtual-stage layout (2608.26523).
4. Engine fixes: CPU sampling, CUDA-graph double buffering, side-stream token return (2506.22033, 2512.00719, PR42187).
5. Stage balance and layer placement (2611.36722, 2608.15943, 2604.14993).
6. Speculation to fill a batch-1 pipeline (2407.11798, 2504.04104, 2507.02620, 2605.30852).
7. Per-phase parallelism switching (2503.06433, 2606.18741, 2604.12171).

**Status.** Mature: micro-batching, chunked prefill. Emerging: dynamic chunking, async P2P, CPU-side sampling. Neglected: PP decode on NVLink at modest batch, and PP with speculation inside serving engines (I50853 lists EAGLE3, DFlash, DSpark as rejected with PP; I57755 reports MTP acceptance 8% vs 45.6% under TP). Abandoned: iteration-level scheduling without chunking as a PP fix (2403.02310 shows bubbles persist).

## 2. Answers with numbers

**How much is lost to bubbles, apart from communication and imbalance?** No source gives a three-way split from one run. The pieces:
- Fill/drain alone: P=4 gives 43% idle at W=4 and 16% at W=16 (calc from the formula). At B=1, P=4 leaves 75% idle (calc).
- Imbalance: last stage 22-40% heavier, per-stage time std 3-7% under an even split (2506.22033). Moving 6 of 64 layers off the last stage cut the stage gap 9.6 to 2.1 ms and raised throughput 15.7% (2611.36722).
- Engine gaps: 12-19% idle at the start of each stage plus 2.4-4.6 ms per hop; removing them gave up to 2.1x on 8 H100 NVLink (2506.22033). vLLM PP spent about 17% of time on CPU input prep (2504.14775).
- Communication: PP point-to-point added under 0.5% of TTFT even at one-fifth link speed (simulator, 2603.05692). TP collectives take 30-40% of decode latency at high TP degree (2610.05305).
- Residual after fixes: 0.14% for PP2 prefill with VPP (2608.26523); over 80% strong-scaling efficiency to PP4 in prefill (SGLangPP).
- Weight re-reads: unquantified in decode; +133.6% stage time at 512-token chunks on an MoE (2611.34615).

**When does PP beat TP?**
- Network: on PCIe (all-reduce about 15 GB/s) 4 GPUs, PP-based TD-Pipe beat TP up to 1.91x offline (2506.10470). Across nodes, TP raised median decode TBT over 2x versus in-node TP plus PP (2403.02310). On 16 H100 over 2 nodes, vLLM PP4xTP4 reached 3.22x pure TP16 on DeepSeek-V3 (2506.22033). PP2xTP8 beat TP16 and PP4xTP8 beat TP32 at equal GPUs (SGLangPP).
- NVLink in one node: TP8 had the lowest decode ITL, PP8 the lowest TTFT (2610.05305, 2610.19405). Seesaw's gain over vLLM was 13% on NVLink A100 versus up to 78% on PCIe (2503.06433).
- Load: TP is better at low request rates with fast links; the gap closes as rate rises (2504.14775). Tight TTFT SLO favors PP, relaxed SLO favors TP, long context favors PP (2610.19405). For agent job completion time, PP2 beat wide-EP by 1.21-1.45x across 8 nodes, but EP8 on one node was equal or better at short context (2609.16491).
- Part of PP's gain is memory: batch 32 to 512 on 405B (2603.05692), super-linear scaling from added KV space (2506.10470).

**Small batch.** Bubble idle is (P-1)/(B+P-1) (calc from 2610.05305). PP8 at small decode batch spends much of ITL idle (2610.05305). Fixes are speculative: 4.19-5.53x lower time between tokens in 8 stages (2504.04104), up to 2.15x over synchronous pipeline speculation (2407.11798), 1.37-1.73x on edge (2507.02620); SPD needs n+1 GPUs (2605.30852). Counter-evidence: SiPipe kept 1.4-1.7x gains at small batch (2506.22033); SIMPLE halved tail latency at rate=1 (2512.00719).

**Engine causes versus algorithms.** CPU input prep before each CUDA-graph replay, CPU sampling on the last stage, shape metadata exchange, token-return path, admission. Examples: PR42187 gave 1.24x (1k/1k) to 3.17x (128k prefill) on GB200 PP4 by changing cadence and the token-return stream; I41682 shows chunked PP4 slower than unchunked (1,347 vs 1,678 TPS/GPU at 4K chunks). The gLLM runtime alone gave 10% (2504.14775).

## 3. Contradictions
- PP vs TP at decode: TP wins on NVLink at batch up to ~64 (2610.05305) while PP wins offline on PCIe (2506.10470, 2504.14775). Link speed, offline versus latency metric, and batch size differ.
- Chunk size: smaller chunks cut bubbles (2403.02310) but cost compute (+10.5% at 512K, 2608.26523) and weight reloads (2611.34615).
- Source of bubbles: scheduling (2504.14775) versus engine (2506.22033, PR42187). Engine versions differ and each paper's baseline is a different vLLM.
- Chunked PP: helps (2403.02310) versus hurts (2506.10470: PP+HB 2.21x behind TD-Pipe; I41682). Online SLO versus offline throughput, and vLLM 0.5.3 versus 2026 builds.
- 2610.05305 reads bubbles as NCCL idle; SiPipe attributes similar idle to CPU gaps. Likely the same effect.

## 4. Gap leads
1. **Where does a PP decode step go?** One engine, B=1-256, P=2-8, NVLink/PCIe/IB, timeline split into fill/drain, imbalance, CPU gap, weight re-read, transfer. Keys: 2610.05305, 2506.22033, 2503.06433. Class H. Matters because papers fix different slices. Closest: SiPipe observations, analytical model; I searched "pipeline bubbles", "pipeline parallelism inference". Killed by a paper that reports the split.
2. **Does the PP-vs-TP decode crossover move after engine fixes?** Keys: PR42187, 2506.22033, 2610.05305. Class I. Closest: SiPipe single-node (fixed PP beat TP8). Killed if TP8 still wins at B above 2P.
3. **Weight re-read share of PP decode.** Keys: 2503.06433, 2611.34615. Class C. Closest: Seesaw's mechanism, no number. Killed if share under 5% at B>=64.
4. **PP with speculation inside engines.** Keys: I50853, I57755, 2504.04104. Class D. Closest: research prototypes only. Killed if MTP acceptance under PP matches TP in a released engine.
5. **Bubble cost per extra stage for MoE at P=4-16 in decode.** Keys: 2506.22033 (MoE residual), 2608.26523 (PP2 only). Class B. Closest: SGLangPP prefill PP8. Killed if per-stage loss is flat.
6. **Idle gaps cause clock drops.** Keys: 2612.03838 (M4 clocks 1,577 to 799 MHz after 7 ms idle). Class L. Closest: none found; I did not query DVFS directly. Killed if H100/B200 clocks stay flat under 10 ms gaps.
7. **Layer placement for non-uniform stages** (LM head, sampling, MTP head, MoE). Keys: 2611.36722, SGLangPP (15,15,15,16), 2604.14993. Class A. Closest: PipeLilt offline search. Killed if even splits are within 3%.
8. **Batch-1 latency on datacenter GPUs, PP x TP x speculation.** Keys: 2507.02620, 2407.11798, 2504.04104. Class F. Closest: edge and CPU tests. Killed if TP8 plus speculation dominates.
9. **Prefill-PP/decode-TP switching versus disaggregation.** Keys: 2503.06433, 2606.18741, 2609.16491. Class D. Closest: Seesaw on PCIe. Killed if disaggregation wins at all loads.
10. **Admission balancing across PP batches under bursts.** Keys: I50853, 2504.14775. Class G. Closest: gLLM token throttling. Killed if bubble fraction is unchanged by balancing.

## 5. Coverage
Queries (arXiv tool): "pipeline parallelism" inference, "pipeline parallelism" LLM serving, "chunked prefill" pipeline, "pipeline bubbles", PipeInfer, "speculative decoding" pipeline, PipeDec, PipeLLM, SpecPipe, HexGen, Seesaw, two stage/partition phrasings. Two timed out (TP-vs-PP comparison, cross-node). Web: SGLang chunked PP, vLLM PP bubbles. New hits stopped after the 2026 PP-serving cluster. "PipeLLM" is an encryption paper (2411.03357), not PP. Not read in depth: KV-Pipe's inference case study, vLLM issue 11945 (search snippet only). Not fetched: FreeRide, DisagFusion. Screen reads are abstract-level. Missing: any trace-driven production PP study.
