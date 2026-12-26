# R13 · T-04 GPU underutilization · 2026-12-25

Discovery. User requests all catalog lenses L-01 through L-17 plus instruction efficiency, critical path attribution, workload validity and counterfactual bounds. Target a reproducible systems paper or a master's thesis, provisionally one year. No experiments, paid resources or external changes. Independent discovery before prior record comparison.
## Lenses

The initial list follows step 3 of the research-gap-dossier skill.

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

Kstack d532e97177a6f41b6fd4725812a0520da4563c6a. Local sysctl reports Apple M5 and 16 GiB unified memory. No assured CUDA, private replay or cluster access. Require public inputs or explicit access contingencies. See frontier/initial.md for the prior-independent decomposition.

## Closeout · 26 December 2026

Discovery completed with one conditional measurement proposal, low gap confidence. See [prior records](prior.md), [coverage](coverage.md), [compute by candidate](proposals.md) and [decisions](decisions.tsv). User selected all catalog lenses. Additional perspectives are local to this record. M5 access is confirmed by local configuration. No private data, reserved CUDA hosts or multi-node access confirmed. The year is a planning assumption. No E record allocated.

|Lens coverage|Depth and evidence|Limit|
|---|---|---|
|01 checkpoint, 03 preemption, 14 fault tolerance|Detailed [L205][L214][L5]|Failure distributions and correlated resets unresolved|
|02 migration, 12 ownership, 15 topology|Migration and topology screened [L327][L421], ownership investigated [L37][L901]|No live failover validation|
|04 admission, 07 reservations, 13 queueing|Detailed [L3][L6][L7][L905][L919]|Healthy overload prevalence uncertain|
|05 cache, 06 disaggregation|Detailed [L2][L4][L9][L28]|No hardware calibration across engines|
|08 speculation, 09 stealing|Composition and hybrid work reviewed [L142][L32]. Generic stealing screened [L603]|No claim about arbitrary model migration|
|10 elasticity, 11 isolation|Detailed sharing [L141][L303][L314], role changes screened [L806]|Few direct multi-rack comparisons|
|16 hardware, 17 power|Detailed [L103][L301][L307], grid controls screened [L312]|Sparse non-NVIDIA and sustained on-device evidence|
|Additional perspectives|Instructions [L103], critical path [L27], workload validity [L521], counterfactual analysis [L518]|No fleet idle fraction or general hardware ranking|
