# Reconciliation after independent discovery

The initial independent search split proposals, state, serving and workload evidence before consulting earlier candidate lists. Prior decisions below are internal context. Public claims used in R11 have separate ledger entries. R02 and E03 directories were absent.

|Record|Consequence|
|---|---|
|[R01](../R01-kv-cache-robustness/dossier.md)|Cache recovery may depend on prior load. Compare rising and falling loads at the same current rate.|
|[R03](../R03-kv-cache-design-space/dossier.md)|A preempted request can hit its own prefix. Charge residual recompute.|
|[R04](../R04-spec-decode-systems-lenses/dossier.md)|Prior rejection includes draft migration, rollback and pressure. [L484] now supplies a capacity-matched counterexample. It further weakens broad reclamation claims.|
|[R05](../R05-spec-decode-resource-lenses/dossier.md)|Treat cross-tenant suffix indexes as a different trust domain. Compare session-local retrieval first.|
|[R06](../R06-spec-decode-ops-lenses/dossier.md)|Output batching and clocks are known confounds. C2 asks about advance energy decisions under changing occupancy with fresh idle and energy controls [L350] [L351] [L354].|
|[R07](../R07-lab-paper-assumptions/dossier.md)|Vocabulary coverage can set a hard stop on tool syntax. Record the first rejection by task phase.|
|[R08](../R08-gpu-util-scale-gaps/dossier.md)|A fixed prefill/decode split is weak evidence. Tune it before comparing residual slack.|
|[R09](../R09-inference-landscape-gaps/dossier.md)|Routing staleness can dominate residency. Pin routes in the causal test and relax separately.|
|[R10](../R10-kv-lifecycle/candidates.md)|Concurrent snapshot. Avoid duplicating recurrent checkpoint fidelity, page layout, transfer failure and generic depth work. Its own review can change independently.|

The [E index](../../experiments/INDEX.md) links each plan and notes. E00 separates weights matmul, attention and small kernels on the local backend. E01 remains planned. E02 parked the expensive sweep after instrumentation pilots. E04's scripted deferral signal did not survive E06's held-out trace. E05's layout comparisons were sensitive to copy controls. E07's apparent context-dependent depth flip disappeared with one attention path. These are reasons to require trace holdouts, stable kernel controls, dispatch logging and an early bound. None establishes a production effect. No earlier E result is counted as a new run.

A later read of R10's concurrent review found its C5 retained only for a predeployment comparison against profiling. It asks about recurrent boundaries under changed KV precision. R11-C2 keeps representation pinned within a pair and asks about energy decisions under exogenous arrival shifts. If a future study changes precision it must separate those effects.
