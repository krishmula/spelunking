# Topics and lenses

Identifiers stay attached to the same topic or lens across blocks. Add new identifiers after the existing ones.

## Research and experiment records

R-XX identifies one complete research-gap-dossier run. Record its T-XX topic and selected L-XX lenses with the dossier. Repeating an investigation with the same topic and lenses can produce a new R record.

E-XX identifies one experiment. For an experiment arising from a dossier, record its originating R record and candidate. An R record can lead to no experiments, one experiment, or multiple experiments. Repeated executions of the same experiment are runs within its E record.

Existing R01, R03, E00, E01, and E02 identifiers retain their current names. This convention does not rename existing files or change their tooling.

## Topics

- T-01. KV cache optimization.
- T-02. Speculative decoding optimization.
- T-03. GPU kernel optimization.
- T-04. GPU underutilization.
- T-05. Inference engineering, whole landscape (serving, kernels, quantization, parallelism, cluster, workloads, hardware).
- T-06. Disaggregated inference and resource disaggregation.
- T-07. Inference systems for reasoning and agentic workloads.
- T-08. Distributed inference and parallelism.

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
- L-18. Measurement boundaries and service objectives.
- L-19. Communication and computation overlap.
- L-20. Deployment economics.
- L-21. Work partitioning and layout choice.
- L-22. Replication and redundant computation to avoid communication.
- L-23. Capacity, compute, and bandwidth attribution.
- L-24. Critical-path attribution.
