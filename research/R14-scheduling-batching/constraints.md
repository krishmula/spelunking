# R14 • Inference scheduling and batching

Started 2026-12-25 IST. T-06 (allocated here after T-05, shared catalog already under edit). Discovery before comparison with prior records. One academic year assumed for thesis feasibility. Also assess paper potential outside that envelope. Plans only. No serving runs, experiments, paid access, external changes or E identifiers.

User requested all relevant lenses. Select L-01 checkpoint/restart, L-02 live migration, L-03 preemption and recovery, L-04 scheduling and admission control, L-05 caching and memory hierarchy, L-06 resource disaggregation, L-07 leases and reservations, L-08 speculative execution, L-09 work stealing, L-10 load balancing and elasticity, L-11 isolation and multi-tenancy, L-12 consistency and ownership transfer, L-13 backpressure and queueing, L-14 fault tolerance, L-15 topology changes, L-16 hardware-aware placement and L-17 power/capacity constraints. Add information value, endogenous arrivals, control delay, application utility and trace identifiability locally.

Local sysctl reports Apple M5 and 16 GiB. Historical access does not guarantee GPU time. Need public traces with arrival and grouping information, engine revisions, and separately confirmed GPU/network access for deployment claims. Kstack d532e97177a6f41b6fd4725812a0520da4563c6a. Discovery streams use inherited Codex configuration.

## Status at 26 December 2026

Reviewed, with residual gaps in coverage. One conditional measurement proposal, no GO. Independent search preceded prior-candidate inspection. Three discovery subagents resumed after interruption. Additional independent streams checked production and adjacent work, then a fresh synthesis subagent compared matrices. Four separate panel reviews are summarized in [pass2](pass2/panel.md). Cross-model confirmation varies by provider. No experiments or new E records. See [coverage](coverage.md) for scope by lens and data limits.

## Prior work in this repository

These are internal findings from earlier records, not reverified deployment measurements. The comparison uses each available dossier or in-progress cards plus the [experiment index](../../experiments/INDEX.md) and E notes. No R02, E03 or completed R13 dossier was present when inspected.

|Record|What carries forward and what changed|
|---|---|
|[R01](../R01-kv-cache-robustness/dossier.md) and [R03](../R03-kv-cache-design-space/dossier.md)|Cold recovery and recovered preempted blocks change effective service. E02 piloted the instrumentation, then parked the projected 84-hour sweep. [L11] now provides a protected-progress control. Avoid asserting recomputation from victim count.|
|[R04](../R04-spec-decode-systems-lenses/dossier.md), [R05](../R05-spec-decode-resource-lenses/dossier.md), [R06](../R06-spec-decode-ops-lenses/dossier.md), [R07](../R07-lab-paper-assumptions/dossier.md)|Earlier speculative directions included shared draft state, hardware faults and constrained vocabularies. No new evidence here overturns their decisions. Include verification work, isolation and output correctness as controls. E07's apparent depth reversal depended on kernel dispatch and disappeared under the control.|
|[R08](../R08-gpu-util-scale-gaps/dossier.md)|Joint comparison with tuned separated pools already posed. [L310] and [L314] strengthen the need for a tuned local baseline and append-specific tests.|
|[R09](../R09-inference-landscape-gaps/dossier.md)|Router herding already proposed. [L412] adds evidence of refreshing overlap before selection. It cannot settle simultaneous stale decisions across independent routers.|
|[R10](../R10-kv-lifecycle/dossier.md) and [R11](../R11-kv-speculation/dossier.md)|Lower KV precision can change service costs and speculative energy depends on load. Hold representation fixed and charge energy through drain. E05's page-layout difference failed the copy control.|
|[R12](../R12-speculative-decoding/dossier.md)|Mixed batches can conceal draft progress observations. C1 instead concerns which external dependency observations an analyst can lose. No new test of draft feedback is warranted.|
|[R13](../R13-gpu-underutilization/candidates.md), in progress|Non-monotone chunk sizes, pinned receiver state and expert skew are already being considered. C2 was about work already submitted, independently weakened by [L24] and [L33].|
|E00 and E01|The local step budget varies with batch size. E01 is planned, so the cause remains open. E00 notes and index use different batch 8 figures. Do not transfer either to a CUDA cost model.|
|E04 and E06|Two ticks helped in 52/216 constructed settings. Across 512 recorded Mooncake requests the intervention saved one preemption overall and none on holdout. Reopen only with measured shared-prefix pressure. C1 tests replay fidelity, without reusing that intervention or interpreting it as a general failure of delay.|
