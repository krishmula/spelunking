# Does splitting one GPU between prefill and decode still win once the disaggregated pool is tuned?

December 2, 2026 · R08-C4' · MEASURE-FIRST · Gap confidence: medium

## Record and scope

R08, topic T-04 GPU underutilization. Lenses L-04, L-06, L-10, L-11, L-16 and L-17, selected by us. Krishna supplied the topic and the method: mine papers for future work the authors named, limitations they stated, and evaluations too small for a scale-sensitive claim. Coverage was six sweeps of about 75 papers plus follow-ups. These were GPU sharing, prefill/decode serving, kernels and overlap, training and RL, traces and power, and multi-model serving. The full coverage table is in [constraints.md](constraints.md). Pass 2 ran on Fable 5.1, GPT-6.1 Sol and Opus 5.5. Grok 4.7 failed on a usage limit. R07 covered FlashAttention, FlashInfer and POD-Attention, so R08 skipped them. No experiments ran.

**What the scale audit found.** Most LLM-serving mechanisms in the sample were evaluated on one node of 8 GPUs or fewer, with Poisson or scaled-Poisson arrivals. Many seeds still failed, for three reasons. Later work had already done the scaled evaluation: the prefill/decode ratio question [L115] [L116] [L118], RL cluster scheduling [L320], and adapter-affinity routing, which now ships [L714]. A 2025-2026 paper had done the named future work: per-iteration clock control [L801] and wall-clock time to reward in RL [L655] [L656]. Or the oracle bound was too small: bubble filling [L660] [L661] and live congestion signals [L804]. The seeds that survive are comparisons the original papers set up against a weak baseline.

## Summary

Several 2025-2026 systems split one GPU's SMs between prefill and decode. They report large goodput wins over prefill/decode disaggregation. In every evaluation found, the disaggregated baseline uses a fixed 1:1 split of GPUs [L805] [L813]. Meanwhile, disaggregated pools learned to pick and adapt their ratio: in one case 2x better goodput than the best static deployment [L815], plus a closed-form optimal ratio [L816] and live role switching in SGLang [L812]. Nobody has run the two against each other with the pool tuned. MuxWise attributes its win to a larger KV pool and to removing the idleness of a static split [L805]. Ratio tuning removes only the idleness. The first experiment uses one GPU to test whether a tuned pool or plain replicas could close the gap.

Precisely: at TP=1, compare SLO goodput per GPU of intra-GPU prefill/decode multiplexing against the best static, adaptive and replicated alternatives on real arrival traces. Then attribute any remaining gap to KV capacity or to phase idleness.

## Research question

Does intra-GPU prefill/decode splitting (SGLang PD-Multiplexing or MuxWise style) deliver at least 10% more SLO goodput per GPU than three alternatives under BurstGPT and ServeGen arrivals, while keeping p99 TTFT no worse? The alternatives are the best static xP:yD disaggregated pool chosen per trace, an adaptive pool (Dynamo Planner or FluidPD style), and plain replicas with chunked prefill. The setting is an 8B model at TP=1 on 8 GPUs.

The answer is "no" if any of the three alternatives comes within 10% on both traces. The 10% margin is a project heuristic.

## Background

**Disaggregation.** A prefill GPU builds a request's KV cache and sends it to a decode GPU [L102] [L103]. Each pool runs one phase, so neither phase stalls the other. A pool of n GPUs must choose how many go to prefill. When the traffic mix moves, one side idles. The best ratio follows from per-request prefill cost and per-token decode cost [L816]. Planners and runtime role switching adapt it [L815] [L812] [L806].

**Intra-GPU splitting.** One GPU runs both phases at once. Green contexts or MPS give each phase a share of the SMs [L108] [L109] [L123]. Memory bandwidth is not partitioned [L25]. No KV moves between GPUs, and the whole GPU memory serves one KV pool.

**Unresolved question.** The published wins compare against fixed 1:1 pools [L805] [L813]. MuxWise names two sources for its win [L805]. A tuned pool removes one of them. How much of the win survives, and which source carries it, is unmeasured.

## What prior work already answers

| Work | What it solves | What it leaves open | Source |
|---|---|---|---|
| MuxWise (ASPLOS '26) | Intra-GPU multiplexing beats fixed 1:1 SGLang-PD on 8 GPUs | Tuned or adaptive ratio | [L805] |
| ExpertPlex | PDMux beats 1P1D PDD by about 1.4x on MoE | PDD ratio is fixed at 1P1D | [L813] |
| semi-PD, Bullet, Nexus, DuetServe | SM-split designs on one node, Poisson arrivals | Pool-level comparison | [L108] [L109] [L110] [L111] |
| FluidPD | Elastic pool against the best static split per load | Never runs an SM-split arm | [L806] |
| NVIDIA MLSys '26 | Planner beats the best static deployment by 2x | No SM-split arm | [L815] |
| Analytical provisioning | Closed-form optimal P:D ratio | No colocation comparison | [L816] |
| DecompBench | Plain replicas have the lowest latency for short chat on 4 A100 | No SM-split arm; latency, not SLO goodput | [L814] |

## The gap

I did not find public work that compares intra-GPU prefill/decode splitting against a tuned or adaptive disaggregated pool, or that separates the KV-pool effect from the idleness effect. The closest threats are FluidPD [L806], which is one baseline away, the llm-d RFC on mixed layouts [L817], and SGLang's merged role switching [L812].

## Why now

Green-context SM splits landed in SGLang in 2025 [L123]. Runtime P:D role switching merged in September 2026 [L812]. Planners that tune the ratio ship in Dynamo [L124] [L815]. Both sides became adaptive within a year, but they have only been compared in static form.

## Hypotheses

1. A per-trace best static ratio closes part of the gap to intra-GPU splitting at TP=1, because removed idleness was one of the two claimed sources [L805].
2. The remaining gap tracks KV capacity. With KV capacity matched, the gap falls below 10%.
3. On bursty real traces, plain replicas with chunked prefill come within 10% of both, at 8B and TP=1 [L814].

If hypothesis 1 fails, intra-GPU splitting wins outright and the result is predictable. If hypotheses 2 and 3 hold, the claim of these papers is mostly a KV-capacity effect.

## Evidence against

- **Benchmark, not mechanism** (all three reviewers). This stands. The contribution is an explanation of where the win comes from. A thesis would need a mechanism on top, such as a router that picks split or pool per traffic regime.
- **Predictable outcome** (Opus). MuxWise's margins (1.3x on 8B, 1.62x on 70B) may be too large for ratio tuning to recover, and the "yes" would then be unsurprising. The one-GPU screen tests this before any 8-GPU spend.
- **TP=1 changes the mechanism** (Opus, GPT). The papers' biggest wins are at TP=4 or TP=8, where the KV-pool argument is strongest. A TP=1 result cannot overturn TP=4 claims. This scope limit stands.
- **Plain replication may beat both** [L814]. It is included as a baseline.
- **Scoop.** FluidPD, llm-d and SGLang are each one step away [L806] [L817] [L812].

## Experiments already run

None. All kills came from the literature:

| Candidate | What killed it |
|---|---|
| C5 RL time-to-reward | Already measured [L655] [L656] |
| C6 bubble filling | Oracle about 7%, below the 10% target [L660] [L661] |
| C8' per-step clocks | AdaptShift [L801] |
| C3' live congestion | Simulated residual too small [L804] |

## Validation plan

**S1. One-GPU oracle screen.** At TP=1, an 8-GPU intra-GPU split pool is 8 independent instances behind a router. Its per-GPU goodput can therefore be measured on one GPU.

1. Pin SGLang and the model (Qwen3-8B or Llama-3.1-8B in BF16). Fix the SLO: p99 TTFT ≤ 1 s and p99 TPOT ≤ 50 ms. The SLO is a heuristic; record it before running.
2. On one 80 GB GPU, measure SLO goodput per GPU for:
   - PD multiplexing;
   - plain serving with chunked prefill (the replica baseline);
   - prefill-only capacity and decode-only capacity profiles.
   Drive each with BurstGPT and ServeGen arrivals, scaled to one GPU's share of an 8-GPU pool.
3. Compute an optimistic disaggregated bound for 8 GPUs: the best integer xP:yD from the profiles [L816], with free KV transfer. This bound favors disaggregation.
4. Repeat PD multiplexing with KV capacity capped to what a decode GPU in the best split would have. This separates the two sources.

Fixed conditions (logged in `decisions.tsv`, 2026-12-02T15:45; heuristics):
- **KILL** if measured replication is within 10% of PD multiplexing on both traces.
- **PIVOT** if PD multiplexing beats even the optimistic disaggregated bound by at least 10% on both traces. The answer is then "yes" and predictable. Write it up as a short result and stop.
- **Otherwise** run S2.

**S2. Decisive 8-GPU test.** Use one 8-GPU node and run real pools behind the same router: PD multiplexing ×8, the best static xP:yD, an adaptive pool (Dynamo Planner or SGLang role switching), and 8 replicas. Use the same traces and the same SLO.
- **GO** if PD multiplexing is at least 10% better than all three on both traces, with p99 TTFT no worse.
- **PIVOT** to a KV-pool question if the gap falls under 10% once KV capacity is matched.
- **KILL** if any baseline is within 10% on both traces.

**What these cannot support.** TP=4/8 conclusions, MoE models, and multi-node pools where KV crosses a network. Apply the benchmark-checklist skill before reporting any number.

## Compute requirements

- **Readiness.** Blocked on compute for both stages.
- **Blocker.** S1 needs a CUDA GPU with green-context support (CUDA 12.4+ and a recent driver) and about 80 GB for an 8B model with a useful KV pool. Colab's GPU type and driver are not guaranteed. The Mac cannot run green contexts or SGLang PD multiplexing.
- **Local screening.** Trace preparation and the closed-form ratio calculation only.
- **Ideal.** S1: one H100 80 GB. S2: one 8×H100 NVLink node.
- **Lower-resource option.** S1 on an A100 40 GB with a 3B-4B model keeps the comparison but shrinks the KV-pool effect, which is one of the two sources under test.
- **Estimate (heuristic).** S1 about 10-15 GPU-hours. S2 about 40-80 GPU-hours. Profiling and trace preparation add wall time.
- **Access.** Colab confirmed but GPU type uncertain. Next action: run `nvidia-smi` and a CUDA green-context smoke test on a Colab A100 or H100 session. For S2, get a quote for a rented 8-GPU node. Do not book it without approval.

## Learning before implementation

- Read MuxWise §4 [L805] and the LMSYS PD-Multiplexing post [L123] to understand how the SM split is chosen per step.
- Read the closed-form ratio derivation [L816] and FluidPD's best-static-split method [L806].
- Before running S1, write down the goodput you expect for each arm (lab rule: prediction first).
- Open doubt: does SGLang's PD multiplexing at TP=1 still use green contexts, or does it fall back to a time split? Check the pinned code before timing it.

## Evaluation plan

- **Baselines.** Best static xP:yD, an adaptive pool, and plain replicas with chunked prefill.
- **Workloads.** BurstGPT [L404] and ServeGen [L405] arrivals.
- **Metrics.** SLO goodput per GPU, p99 TTFT, p99 TPOT, and KV capacity used.
- **Scale.** The final claim is scoped to an 8B model at TP=1 on one node.

## Plan

| Weeks | Work | Decision |
|---|---|---|
| 1 | GPU access, green-context smoke test, traces | Can S1 run? |
| 2-3 | S1 screen | KILL, PIVOT or S2 |
| 4-6 | S2 on 8 GPUs if justified | GO, PIVOT or KILL |
| After GO | Build a regime-aware router that picks split or pool by traffic mix, and evaluate it against the three baselines | Thesis core |

## Risks and threats

- **Scoop by FluidPD, llm-d or SGLang** [L806] [L817] [L812]. Response: narrow to the attribution of the two sources, which none of them states.
- **Predictable "yes"** from S1. Response: write it up and stop. C2' becomes the next candidate.
- **No 8-GPU access.** Response: S1 alone supports a scoped one-GPU-equivalent claim at TP=1.

## Candidates considered

- **C2'. Spatial harvesting on tensor-parallel ranks.** MEASURE-FIRST and runner-up. GPT ranked it first. Skew is real [L819] [L821], but adjacent primitives exist [L803] [L820] and node-wide gating is strong [L20]. Its oracle test is preregistered and needs 4-8 GPUs.
- **C1, C1'. Multi-tenant interference prediction.** Killed on Simplicity and Oracle [L807] [L822].
- **C3, C3'. KV transfer congestion.** Killed on Oracle and Scoop [L804] [L617].
- **C5. RL time-to-reward.** Killed on Novelty [L655] [L656].
- **C6. Bubble filling.** Killed on Oracle [L660] [L661].
- **C7, C7'. GPU activity counters under TP.** Killed on Relevance [L818] [L665] [L667].
- **C8, C8'. Power and clock control under chunked prefill.** Killed on Novelty [L801] [L823].
- **C9. Concurrent cold starts.** Killed on Simplicity: the cost is CPU-side setup [L706] [L710].
- **C10. Multi-LoRA routing.** Killed on Adjacent work: affinity routing ships [L714].
- **Fourteen more seeds** were dropped before they became cards (see [candidates.md](candidates.md)).

## References

All sources are in [ledger.tsv](ledger.tsv), with URLs and verbatim quotes. Main sources:
- [L805] MuxWise, ASPLOS '26.
- [L806] FluidPD, 2026.
- [L812] SGLang PR #28403.
- [L813] ExpertPlex, 2026.
- [L814] When Does Decomposition Help?, 2026.
- [L815] A Pragmatic Exploration of Prefill-Decode Disaggregation, MLSys 2026.
- [L816] Analytical Modeling and Optimal GPU Provisioning, 2026.
- [L817] llm-d RFC #2699.
- [L404] BurstGPT.
- [L405] ServeGen.
- [L108] [L109] [L110] [L111] [L123] SM-split systems.
- [L102] [L103] DistServe and Splitwise.
- [L801] [L804] [L807] Sources behind the main kills.

Supporting reviews: [pass1/](pass1/) and the pass-2 panel synthesis in [candidates.md](candidates.md). Decision trail: [decisions.tsv](decisions.tsv).
