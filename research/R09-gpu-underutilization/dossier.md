# GPU underutilization in LLM serving: no surviving gap

December 2, 2026 · R09 · Status: KILL (no survivor) · Gap confidence: medium for the kills

## Record and scope

- R09, topic T-04 GPU underutilization, scoped to LLM inference serving.
- Lenses selected by Claude (the user supplied none): L-04 scheduling and admission control, L-06 resource
  disaggregation, L-10 load balancing and elasticity, L-11 isolation and multi-tenancy, L-17 power/capacity
  constraints.
- Constraints: masters thesis, about 5-day topic blocks, MacBook Air M5 locally, single Colab GPU of unconfirmed type.
  The lab rule is that nothing runs before Krishna writes a prediction. This record ran no experiment.
- Prior records: R07 killed kernel-level request sorting. E00 measured 0.03 ms idle per decode step on Metal. Neither
  bears on CUDA serving.
- Coverage: 126 opened sources. Every lens was investigated. Training clusters, multi-node communication idle, and MoE
  expert imbalance were left out or only checked briefly (see `constraints.md`).
- Pass 2 ran on Claude Fable 5.1 and Claude Opus 5.5. The Codex reviewer failed at startup and Cursor is disabled, so
  no reviewer came from another model family (`pass2/panel.md`).

## Summary

In plain words, the easy kinds of GPU underuse in LLM serving are already measured, fixed, or shipping.

- **Waiting on the CPU.** GPUs no longer wait for the CPU between decode steps. Every major engine prepares the next
  step during the current one, and on one H100 the GPU waits for the host less than 1% of the time [L119] [L5].
- **Gaps between kernels.** These cost about 10% of a step at batch 8 and less at larger batches. A cheap launch
  feature, PDL, already recovers most of that [L119] [L120].
- **Sharing a GPU.** Running prefill and decode side by side on one GPU, mixing offline with online work, packing
  several models, and harvesting standby GPUs all have published systems. Several are in production [L117] [L28]
  [L21] [L42].
- **Power.** Lowering clocks for decode saves real energy only at small batch [L102] [L60].

No candidate survived. I am not recommending an experiment.

In precise terms: all eight candidates and both reformulations failed a rubric gate on fetched evidence. Seven failed
on "unanswered" and one on "meaningful upside" (C1). C2' also failed on upside, and C3' reduced to a comparison of two
published systems.

## What prior work already answers

| Question we asked | Answer | Source |
|---|---|---|
| Is GPU idle between decode steps still large in current engines? | No. Host stall is 0.4-0.7% of the step for Qwen3-8B on vLLM 0.30 on one H100, batch 1-64. Async scheduling covers structured outputs and EAGLE. | [L119] [L63] [L64] [L66] |
| Do kernel boundaries cost much at serving batch sizes? | 10.6% at batch 1, 10.1% at batch 8, 7.4% at batch 32, 6.0% at batch 64 (same setup). CUDA graphs plus PDL recover 98% of a megakernel at batch 1. | [L119] [L120] [L115] [L113] |
| Does prefill-decode SM multiplexing on one GPU beat chunked prefill? | Published on one H100 with Azure traces (up to 1.3x against an untuned budget). A vendor B200 test gives 8.9-14.1%. Adaptive chunking is a much stronger baseline than any fixed chunk. | [L117] [L123] [L124] [L118] |
| Can offline work fill idle step budget without hurting online latency? | Yes, with per-step admission. Shown by ConServe, Echo, OmniServe and HyGen, and in production with sub-ms preemption. | [L28] [L80] [L81] [L26] [L84] |
| Can standby or failover GPUs be harvested? | Alibaba SpotGPU does it at job level. Shadow engines remove most standby replicas, with 0.27 s wake. | [L42] [L88] [L90] |
| Which autoscaling signal wastes the fewest GPUs? | Compared head to head on production traces, with an oracle gap reported. | [L95] [L94] [L93] |
| Does lowering clocks save energy at production batch sizes? | Little. A static lock gets most of it, and per-batch selection adds about 6%. | [L102] [L103] [L60] |
| Which co-runner should share a GPU with a decoder? | A compute-bound one. JigSLO already places complementary instances on this basis. | [L106] [L35] [L33] |

## Evidence against the obvious framing

The headline fleet number, 6% median SM utilization for online inference with GPU memory 94% full [L42], suggests a
large opportunity. Three findings shrink it:

- **The idle counter misleads.** "SM activity" counts warps stalled on memory as active, so a busy-looking decode GPU
  can still be doing little useful work [L48].
- **Idle SMs are not recoverable time.** Once memory bandwidth is saturated, filling idle SMs adds nothing [L115].
- **The remaining loss is inside kernels.** Most of the gap to the weight-read floor is "kernel excess", about 13-14%
  of the step [L119]. Its causes are Hopper fragment fill and wave quantization [L126]. That is a kernel problem, not a
  scheduling or sharing problem.

## Experiments already run

None in this record. Pass 2 relied on a public measurement instead of a new one: the judge read
`results/cells.csv` from the decode-decoded repository [L119].

## Candidates considered

- **C1.** Residual host idle after async scheduling. Killed in pass 1 on oracle and simplicity: 2.6% idle at batch 1,
  and async already supports spec decode and structured outputs [L66] [L63] [L64].
- **C2 / C2'.** Kernel-boundary loss at batch 8-32 on NVIDIA. Killed in pass 2 on novelty, simplicity and oracle: a
  public sweep exists [L119], and PDL captures most of the gain [L120] [L115] [L122]. Both reviewers raised this
  independently.
- **C3 / C3'.** Intra-GPU PD multiplexing against a tuned aggregated baseline. Killed in pass 2 on combination:
  DuetServe [L117], MuxWise's tuned baseline [L118], and adaptive chunking [L124] leave only a re-benchmark of
  published systems. Both reviewers raised this independently.
- **C4.** Per-step cap for an offline tier. Killed on novelty [L28] [L80] [L81].
- **C5.** Harvesting standby replicas. Killed on novelty and adjacent work [L42] [L88] [L90].
- **C6.** Autoscaling signal against oracle. Killed on novelty [L95] [L94].
- **C7.** Clock lowering at production batch. Killed on novelty and simplicity [L102] [L103] [L104].
- **C8.** Pairing a decoder with a compute-bound co-runner. Killed on novelty [L106].

## Leads outside this run's lenses

These are not candidates and have no review behind them. Each would need its own R record.

1. **In-kernel decode inefficiency on Hopper (T-03).** Kernel excess is 13-14% of the step for an 8B model at batch
   1-64 [L119]. Fragment fill and wave quantization are its measured causes [L126]. Check kernel-selection and
   split-K work before treating this as open.
2. **Memory capacity as the root cause of compute idle (T-01).** The fleet trace pairs 94% memory use with 5% SM use
   [L42]. That points to KV and weight capacity, which R01 and R03 approached from other angles.
3. **Training-cluster and multi-node utilization.** Not covered here.

## Learning before implementation

No implementation is proposed. To check these kills yourself, read [L119]'s write-up and its `cells.csv` for one
model, then [L120]'s Part 2 on what megakernels actually buy, then DuetServe's §3 and §5 [L117]. Together they show
where decode time goes on an H100 and why sharing an SM-idle GPU recovers less than the idle number suggests.

## References

Every row cited here is in [ledger.tsv](ledger.tsv) with its URL, the date it was fetched, and a verbatim quote. Key
sources:

- [L119] Decode Decoded, A. Zhebrak, 2026.
- [L120] Together AI, "Last year we built megakernels. This year we deleted them", 2026.
- [L115] Understanding GPU Megakernels: Why Residency Can Mislead, arXiv 2611.00495, 2026.
- [L113] MegaOps, arXiv 2611.16248, 2026.
- [L117] DuetServe, arXiv 2511.04791v2, 2026.
- [L118] MuxWise, arXiv 2504.14489v3.
- [L124] SLOWeave, arXiv 2609.07883, 2026.
- [L123] TensorRT-LLM PR #9020.
- [L42] Heterogeneity at Hyperscale (Alibaba), 2026.
- [L126] Dissecting GPU Utilization for LLM Inference on Nvidia Hopper, arXiv 2609.12923, 2026.

[Candidate cards and both review passes](candidates.md) · [Scope and coverage](constraints.md) ·
[Decision trail](decisions.tsv) · [Pass 2 panel](pass2/panel.md)
