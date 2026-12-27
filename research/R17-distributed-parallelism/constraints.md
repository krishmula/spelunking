# R17 | T-08 Distributed inference and parallelism

Started 2026-12-26 · Status: complete. Three candidates at MEASURE-FIRST, none tested. Research only: no experiments, bookings, spending, or external changes.

**Goal.** Map how LLM inference work, weights, state, and communication are split across devices, from one multi-GPU machine to a cluster, then validate gaps that could become a master's thesis or a systems paper. One year is a planning assumption.

**Compute.** Local: Apple M5 Air, 16 GiB. An NCSA DeltaAI allocation (GH200, 96 GB HBM per GPU) had about 36 GPU-hours on 2026-12-07, and its remaining balance was not rechecked. A DeltaAI node has four GH200s with every pair joined by NVLink, no switch, and Slingshot 11 between nodes [L616]. Eight-GPU nodes, InfiniBand clusters and NVL72 are unconfirmed. Resource access is kept separate from merit.

**Anchoring control.** Discovery subagents were not shown earlier candidates. The lead judge had seen one-line summaries of R01 to R09 verdicts before discovery (they load automatically), so lead independence is partial. [prior.md](prior.md) compares with earlier records after discovery.

**Neighboring records.** R15 (T-06, disaggregation) and R16 (T-07, agentic) were running in other sessions on the same day. R17 treats prefill/decode disaggregation only where it changes the parallelism choice.

## Lenses and coverage

The user asked for all relevant lenses plus additions. L-21 to L-24 were added for this run.

| Lens | Coverage | Where it led |
|---|---|---|
| L-01 Checkpoint/restart | Checked briefly | KV backup and rank repair, in landscape 6 |
| L-02 Live migration | Investigated | C01''', C02''' |
| L-03 Preemption and recovery | Checked briefly | A measure in C01''' |
| L-04 Scheduling and admission control | Investigated | C02''' |
| L-05 Caching and memory hierarchy | Investigated | C01''', C12, C15 |
| L-06 Resource disaggregation | Investigated for layout only | C16. Transfer and pool splits belong to R15 |
| L-07 Leases and reservations | Not investigated | Left to R15 |
| L-08 Speculative execution | Investigated | C10, C13 |
| L-09 Work stealing | Checked briefly | Nothing beyond migration |
| L-10 Load balancing and elasticity | Investigated | C01''', C02''', C08 |
| L-11 Isolation and multi-tenancy | Checked briefly | C09 only |
| L-12 Consistency and ownership transfer | Checked briefly | KV moves during switches |
| L-13 Backpressure and queueing | Checked briefly | Rivals in C01''' |
| L-14 Fault tolerance | Investigated | C04, C14 |
| L-15 Topology changes | Investigated | C02''' |
| L-16 Hardware-aware placement | Investigated | C11''' |
| L-17 Power/capacity constraints | Checked briefly | No candidate |
| L-18 Measurement boundaries and service objectives | Investigated | All three |
| L-19 Communication and computation overlap | Investigated | Landscape 4, no candidate |
| L-20 Deployment economics | Checked briefly | Hardware cost in landscape, no candidate |
| L-21 Work partitioning and layout choice | Investigated | C02''', C05, C06, C11''' |
| L-22 Replication to avoid communication | Investigated | C18 |
| L-23 Capacity, compute, and bandwidth attribution | Investigated | C01''' |
| L-24 Critical-path attribution | Investigated | C03, C07 |
