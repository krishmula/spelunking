# What the earlier work changes

I searched independently and read the earlier records after the initial discovery pass. These are local history and design constraints, not independent replications. IDs here refer to the named R or E record. R02 and E03 were absent. R16 was in progress in parallel and was not used to generate candidates.

|History|Decision for R15|
|---|---|
|[R01](../R01-kv-cache-robustness/dossier.md) and [R03](../R03-kv-cache-design-space/dossier.md)|Shared capacity feedback and preemption re-hits were already questions. RampMeter [L34] now reports eviction feedback and session admission. Isolate a different source of extra work, remote-load failure with prefix reuse switched off.|
|[R04](../R04-spec-decode-systems-lenses/dossier.md), [R05](../R05-spec-decode-resource-lenses/dossier.md), [R06](../R06-spec-decode-ops-lenses/dossier.md), [R07](../R07-lab-paper-assumptions/dossier.md)|Prior speculation, shared state isolation, device degradation and token coverage questions. Transport deadlines do not license approximate acceptance or sharing across tenants. Keep committed tokens and model identity fixed.|
|[R08](../R08-gpu-util-scale-gaps/candidates.md)|C3′ lost to static placement and weak modeled upside. NetKV [L30] still makes static topology indispensable. C4′ already asks about tuning both physical and within-GPU splits. Do not rebrand either. The new joint resource question concerns scheduling within fixed routes under synchronizing expert traffic [L67] [L318].|
|[R09](../R09-inference-landscape-gaps/dossier.md)|Shared cache herding is a competing explanation. Pin routing before studying feedback.|
|[R10](../R10-kv-lifecycle/candidates.md) and [R11](../R11-kv-speculation/candidates.md)|R10-C16 already rejected generic congestion-based recompute. R11-C7 covers shared draft capacity. Energy ranking must use useful work and complete deployment costs.|
|[R12](../R12-speculative-decoding/candidates.md)|C3 already concerns draft state readiness. NebulaSD [L205] is a baseline, not a new direction here.|
|[R13](../R13-gpu-underutilization/dossier.md), [R14](../R14-scheduling-batching/dossier.md)|Distinguish useful changes from idle counters and avoid inferring causality from a flattened workload. Require client and engine event joins for the proposed measurements.|

[Experiment index](../../experiments/INDEX.md) and individual README findings were checked. E00's local step budget is a warning about batch dependence. E01 was planned and E02 stopped after pilots. E04 scripted prefix deferral did not carry into E06's held-out window, so a burst constructed to help an intervention cannot validate prevalence. E05's noisy copy control argues for paired link controls. E07's change in attention path explained an apparent depth crossover. Record kernel selection, layout and graph captures when changing batch shape. None establishes a distributed effect. No E record created.

## Concurrent work checked after independent review

[R16](../R16-agentic-reasoning/dossier.md) studies replay with live tool effects. R15 needs original arrivals and real transfer events even when tool behavior is held constant. [R17-C09′](../R17-distributed-parallelism/pass2/synthesis.md) independently rejected the broad pacing question. I reopened its decisive sources [L513] [L514] [L542]. [R18](../R18-distributed-inference/candidates.md) covers prefix alignment and repair placement after node loss. Neither is the proposed live decode delay. L-21 to L-24 appeared in the catalog during this work. They inform the final comparison of shard placement, replication, resource accounting and the critical path.
