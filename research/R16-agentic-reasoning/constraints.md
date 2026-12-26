# R16 · Inference systems for reasoning and agentic workloads
2026-12-26 · T-07, focused investigation of the whole application. Research discovery only. No experiments, spending or allocation. Evaluate a one-year thesis as a planning assumption and larger research independently. No private trace or cluster access assumed.
User requests all relevant lenses. Select the entire catalog plus marginal answer value, external effects, causal replay and outcome accounting.
- L-01. Checkpoint/restart.
- L-02. Live migration.
- L-03. Preemption and recovery.
- L-04. Scheduling and admission control.
- L-05. Caching and memory hierarchy.
- L-06. Resource disaggregation.
- L-07. Leases and reservations.
- L-08. Speculative execution.
- L-09. Work stealing.
- L-10. Load balancing and elasticity.
- L-11. Isolation and multi-tenancy.
- L-12. Consistency and ownership transfer.
- L-13. Backpressure and queueing.
- L-14. Fault tolerance.
- L-15. Topology changes.
- L-16. Hardware-aware placement.
- L-17. Power/capacity constraints.

The local Apple M5 has 16 GiB (sysctl). Access to paired production data, accelerators and clusters is unconfirmed. Evaluate real model quality separately from fixed-work timing. R14 asked about hidden dependencies in released traces. Here even a perfectly observed graph can change. R12 examined missing batch feedback, a different observation problem. E06 and E07 motivate real arrivals and matched engine paths. See prior.md for all prior records. Kstack d532e97177a6f41b6fd4725812a0520da4563c6a.

Status and access are recorded in dossier.md. L-03/04/05/07/08/10/11/13/14/17 investigated through the branching, state, production, scheduling and economics matrices. L-01/12 cover application checkpoints and effects [L20] [L4021] [L5009]. L-02/06/09/15/16 checked more briefly through deployment changes [L2031], tiering [L15], stealing [L3002], changing fleet capacity [L7017] and heterogeneous placement [L3013]. No independent transport, live topology or migration protocol evaluation. See coverage.md.
