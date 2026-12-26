# R12 · T-02 Speculative decoding optimization
Started 2026-12-25. Dossier closed at MEASURE-FIRST. All catalog lenses requested. Thesis or paper, assume one year for planning only. No experiments or bookings. Public papers, implementations and traces. Independent discovery precedes prior record comparison.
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

Local Apple M5, 16 GiB unified memory (sysctl). No confirmed cluster. Independent pass before local history. R04 already rejects generic state movement, R05-C9 considers shared controller interference, R06 covers queues, R11 studies energy. E07 kernel-route confound requires matched kernels.

R09 records access to one variable Colab GPU. Availability, architecture, memory, duration and counters were not checked this turn. It could help with a small feasibility check. It does not guarantee a matched LightLLM installation. No private request text or acceptance histories were assumed. The extra lenses are distributional fidelity, selective observation, experimental comparability, task completion and economic accounting. See [coverage](coverage.md), [plans](proposals.md) and [prior record comparison](#history).

|Lens|Depth in R12|Evidence and boundary|
|---|---|---|
|01|Brief|Processor restore [L327], crash checkpoint durability uninvestigated|
|02|Investigated|State movement [L15][L32]. Live failure cutover thin|
|03|Brief|Stale preemption accounting [L2], saturation exclusions [L8]. No end-to-end replay|
|04|Investigated|Adaptive budget and bystander delays [L14][L38]|
|05|Investigated|Draft indexes [L106], KV staging [L328], long contexts [L202]|
|06|Investigated|Disaggregated pools and edge [L15][L39][L50]|
|07|Brief|Token budgets and admission [L38][L52]. Lease expiry uninvestigated|
|08|Investigated|Training, prediction and rejection [L101][L104][L105][L304]|
|09|Brief|Flexible reassignment [L15]. Explicit stealing protocols thin|
|10|Investigated|Load variation [L14][L18]. Autoscaling fleet startup thin|
|11|Investigated|Peer interference and isolation [L38][L409]. Production opt-in unknown|
|12|Investigated|Processor semantics and rollback [L327][L336]. Distributed ownership brief|
|13|Investigated|Rate model and arrival clocks [L8][L38]. Client backpressure brief|
|14|Brief|Divergence reports [L4][L5]. Node loss and failover uninvestigated|
|15|Brief|Placement and link dependencies [L40][L408]. Live topology changes uninvestigated|
|16|Investigated|Hardware shape effects [L18][L38][L202]. Non-GPU coverage thin|
|17|Investigated for energy|Board measurements [L219]. Fleet price, cooling and power caps thin|

## History

Local history was consulted after the independent initial map. Review covered dossier summaries and candidate dispositions, experiment summaries and selected notes, not every old source or raw run. Historical measurements below are inherited observations only. R02 and E03 directories were absent.

- [R01](../R01-kv-cache-robustness/dossier.md) and [R03](../R03-kv-cache-design-space/dossier.md) raise cache recovery and rehit. Separate KV pressure from acceptance drift. [R04](../R04-spec-decode-systems-lenses/dossier.md) already attacked nine speculative state, budget and recovery ideas. C3 depends on the new shared-deadline question, not reopening generic migration.
- [R05](../R05-spec-decode-resource-lenses/candidates.md) killed C9′ because per-request sizing was converging. C1 asks whether useful observations are discarded even when no adversarial tenant exists, supported now by a specific mixed-batch exclusion [L228][L229]. Per-request sizing remains a threat. C2 varies realized output length under a changed verification contract. Do not repeat the shared suffix privacy question.
- [R06](../R06-spec-decode-ops-lenses/dossier.md) covers operational faults and backpressure. [R07](../R07-lab-paper-assumptions/dossier.md) targets vocabulary misses in tool arguments. Preserve tool validity and avoid claiming all rejections result from workload drift. [R08](../R08-gpu-util-scale-gaps/dossier.md) requires a tuned disaggregated comparator. [R09](../R09-inference-landscape-gaps/dossier.md) shows why replica-local policies deserve a shared-queue control.
- [R10](../R10-kv-lifecycle/dossier.md) asks whether compression improves service capacity. [R11](../R11-kv-speculation/dossier.md) already covers prefix edits, admission and energy transfer. Do not split a new project from those without changed evidence.
- [Experiment index](../../experiments/INDEX.md) records E00's small-batch cost split and batch 8 slowdown. E01 planned only. E02 pilots do not establish a victim policy. E04's scripted gains shrank to one saved preemption in E06 and zero on the held-out window. E05 did not beat the copy control consistently. [E07](../../experiments/E07-speculative-depth/NOTES.md) lost the apparent depth winner reversal once the attention path matched. Its setup excludes proposal, serving and network costs. None measured C1–C3.
