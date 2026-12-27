# R15 | T-06 Disaggregated inference and resource disaggregation

Started 2026-12-26. Research only. Aim for a publishable systems result or a master's thesis. Use a year as a planning assumption. No experiments, bookings or external changes. Apple M5 with 16 GiB verified locally via sysctl. No confirmed cluster, fault logs or production traces with transfer timing. Keep resource access separate from merit.

The user requested all relevant lenses and additions. Selected before generating candidates, from the project catalog.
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

## Scope of evidence

Kstack d532e97177a6f41b6fd4725812a0520da4563c6a. [Prior work](prior.md) records local history. Independent initial passes covered stage separation, model cuts, memory and operational failure. No private provider data. Source IDs are local to R15.

* Investigated L-01, L-03, L-07, L-12, L-14 through checkpoints, leases, loss and restoration [L1] [L32] [L33] [L39] [L49] [L66]. Simultaneous failures and precise deployment prevalence remain unknown.
* Investigated L-04 through L-06, L-10, L-13 and L-16 through the three specialist maps and [L30] [L34] [L105] [L108] [L112] [L302]. Cross-provider placement data are thin.
* Investigated L-08 and L-19 for pooled speculation, streaming and expert synchronization [L35] [L205] [L213] [L318]. Checked L-02, L-09, L-11, L-15 through migration, suffix stealing, isolation and topology changes [L13] [L54] [L108] [L206] [L347]. No physical security audit or live fault injection.
* Investigated L-17, L-18 and L-20 through budget, power, metric and pricing comparisons [L58] [L66] [L101] [L106] [L110] [L116]. Real purchase contracts, switch power and fleet incident rates were unavailable.

Later catalog additions applied in synthesis and final review, after the initial 20 lenses.
- L-21. Work partitioning and layout choice [L108] [L109].
- L-22. Replication and redundant computation to avoid communication [L32] [L318].
- L-23. Capacity, compute, and bandwidth attribution [L116] [L513].
- L-24. Critical-path attribution [L37] [L542].

All four investigated through work already in scope. See [coverage](coverage.md) and [panel outcomes](pass2/review.md).
