# R11 | 2026-12-25 | Discovery

T-01 KV cache optimization and T-02 speculative decoding optimization. The headline and specific scope differ. Retain both in full, with a separate intersection. Publication or master's thesis, assumed one year, first screen within one month. No experiments, purchases, access requests or E record. Evidence from public sources only. Separate research merit from access. Start independent searches before reviewing old ideas.

## Selected lenses

All catalog lenses requested, plus distribution fidelity, workload drift, client-visible delivery and measurement validity.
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

R09 records an M5 MacBook Air with 16 GB and access to one variable Colab GPU. Assume neither a specific GPU nor power counters. Multi-GPU access unconfirmed. R04 already attacked soft draft state, R06 output batching and clocks, E07 identified an attention-path confound. R10 is concurrent discovery. See prior.md for full reconciliation.

## Lens coverage and status

Discovery and independent review complete for the recorded set. Search remains open beyond it. No GO.

|Lens|Depth and evidence|
|---|---|
|L-01|Brief. Recurrent checkpoints [L51] and continuation [L34]. Durable recovery untested.|
|L-02|Brief. Pooled migration [L313] and timing [L450].|
|L-03|Investigated. Refill, preemption boundary [L309] [L484].|
|L-04|Investigated. Budgets, admission and workflows [L315] [L157].|
|L-05|Investigated. KV map, [L5] [L209].|
|L-06|Investigated. Phase splitting and overlap [L1] [L11] [L313]. Network validation limited.|
|L-07|Investigated for speculative reservations [L459] [L482]. Lease expiry brief.|
|L-08|Investigated throughout algorithm and serving maps.|
|L-09|Brief. C20 and distributed placement. No work-stealing trace.|
|L-10|Moderate. Sharing [L14], migration and reconfiguration [L474].|
|L-11|Brief. Budget fairness [L315] and cross-arm reuse [L472]. No fleet isolation study.|
|L-12|Investigated for invalidation, processor state and verification [L1] [L120] [L471].|
|L-13|Investigated. Queueing and deadlines [L50] [L309] [L441]. Client behavior less certain.|
|L-14|Brief. Continuation [L34] and survey [L54]. Correlated failures uninvestigated.|
|L-15|Brief. Replica and pool changes [L313] [L474]. No live resharding evidence used.|
|L-16|Investigated. Backend and device sensitivity [L55] [L203] [L477].|
|L-17|Investigated for board energy [L3] [L350] [L351] [L352] [L353] [L354]. Fleet prices unverified.|

See [coverage](coverage.md) and [prior work](prior.md) for discovery sequence, constraints and access.
