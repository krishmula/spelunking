# R18 · Distributed LLM inference and parallelism

2026-12-26 · T-08 · Review complete, two MEASURE-FIRST screens, low confidence. Independent repeat. Thesis or paper within an assumed year. Design only. No procurement, experiments or external changes. All catalog lenses requested. Also test failure domains and counterfactual identifiability (which interventions separate causes).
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
- L-18. Measurement boundaries and service objectives.
- L-19. Communication and computation overlap.
- L-20. Deployment economics.
- L-21. Work partitioning and layout choice.
- L-22. Replication and redundant computation to avoid communication.
- L-23. Capacity, compute, and bandwidth attribution.
- L-24. Critical-path attribution.

Apple M5, 16 GiB unified memory verified locally. No cluster allocation or private trace assumed. Require tokenized sessions with arrival order for C1 and per-layer expert demand, node mapping and failure telemetry for C2. Earlier records consulted after frontier/initial.md. R14's hidden dependency issue suggests testing trace resolution. R15's decoder fallback is distinct from loss of expert weights. R17's pilot map already flags broad scaling loss and gray failures. Neither generic claim is proposed here. See prior.md and coverage.md for detail. Kstack d532e97177a6f41b6fd4725812a0520da4563c6a.

[Coverage by all 24 lenses, exclusions and counts](coverage.md). [Previous work and access history](prior.md). After reviewing [L66], a token-bearing trace is necessary for live validation but aligned identities suffice for C1's local screen. Scope includes all systems regardless of local access. No bookings or runs.
