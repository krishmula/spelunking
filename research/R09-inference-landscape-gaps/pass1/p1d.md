# Pass 1, group p1d (C10, C12, C13)

Ledger rows L1801-L1826 in `pass1/p1d.tsv`. All sources fetched 2026-12-02. L1805, L1825 and L1826 are unreadable PDFs and support nothing.

## C10. Do per-node DVFS energy savings survive fleet consolidation?

**Attacks:**
1. Novelty: Kills - DualScale runs exactly the ablation the question asks for: PlaceOnly (instance count and placement at fixed frequency) against placement plus DVFS, on 16 H100 with an Azure trace at 67% and 85% of capacity. DVFS adds about 6% decode energy (range -4% to 20%) and about 15% prefill energy on top of placement. DynamoLLM already jointly controls instance count, TP and frequency on production traces, with single-knob variants (ScaleInst 4.1%, ScaleFreq 19%, joint 35%). throttLL'eM gives a third autoscaling-only versus both comparison inside one node. [L1802] [L1801] [L1803]
2. Adjacent work: Narrows - how consolidation and DVFS combine is an old datacenter question. HP Labs studied DVFS together with consolidation and power-off, but never tested consolidation alone. [L1809]
3. Combination: Kills - the coupling (consolidation pushes instances to high load, where DVFS headroom shrinks) is the specific effect DualScale's PlaceOnly ablation measures, and OpScale reports it at cluster level. Nothing new appears beyond those measurements. [L1802] [L1804]
4. Simplicity: Narrows - consolidation alone gets most of the saving. PlaceOnly gives 37-45% decode and 16-29% prefill, and OpScale beats DynamoLLM+DVFS on cluster power by using fewer GPUs. DVFS is still a 6-15% residual, so the simple baseline does not take all of it. [L1802] [L1804]
5. Scale: Survives - the effect persists at 16 GPUs at 85% load, and DynamoLLM ran it at 11-12 servers. The phenomenon does not vanish at scale; it is already measured there. [L1802] [L1801]
6. Oracle: Survives - the measured residual (about 6% decode, about 15% prefill) is above the card's 5% heuristic. That refutes the card's hypothesis that the residual is small rather than bounding the idea. [L1802]
7. Correctness: Kills - no consistency or recovery problem. It is a control and measurement question. Clock changes take about 23 ms (card, L1018, not reopened). [L1802]
8. Feasibility: Open - one Colab GPU can give a power curve. An 8-instance replay needs a node, and access is unconfirmed. Not a reason to kill.
9. Relevance: Survives - Dynamo has an open DEP (Nov 2026) to let the Planner scale with a power budget while an external controller sets caps. [L1807] [L1808]
10. Scoop risk: Kills nothing alone, but the field is crowded: DynamoLLM, DualScale, OpScale, PALS and the Dynamo DEP. [L1801] [L1802] [L1804] [L1808] [L1807]

**Queries:**
- "does GPU frequency scaling still save energy after autoscaling consolidation LLM inference cluster" (extended)
- "2026 arXiv cluster-level energy controller LLM serving DVFS autoscaling instance count joint optimization" (extended)
- "vLLM OR llm-d OR Dynamo GPU frequency power controller autoscaler energy issue 2026"
- "server consolidation versus DVFS energy proportionality data center consolidation DVFS interplay study"
- Direct opens: DynamoLLM, DualScale, throttLL'eM, OpScale, GreenLLM, Dynamo #17919, PALS, Tolia et al., 2609.11133 (unreadable)

**Verdict:** Kill. DualScale's PlaceOnly ablation and DynamoLLM's joint controller already measure DVFS savings left after consolidation on production-derived traces. The residual (6-15%) answers the card's question. The only setting left is aggregated single-GPU instances at a trace rate that is not time-dilated, which is a configuration change, not a research gap.

**Oracle or upside estimate:** Estimate from L1802: DVFS on top of consolidation saves about 6% decode and about 15% prefill energy at 67-85% load (16 H100, Llama 3.3 70B). Estimate from L1801: instance scaling alone 4.1% and joint 35% versus a static pool over one hour.

## C12. Speculation break-even for fine-grained MoE under expert parallelism

**Attacks:**
1. Novelty: Survives - none of the named threats vary EP degree. 2609.22156 is batch 1 on one A100. 2610.38981 sweeps batch 1-128 over 10 MoE models but uses TP only and has no all-to-all. 2610.34440 sweeps draft length, not batch or EP. XShare measures speculation on one GPU at BS=4 and EP without speculation. EcoSpec stops at BS=8 with no EP. [L1810] [L1811] [L1812] [L1813] [L1814]
2. Adjacent work: Open - no neighbor found that measures how speculative verification interacts with collective communication. The searches turned up only MoE papers. Next action: search HPC speculative-execution and communication-amortization literature.
3. Combination: Survives - EP adds a coupling that TP studies lack. Draft tokens widen the expert union per rank and the all-to-all dispatch volume, and MoESD predicts that EP bandwidth removes the small-batch penalty. That prediction is stated but untested. [L1815] [L1811]
4. Simplicity: Open - the simple baseline is to turn speculation off above a fixed batch threshold, which engines already support as a static setting. Whether a static threshold tuned at EP1 transfers to EP8 is exactly the measurement. Needs the sweep.
5. Scale: Open - the evidence conflicts. SGLang reports MTP +14.2% at 128 requests per rank on 128 H200 under wide EP. EcoSpec reports 0.65-0.69x at BS=8 without EP in an HF prototype. 2610.38981 finds that fine-grained models peak at batch 1. The break-even batch could sit anywhere from 8 to beyond 128 per rank. [L1816] [L1814] [L1811]
6. Oracle: Open - upside ranges from +60% at 2 requests per rank to +14.2% at 128 per rank (SGLang, different clusters). The value of a thesis here is a predictive break-even model, not a speedup. [L1816]
7. Correctness: Narrows - nothing to keep consistent. The work is characterization plus a cost model, not a mechanism, so the contribution is an EP-aware extension of an expert-union cost model. [L1811] [L1812]
8. Feasibility: Open - EP1 is screenable on one GPU (2610.38981 runs Qwen3-30B at TP1 on H100; a Colab 40 GB GPU would need FP8). EP2-EP8 needs a multi-GPU node, and access is unconfirmed. [L1811]
9. Relevance: Survives - production runs MTP under large-scale EP, and SGLang is actively merging speculation-with-parallelism PRs (PP x EAGLE/MTP, #31139, from search results; not opened). [L1816]
10. Scoop risk: High - 2610.38981 (Oct 2026) already has the batch sweep and expert-union model across 10 MoE models, so adding EP is its natural next step. MoESD states the EP prediction. [L1811] [L1815]

**Queries:**
- "speculative decoding MoE expert parallelism batch size per rank break-even all-to-all draft tokens EAGLE MTP throughput" (extended)
- "sglang OR vllm github issue EAGLE speculative decoding expert parallel deepep throughput regression large batch Qwen3-30B-A3B"
- "github sglang issue speculative deepep OR ep-size EAGLE MTP expert parallel performance 2026" (extended)
- "2026 arXiv MoE speculative decoding expert parallelism all-to-all communication verification multiple GPUs scaling study" (extended)
- Direct opens: arXiv 2609.22156 (abs, html), 2610.38981 (abs, html), 2610.34440 (abs), XShare 2602.07265 (abs, html), 2607.12696, MoESD, SGLang MTP blog

**Verdict:** Narrow, MEASURE-FIRST, to this question: "For Qwen3-30B-A3B with EAGLE-3 or MTP, does the break-even batch per rank move with EP degree (EP1, EP2, EP4, EP8), and does an expert-union model like 2610.38981's IPF model, extended with all-to-all dispatch volume, predict the moving break-even within a stated error?" The EP axis is unmeasured. Scale and Oracle stay open and need the sweep. Scoop risk is high.

**Oracle or upside estimate:** Estimate: speculation upside under EP runs from +60% (2 requests per rank) to +14.2% (128 per rank) [L1816]. Without EP, it can drop below 1x by BS=8 in naive engines [L1814]. The break-even batch is unknown, somewhere from 8 to more than 128 per rank.

## C13. When encoder disaggregation pays for multimodal serving

**Attacks:**
1. Novelty: Narrows - EAServe already has a continuous knob between colocated and remote prefill on encode GPUs (offload ratio s). It picks s offline per rate and leaves drifting-load re-estimation untested. HydraInfer picks E+P+D, EP+D or ED+P by trace replay, taking minutes plus a model reload. The NVIDIA blog characterizes the crossover factors qualitatively. 2603.12707 has a closed-form ratio cost model with no load or cache term. Nobody predicts the load crossover or switches online. [L1820] [L1819] [L1821] [L1824]
2. Adjacent work: Narrows - TaiChi moves a single deployment between PD aggregation and disaggregation with sliders. Search results describe HyperFlexis doing load-driven collocated versus disaggregated PD (not opened). What remains specific to the encoder is the encoder-cache hit rate and the embedding-transfer cost. [L1823]
3. Combination: Narrows - a predictive model plus an online switch combines L1824 with TaiChi-style switching. The new constraint is that encoder-cache state and in-flight embeddings must move or be invalidated when topology changes. [L1824] [L1823] [L1817]
4. Simplicity: Open - the simple baselines are strong. The NVIDIA post says a homogeneous disaggregated setup always underperforms a colocated encoder setup, and EAServe's offline s beats vLLM by 1.7x. Online switching has to beat the colocated baseline and offline-tuned s, not just fixed EPD. [L1821] [L1820]
5. Scale: Survives - the crossover is real at production scale: on GB200, EPD loses at concurrency 16, breaks even at 32, and wins at 64-128. [L1817]
6. Oracle: Open - estimate: the vLLM result bounds the throughput gain of picking the right mode at about 6.6-9.5% per GPU at high load, with P90 TTFT 44-47% lower. A perfect switch gains at most the gap between the best and the worst fixed setting at each load level. That gap may fall below a reviewer's margin once colocated and offline-s baselines are included. [L1817]
7. Correctness: Narrows - the only state problem is encoder-cache and embedding ownership during a switch. Otherwise the work is moving bytes over NIXL. [L1817] [L1822]
8. Feasibility: Open - 2 GPUs are needed, and access is unconfirmed. EAServe-style colocation can be screened on one GPU with a small VLM.
9. Relevance: Survives - vLLM (Nov 2026) and Dynamo ship EPD, and the vLLM post tells operators to choose the split by hand. [L1817] [L1822]
10. Scoop risk: High - EAServe names periodic re-estimation as future work, and vLLM has an ongoing design discussion on demand-driven encode. [L1820] [L1817]

**Queries:**
- "adaptive switching between encoder disaggregation and colocated multimodal LLM serving based on load 2026" (extended)
- "vllm OR sglang OR dynamo RFC encoder disaggregation auto scaling encoder workers dynamic E/PD ratio planner multimodal"
- "dynamically switch between prefill-decode aggregation and disaggregation based on load SLO arXiv"
- "cost model predict when vision encoder disaggregation beats colocated serving encode prefill compute ratio embedding transfer encoder cache hit rate"
- Direct opens: vLLM EPD blog, ElasticMM, HydraInfer, EAServe, NVIDIA "When to Use EPD" blog, Dynamo encoder-disaggregation docs, TaiChi, 2603.12707, 2603.26498 (unreadable)

**Verdict:** Narrow (three Narrows, so rewrite from the core): "Under bursty or drifting multimodal load, does adapting EAServe's local-versus-remote offload ratio online, using encode/prefill ratio, embedding-transfer cost and encoder-cache hit rate, beat the best offline-tuned ratio and a colocated-encoder baseline?" Fixed-EPD versus aggregated is already characterized, and the baselines that matter are now colocated encoders and offline-tuned s. MEASURE-FIRST on Oracle and Simplicity.

**Oracle or upside estimate:** Estimate: per-GPU throughput gap between the best and the worst fixed mode is at most about 10% at high load on GB200 (EPD +6.6-9.5% at concurrency 64-128, a loss at 16) [L1817]. TTFT upside is larger (P90 44-47%) [L1817]. Against the offline-s baseline, the oracle gain of online control is unmeasured.
