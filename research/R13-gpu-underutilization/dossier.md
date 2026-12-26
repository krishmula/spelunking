# R13 · When does an idle GPU resource cost a completed request?

26 December 2026 · T-04 GPU underutilization · **MEASURE-FIRST** · Low confidence in a distinct public gap

**No thesis winner yet.** One measurement question merits a cheap screen. Eleven other claims failed review. A useful finding independent of the shortlist is that the strongest evidence of stranded capacity can come from the workload on a different GPU [L901].

|Where to start|Records|
|---|---|
|Understand the topic|[Landscape](landscape.md) · [Comparisons](synthesis.md) · [Reading order](learning.md)|
|Audit the evidence|[Catalog](literature.tsv) · [Evaluation matrix](matrix.tsv) · [Author limits and future work](limitations.tsv) · [References](references.md)|
|Evaluate ideas|[All candidates and both reviews](candidates.md) · [Proposals](proposals.md) · [Decisions](decisions.tsv)|
|Check scope|[Coverage](coverage.md) · [Prior R and E records](prior.md) · [Constraints](constraints.md)|

## Record and scope

All 17 catalog lenses plus instruction efficiency, critical path, workload validity and counterfactual limits. Discovery spanned individual instructions through cluster power. Of 188 source-level paper families, 47 received targeted full-text review. The 909 automated literature leads overlap with these works. See the [count reconciliation](coverage.md). The project horizon is provisionally one year.

## Summary

A server can use the time before the next streamed token to process part of a waiting prompt. Some policies assume a larger piece always takes at least as long. GPUs can switch execution paths at particular sizes. The question is whether a smaller piece ever looks too slow while a larger one would fit, often enough to change service.

C1 isolates the cost of forcing measured latency into a nondecreasing table. Exact lookup over legal sizes is easy. The possible contribution is a reproducible estimate of when the simplification changes decisions and outcomes after tuning, including when it is harmless [L6][L910][L919].

## Recommendations

|Choice|Recommendation|
|---|---|
|Overall|Withhold. The only survivor lacks an empirical bound on recoverable goodput.|
|Available hardware|C1 path screen on the M5. A positive result concerns successive work in MLX-LM [L54].|
|Measurement|C1, comparing decisions on the same states and then measuring closed-loop service.|
|Larger hardware|No independent winner. A second generation of CUDA hardware would test C1 transfer. C2 already has a multi-node reproduction [L901].|
|High risk, high reward|None clears novelty and relevance together. C3 loses its assumed dependency under graph replay [L31].|

## Research question

Can retaining measured latency reversals improve compliant completions by at least 5% in held-out mixed traffic versus the strongest tuned monotone budget at equal profiling cost, without worse correctness, drops or class-level waits? No if larger safe choices are absent, tuning removes them or their service effect falls below the prespecified margin.

## Background

Each active stream consumes part of the time until the next delivery. A scheduler estimates how much prompt work fits in the remaining time. A cumulative maximum carries every earlier slow point into the rest of the table. If a later legal chunk actually runs faster, this conservative rule can leave useful prompt work waiting. Neither an isolated throughput dip nor a jump in absolute time proves that such a chunk exists. A **decrease in elapsed time across an actual deadline** is required.

## What prior work already answers

|Evidence|Established|Still needed|
|---|---|---|
|Sarathi-Serve [L3] §4.3|Tile boundaries matter. The 257-token case can be slower than 256.|A subsequent larger choice must be faster in absolute time.|
|SLOWeave [L6], SPEAR [L910], Reservoir [L919]|Monotone prediction or calibration supports efficient search under different contracts.|Raw safe choices and lost outcomes with the same contract.|
|VelServe [L7]|Reserve for tail error and pace joins.|Separate reserve sensitivity from table shape.|
|MLX [L50][L52][L902] and vLLM [L904]|Dispatch transitions have direct implementation remedies.|Evidence that tuning leaves a material service problem.|

## The gap

I found no direct measurement in the reviewed studies that isolates the end-to-end loss from enforcing monotonicity after matching legal shapes, timing data, error reserves and dispatch fixes. This is a gap in the evidence inspected. It does not establish that a new scheduling mechanism is needed.

## Why now

Recent quantized kernels change dispatch [L902]. Low-bit correction changes which layers run extra work [L910]. The assumption also appears in a recent cumulative deadline controller [L919]. These make it possible to compare several controller designs while holding the action set constant.

## Hypotheses

1. Only some dispatch transitions survive attention, sampling and synchronization in the complete path.
2. Only some surviving reversals change a legal decision under real slack.
3. Changed decisions help completed requests only if prompt work is waiting and extra KV pressure does not erase the gain.

## Evidence against

Every reviewer challenged the value of lookup itself. An aligned grid or kernel fix may eliminate the entire effect. A deadline reserve may skip every affected choice. Queueing can reverse local improvements. [L142] illustrates why combined optimizations need a service test. [Detailed rulings](candidates.md) distinguish these objections from evidence against C2 and C3.

## Experiments already run

No R13 experiment ran. E01 was planned only. E07's earlier reversal disappeared under matched attention paths, and E06 did not sustain the scripted result on held-out arrivals. These are design warnings, not evidence for C1. See [prior records](prior.md).

## Validation plan

Map real legal choices, then compare paired timing tables. Stop if no robust deadline crossing persists after dispatch tuning. If crossings survive, replay the same offered demand and measure class-level waiting and joint goodput. The [protocol](proposals.md) and [decision trail](decisions.tsv) predeclare gates. No implementation or E record was created.

## Compute requirements

The 16 GiB M5 can screen shape effects. A mixed CUDA claim requires a real CUDA serving path, provisionally one H100 80 GB and a separate A100 for transfer. No cluster required for C1. Access is unconfirmed. Budget about two device-hours for a small pilot and 40 per backend for a reduced service grid before tuning or expansion. These are planning estimates, not benchmarks.

## Learning before implementation

Follow the [reading order](learning.md). In particular distinguish per-request TPOT, individual visible gaps and cumulative deadlines. A better result under a looser contract cannot answer C1.

## Evaluation plan

Start with Qwen3-4B locally, then Qwen3-8B W4 and BF16 on vLLM. Pair tuned static, monotone, aligned, exhaustive, tail-calibrated and direct kernel controls. Hold token trajectories fixed for timing attribution. Confirm natural completion and quality separately. Use real token sequences, burst timing, near-saturation and overload controls [L518][L521]. Full design and stopping criteria are in [proposals](proposals.md).

## Plan

Month 1 establishes whether any relevant decision changes and whether CUDA access exists. Months 2–3 test service relevance. Stop if the predeclared effect is ruled out. Months 4–7 check prediction across devices and traffic. Months 8–10 freeze a reproduction package and request independent replication. Months 11–12 write only the claim supported by the held-out results.

## Risks and threats

Dispatch updates can remove the effect. Freeze the original version and compare current releases. If access is limited to Metal, narrow the claim to that execution path. If the finding is a single bug or trace artifact, stop. A transferable negative result would be more useful than preserving a weak scheduler idea.

## Candidates considered

C2 reproduces a documented pinning problem [L901]. C3 assumes a host launch already removed by [L31]. C4–C12 cover adaptive chunks, pool lending, session collapse, pipeline scheduling, failure recovery, bandwidth sharing, storage paths, thermal routing and tokenization. Each is rejected against direct evidence in the [inventory](candidates.md).

## References

[Linked source index](references.md) · [Ledger with verbatim passages and claim boundaries](ledger.tsv) · [Specialist ID crosswalk](frontier/keys.tsv)
