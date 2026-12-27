# How much could switching GPU layouts ever win on real traffic?

2026-12-26 · Status: MEASURE-FIRST · Gap confidence: medium

## Record and scope

R17, topic T-08 (distributed inference and parallelism), candidate C02'''. Main lenses: L-15 topology changes, L-10 load balancing and elasticity, L-04 scheduling. All 24 catalog lenses were in scope. Coverage by lens and constraints are in [constraints.md](constraints.md). Relevant earlier work: R10-C15 parked live topology changes because it lacked a real trace and a bound. This card works on the bound.

We opened 728 sources, 249 in depth. Another 1,809 matching papers were found and not opened. See [coverage.md](coverage.md). The other two survivors are in [proposals.md](proposals.md).

## Summary

Engines can now change how a model is split across GPUs while it serves. Tensor parallelism (TP) makes one fast group, and replicas make several independent copies. Each published switching system shows a gain on short or synthetic traffic. We found no source that says what the best possible switcher could gain over hours of public traffic, against a fixed mix of layouts with good routing. The plan is to compute an upper bound that no policy can beat. The first experiment checks on a laptop whether that bound is tight enough to be useful.

In one sentence: compute a proven upper bound on the share of requests that layout switching could serve within TTFT and TPOT targets, and use it to say at which fleet sizes switching cannot pay.

## Research question

On contiguous public traffic and a fixed set of GPUs, can any switching policy raise the share of requests that meet both TTFT and TPOT targets by at least 5 percentage points over the best simple rival, after paying for its pauses?

The answer is "no" for a fleet size if a proven upper bound is less than 5 points above the best rival in every cell of a grid fixed in advance.

## Background

TP splits each weight matrix across GPUs. Every GPU works on every token, so one request runs faster, but the GPUs must exchange results in every layer. Replicas exchange nothing and serve more requests at once, but each holds a full copy of the weights, which leaves less room for KV.

A switching system watches load. When it crosses a threshold, the system pauses, regroups the GPUs, puts resident KV where the new layout needs it, and continues. One MoE system does this in 0.2 to 0.4 s between decode steps [L3]. Another avoids moving KV by reinterpreting it in place [L381]. A request's output must not change or lose tokens because of the switch.

There is a way to get some of this without switching: keep several layouts running and route each request to the one that suits it [L627].

What is not known is the size of the prize. A switcher that captures all of a 2-point gain is not worth deploying. One that captures half of a 20-point gain is.

## What prior work already answers

| Work | What it solves | What it leaves open | Source |
|---|---|---|---|
| Moebius | Fast in-place switching between TP and expert parallelism | How far its threshold policy is from the best | [L3] |
| Nitsum | Full-knowledge switching beats fixed layouts by 23 to 29% over ten minutes. Switching adds 18.9% goodput on 8 GPUs | Hours of traffic, a proven bound | [L380][L723] |
| Flying Serving | Switching TP and replicas without moving KV | Contiguous public traffic | [L381] |
| OrionInfer | Switching combined with request migration | An upper bound | [L710] |
| ATP | Routing among fixed layouts beats a tuned fixed setup by 1.82x on average | How that compares with ideal switching | [L627] |
| Shen et al. | A provable bound for policies that switch configurations | LLM traces, latency targets, resident KV | [L680] |
| Dynamic placement | Costed hindsight placement on public traces | Layout changes within one model, per-request targets | [L625] |
| AMD student project | About 15% over the best fixed shape, in simulation | Proof, targets, a mixed rival | [L722] |

## The gap

We did not find public work that gives an upper bound on requests served within TTFT and TPOT targets when one model's layout can change, over contiguous hours of public traffic, with pauses charged. The closest threats are [L680], which has a bound but not these limits, and [L380], which has a full-knowledge comparison but only ten minutes and no proof.

## Why now

- Switch pauses fell from 13 to 133 s for a rebuild to under half a second [L3].
- A one-year public trace with 6.1 billion requests became available [L683][L695].
- At least six switching systems appeared in 2026, and a non-switching rival arrived in November [L627].

## Hypotheses

1. The bound exceeds 5 points for one to a few groups of GPUs near the load where layouts cross. It would show as a band of cells around that load.
2. The bound falls below 5 points once the fleet can dedicate whole groups to each layout. It would show as the band vanishing by 16 groups.
3. ATP-style routing over a fixed mix takes a large part of the gain credited to switching. It would show as a much smaller gap against that rival than against one fixed layout.

## Evidence against

- **The bound may be too loose.** Both confirmation reviewers named this first. In a neighboring problem with switching delays, the natural relaxation can be arbitrarily loose [L713]. Still open, and it is the first test.
- **A "no" everywhere is unlikely.** Measured gains on 8 GPUs are already 18.9% in goodput [L723]. Answered by stating the result per fleet size.
- **Bounds with switching costs are known theory** [L680][L724]. Answered in part. The contribution is the model of LLM serving, the measured pauses and the map, not the idea of a bound.
- **Fleet traffic may still swing together.** Many replicas do not smooth a daily cycle. Still open, tested by using real windows and not independent samples.
- **Speed ratios do not limit the answer.** With one layout 1.5 times faster in its regime and work split 50/50, free switching adds at most 25% throughput (calc). But a small speedup can carry many requests across a deadline, so this does not cap the share served in time.

## Experiments already run

None. The user asked for designs only. All numbers here come from sources or arithmetic in [tools/bounds.py](tools/bounds.py).

## Validation plan

**First test: is the bound tight?** Laptop only.

1. Write the model of a legal schedule and prove each relaxation only adds schedules.
2. Solve tiny cases exactly. The bound must never be below the exact optimum. Include requests that arrive just before a switch.
3. Take one contiguous hour from the public trace. For each fixed layout, compare the bound with a replay.

| Result | Condition | Action |
|---|---|---|
| GO | Slack of 2 points or less in at least 80% of cells where the best rival serves 20 to 95% in time | Build the full map |
| Tighten | Between | At most two more weeks |
| PIVOT | 3 points or more in over half of those cells after tightening | Move to C01''' |
| KILL | A source with the same bound appears, or no usable cell lies below 95% for the best rival | Stop |

All thresholds are heuristics. "GO" here means continue to the map, and the card can only be called GO after that.

**Second test: the map.** Add switching with pauses of 0, 0.015, 0.3, 5 and 60 s, and fleets of 1, 4 and 16 groups of four GPUs. Where the bound clears 5 points, search for a real schedule that also does.

**What needs GPUs.** Step times for each layout over batch size and KV length, mixed prefill and decode batches, and real switch pauses.

**What the measurements cannot show.** The result covers the declared engine, layouts and measured rates. It does not cover hardware or engines we did not measure. The trace records requests after routing, so its start times only stand in for arrivals. It has no record of KV use.

## Compute requirements

- **Readiness:** the first test is ready. GPU calibration is not confirmed.
- **Blocker:** the DeltaAI balance was about 36 GPU-hours on 2026-12-07 and has not been rechecked.
- **Local screening:** M5 with 16 GiB. The full trace is 91 GB, so read only the columns and hours needed. One hour in 15 ms slots is 240,000 slots (calc), too many for a simple program per request and slot. Merge quiet periods.
- **Ideal:** one node with four GH200 GPUs, every pair joined by NVLink [L616], for 7 to 10 GPU-hours (estimate).
- **Lower-resource alternative:** two GPUs, or published pauses and a step-time model. Two GPUs lose mixed fleets. A step-time model makes the result conditional on its error.
- **Access path:** recheck the DeltaAI balance before the second test. Nothing has been booked.

## Learning before implementation

- How TP and replicas trade speed against KV room: [L88], [L87].
- How a live switch works and what it moves: [L3], [L381].
- Why the best layout per window is not a bound: "Traps to avoid" in [proposals.md](proposals.md).
- What a relaxation and a solver's proven bound are. [L680] is the closest example.
- [reading.md](reading.md) gives the full order.

## Evaluation plan

- **Strongest public rival:** ATP-style routing over fixed layouts [L627]. If its code is not available, rebuild the routing rule and say so.
- **Strongest simple rivals:** the best fixed mix of layouts, a tuned threshold with a cooldown [L3], and one spare group.
- **Workloads:** contiguous hours from [L683], chosen before looking at results, and a second public trace.
- **Metrics:** share of requests meeting both targets, slack, number of switches. Also the highest load with 90% in time.
- **Targets:** three TTFT and TPOT pairs fixed in advance, from tight to loose.
- **Scale of the claim:** up to 64 GPUs in replay, four on real hardware.

## Plan

| Weeks | Work | Decision at the end |
|---|---|---|
| 1 to 4 | Model, proof, tiny exact cases, slack on one hour. The same replay gives C01''' its first number | Continue, tighten, or move to C01''' |
| 5 to 8 | Rivals, including routing over a mix | Is the best rival below 95% in enough cells? |
| 9 to 14 | Step times and pauses on one node | Do measured rates change the slack result? |
| 15 to 26 | Full map over fleet size, load and pause | "No", "yes" or "undecided" by fleet size |
| 27 to 38 | If "yes", a policy that approaches the bound. If "no", test published switchers against it | Paper shape |
| 39 to 52 | Second trace, writing, release | Submit |

One year is a planning assumption.

## Risks and threats

- **Overtaken:** medium. [L722] and [L680] are nearby. Repeat the search before the map and before submission.
- **Loose bound:** the main risk. Fall back to C01''', which uses the same replay.
- **Scale:** the fleet result rests on replay. Say so in the claim.
- **Feasibility:** if GPU time is not available, publish the bound with measured pauses from papers and a sensitivity range.

## Candidates considered

- C01''': separate KV pools and migration. Survives, ranked second.
- C11''': choosing layouts across nodes. Survives, blocked on compute, ranked third.
- C03, C04, C05, C06, C07, C09, C10, C13, C14, C16, C18: rejected.
- C08, C12, C15, C17: set aside.

The question and the evidence that ended each one are in [rejected.md](rejected.md).

## References

- [L3] Shaoyu Wang, Yizhuo Liang, Jaeyong Song, Seo Jin Park, et al. "Moebius: Serving Mixture-of-Expert Models with Seamless Runtime Parallelism Switch". arXiv, 2026. https://arxiv.org/abs/2606.26607
- [L87] Cyril Y. He, Wei Xu, Alan Zhao. "Scaling LLM Inference Beyond Amdahl's Limits via Eliminating Non-Scalable Overheads". arXiv, 2026. https://arxiv.org/abs/2606.01927
- [L88] Moiz Arif, Avinash Maurya, et al. "Understanding Inference Scaling for LLMs: Bottlenecks, Trade-offs, and Performance Principles". arXiv, 2026. https://arxiv.org/abs/2605.19775
- [L380] Vikranth Srivatsa, Zijian He, Pu Guo, Dongming Li, Yiying Zhang. "Nitsum: Serving Tiered LLM Requests with Adaptive Tensor Parallelism". arXiv, 2026. https://arxiv.org/abs/2605.05467
- [L381] Gao, Yin, Wang, Dong. "FLYING SERVING: On-the-Fly Parallelism Switching for Large Language Model Serving". arXiv , 2026. https://arxiv.org/abs/2602.22593
- [L616] NCSA. "DeltaAI System Architecture". NCSA DeltaAI User Documentation, 2026. https://docs.ncsa.illinois.edu/systems/deltaai/en/latest/user-guide/architecture.html
- [L625] Jiaming Cheng, Duong Tung Nguyen. "Dynamic Model Placement for Edge LLM Inference: Benefits and Operating Limits". arXiv, 2026. https://arxiv.org/abs/2612.19725
- [L627] Yinhe Chen, Dongqi Tian, Youhui Bai, et al. "ATP: Workload-Adaptive Scheduling for Goodput-Optimized Tensor-Parallel LLM Serving with PD Disaggregation". ATC 2026, 2026. https://dl.acm.org/doi/pdf/10.1145/3828523.3857038
- [L680] Owen Shen et al. "A Two-Layer Framework for Joint Online Configuration Selection and Admission Control". arXiv, 2026. https://arxiv.org/abs/2602.07663
- [L683] HarvardMadSys. "chutes_workload: one-year LLM serving trace from Chutes". GitHub, 2026. https://github.com/HarvardMadSys/chutes_workload
- [L695] William Nixon et al. "A Year in LLM Serving: Workload Evolution, Caching and Load-Balancing". arXiv, 2026. https://arxiv.org/abs/2608.13573
- [L710] Feng, Yang, Huang et al. "OrionInfer: Low-Overhead Parallelism Switching and Live Migration for Efficient LLM Serving". KDD 2026, 2026. https://dl.acm.org/doi/pdf/10.1145/3770855.3817626
- [L713] Schwartz, Singh, Yazdanbod. "Online and Offline Algorithms for Circuit Switch Scheduling". FSTTCS 2019, 2019. https://doi.org/10.4230/lipics.fsttcs.2019.27
- [L722] Alice Chua et al. "Adaptive Multi-Node GPU Reconfiguration for LLM Inference Serving". AMD-sponsored student project summary, not stated. https://assets.swoogo.com/uploads/7907950-0d89fa6a1a89367f836d5b8e5c648a11.pdf
- [L723] WukLab. "Nitsum (project blog)". blog, 2026. https://mlsys.wuklab.io/posts/nitsum/
- [L724] Zhiyi Huang et al. "Mixture-of-Experts Serving". arXiv, 2026. https://arxiv.org/abs/2607.17880
