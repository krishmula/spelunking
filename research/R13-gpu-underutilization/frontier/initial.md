# Initial decomposition before prior records

Zhen et al. [survey](https://arxiv.org/pdf/2504.19720) Figs 3–5 and 7 split instance and cluster decisions, emerging workloads and cross-cutting issues. Extend below placement and above request completion. [PagedAttention](https://arxiv.org/pdf/2309.06180) Fig 18b connects allocation to working set. [Sarathi-Serve](https://arxiv.org/pdf/2403.02310) and [DistServe](https://arxiv.org/pdf/2401.09670) expose the same interference but spend different resources to control it. Compare against real engines.

1. Instruction issue, dependency chains, transaction size, grid shape and cache reuse. Which limit moves with arithmetic intensity?
2. Scheduling a forward pass. Who produces the next piece of runnable work? When can the host run ahead? Does a captured shape waste work?
3. Model state and phase. Capacity, bandwidth, data movement, stale or speculative work, mix versus separation.
4. Admission to completion. Demand, burst correlation, ready versus waiting, deadlines, fairness, retries, tools.
5. Replica and cluster. Critical rank, collective, placement, topology, ownership, failure, pooling, reserve.
6. Power and economics. Useful completions under a constraint, including service intentionally left in reserve.

For each, ask whether legal ready work fits the idle resource in time, survives interference and changes a request outcome. Count neither simultaneous stalls twice nor speculative work until accepted.
