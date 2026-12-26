# Cluster D: training clusters and RL post-training

Sweep D, ledger L301-L323, all fetched 2026-12-02. Quotes are verbatim from the opened page; full rows are in `D.tsv`.

## Scale audit table

| id | paper | eval hardware (GPUs x nodes) | largest model | workload realism | limitation / future-work quote (short) | scale-sensitive effect left untested |
|---|---|---|---|---|---|---|
| L301 | Sia (SOSP '23) | 44 GPUs physical (3 rtx + 2 a100 + 1 quad nodes); main comparisons simulated at 64 GPUs; scheduler runtime to 2000 GPUs | 2.8B GPT (simulated) | traces "derived from three real cluster environments" | "supporting additional adaptation dimensions for PMP jobs is left to future work" | JCT gains on real 1000+ GPU clusters; LLM-scale and RL jobs |
| L302 | Pollux (OSDI 2021) | 64 T4, 16 nodes; plus simulator | small DL models | synthetic workload from a trace | "a full design of an auto-scaling system based on goodput may be the subject of future work" | goodput model for jobs whose efficiency depends on staleness (RL) |
| L303 | Lucid (ASPLOS '23), artifact repo | simulator only on the repo page | n/a | Venus trace | repo: simulator.py is "the main entry of the simulator" | any physical-cluster behavior (paper body not opened) |
| L304 | PipeFill | 16 x p3.16xlarge (V100) real; 5B job on 16 GPUs; 1K-8K GPUs simulated | 40B (simulated) | synthetic fill-job mix | "1F1B additionally has some non-contiguous bubbles (which PipeFill does not fill)" | real 8K-GPU gains; H100-class CPU-GPU bandwidth; zero-bubble schedules |
| L305 | MegaScale | 12,288 GPUs production; microbenchmarks on 13B | 175B (530B in table) | production | "Due to the resource limit, the microbenchmarks are done on the 13B model." | none for a thesis; it is the large-scale reference |
| L306 | ByteRobust | 9,600 Hopper production job; 1200 x 8 Hopper testbed | production LLMs | production, 3 months | "underscoring the need for more efficient detection, isolation, and diagnosis techniques" | needs production scale; not reproducible |
| L307 | HybridFlow / veRL | 128 A100, 16 nodes | 70B | HH-RLHF, short outputs | "would be a promising direction for future research" (heterogeneous devices) | long-CoT long-tail lengths absent in eval |
| L308 | RLHFuse | 256 Hopper, 32 nodes | 65B | HH-RLHF; length data from LMSYS-Chat-1M | "R_t requires periodic adjustments to adapt to the distribution change" | threshold drift over long training |
| L309 | StreamRL | 128 H800 (16 nodes) + 32 H20 cross-DC | 72B | internal CodeMath, lengths forced to ground truth | "only empirically verifies the feasibility of asynchronous training for specific LLM tasks" | organic length drift; convergence cost of async |
| L310 | AReaL | 512 H800 (64 nodes) | 32B | math and code, real | "the ratio between inference and training devices could be further optimized" | dynamic device ratio as lengths grow |
| L311 | RollPacker | 128 H800 (16 nodes) | 32B | math, code, judge datasets | "As future work, we plan to explore Green Contexts to improve fault tolerance." | EP models (planner is TP-only) |
| L312 | Laminar | 1024 H800 (128 nodes) | 72B | DAPO-Math-17k | "applying partial rollout can converge at a slower speed, requiring more algorithmic research" | wall-clock-to-accuracy vs staleness |
| L313 | DARTS | 8-64 H20 (8 nodes) | 32B / 30B-A3B | DAPO-MATH, MATH-lighteval | limitations appendix not read | device ratio; staleness at scale |
| L314 | ASP | 64-128 Ascend 910B3 NPUs | Qwen3-32B / 30B-A3B | real generation, some simulated training | "our scalability test stops at the 128-NPU point" | crossing super-node regions or leaf switches |
| L315 | Beat the long tail | 1 x 8 H100 up to six 8xH100 nodes | ~14B | math and code RL | no limitations section | beyond 48 GPUs |
| L316 | APRIL | 1 node, 8 H100 or 8 MI300 | Qwen3-8B | math RL | "This remains an open question and a promising direction for future exploration." | off-policy reliance as replica count grows |
| L317 | BiDiRL (ATC '26) | two 32-GPU testbeds (A6000, H100), 4 nodes each | not read | multiple datasets | (no limitation section found in text grep) | borrowing benefit at 128+ GPUs, large-model reshard cost |
| L318 | CTRL | 4 and 8 GPUs (H100, A800, 4090) | Qwen3 (size not read) | not read | abstract only | multi-node |
| L319 | StaleFlow | 16 x 8 H20 (128 GPUs) | 32B | math RL | "existing approaches are forced into a trade-off between RL convergence and system performance" | convergence measured per step, not wall-clock |
| L320 | RollMux | 328 H20 + 328 H800 real; Philly segment simulated | 32B | two-week 200-job production trace | "strictly limited to a residency of two to five concurrent jobs" | little; done at scale |
| L321 | FreeRide | 4 x RTX 6000 Ada (+1 RTX 3080 server) | 6B nanoGPT | synthetic side tasks | "pipeline training has a stable throughput and pattern" (assumption) | bubbles under stragglers and multi-node |
| L322 | BubbleTea | 4 A100 | MoE (unnamed in abstract) | bursty production traces | abstract only | multi-node EP |
| L323 | Attack of the Bubbles (NSDI 2026) | not stated in abstract | not stated | not stated | "slow communication disrupts the pipeline schedule, creating cascading" bubbles | n/a |

## Seeds

### D1. When should the rollout-to-training GPU split change during one RL run?

- **Source kind:** future work (AReaL L310), backed by limitations in ASP (L314) and RLHFuse (L308).
- **Unanswered question:** As response length grows during RL training, does a split that changes over time beat the best fixed split? What policy picks the split from measured rollout and training times? Does the answer hold once moving GPUs between pools requires resharding weights across nodes?
- **Why scale-sensitive or open:** AReaL fixes the inference:training ratio and says it "could be further optimized" and could change during training because context lengths grow. The cost of moving a GPU between pools (weight resharding, KV rebuild) grows with model size and with cross-node traffic. The benefit grows with length drift. BiDiRL shows runtime borrowing helps, but only on two 32-GPU testbeds.
- **Follow-up searches run:**
  1. "dynamic adjustment of rollout and training GPU ratio during RL post-training as response length grows elastic"
  2. "multi-tenant GPU cluster scheduler for RL post-training jobs co-locate rollout of multiple jobs 2025" (this surfaced BiDiRL)
- **Later work found:** BiDiRL (L317, ATC '26): a static planner plus runtime bidirectional borrowing, 1.05-1.94x over veRL/AReaL/ROLL, at 32 GPUs. CTRL (L318): co-residency on 4-8 GPUs. StreamRL (L309): "dynamic resource adjustment" at 128 H800. RollPacker (L311): adapts TP per step, not the split. **Verdict:** partly answered at small scale. No source opened here shows a time-varying split at 128 GPUs or more, nor the switch cost for 70B-class models across nodes.
- **Smallest hardware that keeps the phenomenon:** 2 nodes x 8 GPUs. This keeps cross-node weight movement. One 8-GPU node shows the length drift but hides the reshard cost.

### D2. Goodput for RL post-training: throughput gains measured against the convergence that staleness costs

- **Source kind:** limitation (Laminar L312 Appendix C) and future work (APRIL L316).
- **Unanswered question:** Systems that use partial rollout or asynchrony report throughput, plus reward curves per training step. Does their advantage hold on wall-clock time to a target accuracy? How does that depend on the number of rollout replicas, which sets the observed staleness? A Pollux-style goodput metric (L302: throughput x statistical efficiency) is the template.
- **Why scale-sensitive or open:** Laminar says partial rollout "can converge at a slower speed, requiring more algorithmic research" and that mixed-version trajectories "distort the natural output-length distribution". StaleFlow (L319) measures convergence per step, not per second. APRIL studies off-policy reliance on one 8-GPU node and calls it "an open question". Staleness grows with the number of replicas and with asynchrony depth. Laminar observes a maximum of 4 at 1024 GPUs. So the convergence penalty, and with it the net benefit, plausibly changes with scale.
- **Follow-up searches run:**
  1. "RL post-training partial rollout staleness convergence slowdown versus throughput goodput tradeoff 2026"
  2. "verl github issue RFC partial rollout long tail asynchronous rollout"
- **Later work found:** StaleFlow (L319) states the trade-off but plots reward against steps. APRIL (L316) leaves it open. DARTS (L313) shapes length distributions instead. The verl fully-async doc page now only says the implementation "has moved to verl-recipe" (not recorded as a ledger row; no content on the question). The search snippets also named DORA (arXiv 2604.26256) and CoPRIS (arXiv 2511.05589), which I did not open. **Verdict:** not answered by anything I opened.
- **Smallest hardware that keeps the phenomenon:** 1 node of 8 GPUs with a 4-8B model shows the long tail and partial-rollout staleness (APRIL and Beat the long tail both use one 8-GPU node). Running 1, 2, and 4 rollout replicas on 2 nodes gives the staleness-vs-replicas axis.

### D3. Bubble filling on real modern hardware with today's pipeline schedules

- **Source kind:** small-scale evaluation plus simulation (PipeFill L304).
- **Unanswered question:** PipeFill's claim of 45-63% higher GPU use at 8K GPUs comes from an event-driven simulator calibrated on V100s. Does the gain survive on real H100-class nodes, with interleaved or zero-bubble schedules that leave smaller, non-contiguous bubbles (which "PipeFill does not fill") and only ~25% of GPU memory for fill jobs?
- **Why scale-sensitive or open:** The bubble fraction grows with pipeline depth and shrinks with more microbatches. Stragglers at scale create extra, irregular bubbles (MegaScale L305; Attack of the Bubbles L323). FreeRide (L321) assumes "stable throughput and pattern", so irregular bubbles could make filling either harder or more valuable. PipeFill itself guesses that newer hardware with higher CPU-GPU bandwidth changes context-switch costs.
- **Follow-up searches run:**
  1. "filling pipeline-parallel training bubbles with side tasks real GPU cluster 2025 FreeRide OR bubble"
  2. "PipeFill follow-up bubble filling zero bubble pipeline H100 fill jobs 2025 2026"
  3. "harvest pipeline bubbles training job run inference or other work during bubbles real cluster evaluation 2026 arxiv"
- **Later work found:** FreeRide (4 GPUs), BubbleTea (EP serving bubbles, 4 A100), Attack of the Bubbles (removes straggler bubbles rather than filling them). **Verdict:** not answered. No real-hardware bubble filling beyond a few GPUs, and nothing on zero-bubble schedules.
- **Smallest hardware that keeps the phenomenon:** 1 node of 8 GPUs with PP=4 or 8 reproduces the bubbles and the fill-job interference. Scale effects (straggler bubbles, many DP replicas) need 2+ nodes or a simulator calibrated on that node.

### D4. Goodput-optimized cluster scheduling for RL post-training jobs (weak; mostly threatened)

- **Source kind:** simulation-only or small-scale scheduler evaluations (Sia L301: 44 physical GPUs, 64 simulated; Lucid L303: simulator; Pollux L302: 64 T4).
- **Unanswered question:** Do adaptive goodput schedulers help when jobs alternate between rollout and training phases?
- **Follow-up searches run:** "multi-tenant GPU cluster scheduler for RL post-training jobs co-locate rollout of multiple jobs 2025".
- **Later work found:** RollMux (L320): real 656-GPU testbed with a two-week production trace. The search also listed WEAVE (OSDI '26) and a NeurIPS 2026 time-slicing paper, both unopened. **Verdict:** largely answered at scale. What remains is narrow: Sia-style elastic resizing of RL jobs across heterogeneous GPU types.
- **Smallest hardware that keeps the phenomenon:** 2 nodes with two GPU types. A multi-job effect needs at least 2 concurrent jobs.

## Coverage

- **Opened:** arXiv HTML for HybridFlow, RLHFuse v3, StreamRL, AReaL (plus its appendix offset), RollPacker, Laminar (plus Appendix C), ByteRobust, MegaScale, PipeFill, DARTS, Beat the long tail, APRIL, StaleFlow, RollMux, FreeRide. PDFs extracted locally with pdftotext for Sia, Pollux, ASP and BiDiRL. Abstract pages for CTRL and BubbleTea. NSDI '26 page for Attack of the Bubbles. Lucid GitHub README. verl fully-async doc page (it only says the recipe moved; no ledger row).
- **Could not open or read fully:** the Lucid paper body (only the artifact repo, so its physical-evaluation status is unverified). The AReaL limitations appendix came back paraphrased plus a short verbatim excerpt. The DARTS limitations appendix and the StaleFlow future-work section fell past the fetch window. RollMux limitations past 100k chars.
- **Not opened (search-only):** WEAVE (OSDI '26), DORA (2604.26256), CoPRIS (2511.05589), SortedRL (2603.23414), SeamlessFlow (2508.11553), the NeurIPS 2026 multi-tenant time-slicing paper. None is in the ledger.
- **Venues:** each row uses only the venue shown on the opened page. RollPacker NSDI '26, RLHFuse NSDI '25, ByteRobust SOSP '25 and PipeFill MLSys 2025 appeared only in search listings, so their rows say arXiv.
