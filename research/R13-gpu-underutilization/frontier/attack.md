# R13 · Independent first review · 26 December 2026

A identifiers join attack.tsv. S, F and W join core, fabric and traces via keys.tsv. Claims below are review judgments. Only existing documents were inspected. No performance test ran.

## C1 · Do nonmonotone tail times actually cost admission capacity after alignment?

**Rejection.** A discontinuity is insufficient. A larger aligned chunk must finish sooner in absolute time, cross an actual deadline, fit the pending input and improve completion under realistic load. The lookup itself is elementary.

1. Novelty · Open. S6 explicitly uses a cumulative maximum. A1 adjusts chunks under heterogeneous deadlines. Check whether profilers already choose the last feasible aligned point, including inside vendor engines, before crediting a gap.
2. Adjacent · Survives. A2 describes wave quantization, a throughput effect. It does not bound request deadline misses. S3 §4.3 already accounts for tile alignment.
3. Combination · Open. For each fixed state, sort measured pairs by cost and store running maximum progress. Binary search yields an exact answer without monotonicity in size. No new algorithm there. Show why reliable estimates under drift and sparse observation change actual serving decisions.
4. Simplicity · Open. Compare that table, direct kernel choice, equal-budget alignment, static knee, S6 and tail-calibrated S7. Include capture padding S58. Stop if the simplest table ties.
5. Scale · Open. Report frequency weighted by real active batch, suffix and remaining slack. Larger requests enable larger chunks but wider batches consume slack. S54 processes generation and prompt work separately, so Metal can screen the timing assumption only.
6. Oracle · Open. Compare the largest legal size under cumulative maximum with the largest size actually passing the bound on held-out profiles. A higher value counts only if ready work fits. Replay the changed future queue before claiming goodput.
7. Correctness · Open. S55 reports changed logits. Check causal positions, padding, logits, termination and graph fallback. Test deadlines at request level since a marginal P99 cannot bound every gap.
8. Feasibility · Open. M5 can test a small quantized path. Secure one CUDA GPU and a mixed engine to confirm fused mixed steps. No evidence of access yet.
9. Relevance · Open. S50 reports a historical reversal. S52 has a newer split path. Recheck current paths and warm traces before investing.
10. Scoop · Open. A3 and A4 show alternative controls, including splitting by layers, and S51 aims to remove a specific slow path. Recheck releases before submission.

Searches included “prefill chunk nonmonotonic latency tile sizes”, “adaptive latency SLO mixed prefill nonmonotonic sizes hardware alignment”, “site:github.com prefill chunk size alignment performance vllm sglang graphs dynamic”, “site:docs.nvidia.com kernel performance tiling quantization wave quantization”. Read S6 discussion and limitations, A1 abstract and PDF search, A2 §3, A3–4, S54 code.

## C2 · Source byte pressure while healthy peers still renew leases

**Rejection.** An overloaded destination may be the only bottleneck. Preventing source pinning cannot increase that destination’s capacity. Test spillover onto a healthy destination sharing the source.

1. Novelty · Open. S37 implements lease renewal, S47 uses destination capacity and source permits, A5 proactively rejects overload. Check source byte charging and permit retirement through every deployed connector.
2. Adjacent · Survives. A6 credits requests and A7 controls stages. Neither quoted mechanism captures a shared physical block retained until the last remote reader finishes. Generic credit allocation has little claim.
3. Combination · Survives. S37 permits indefinite renewals under healthy overload. S47 distinguishes logical admission from physical residency. The potential coupling is one peer preventing service to another despite independent decode capacity.
4. Simplicity · Open. Compare static per-peer byte caps, outstanding token count, least-loaded destination, destination queue feedback, bounded outstanding requests held through actual completion and A5. Equalize drop budget and fairness.
5. Scale · Open. Require at least two independent destinations. Hold aggregate capacity and arrival rate constant, vary skew, cached prefix overlap, prompt lengths and delay. With fungible routing or a fully saturated fleet, expect little gain.
6. Oracle · Open. Classify source stalls where pending useful prompts fit only if remote holds vanish. Deduplicate shared blocks by physical identity and exclude other owners. Free source capacity instantly in a counterfactual, preserve real transfer and downstream service. Count gains only on admitted compliant completions per offered request.
7. Correctness · Survives. Charge until last-reader completion or safe fencing, never release on a missed heartbeat alone. S39 illustrates an unfinished read hazard. S40 distinguishes local-hit cleanup. A8 shows consensus latency can mimic a capacity stall.
8. Feasibility · Open. Obtain a connector trace with physical ownership events. Three GPUs on one host screen shared-source interference. Validate on multiple hosts for RDMA. W1 retention windows cannot reconstruct those events.
9. Relevance · Open. S41 is a connection fault. A12 demonstrates queue-aware routing. Neither establishes healthy source starvation. Require incident-free trace windows and evidence of ready work blocked by holds.
10. Scoop · Open. Check S44, S47–48, F47 and upstream NIXL before coding. Exclude abort cleanup and handshake delay from the primary endpoint.

Searches included “source KV blocks buffer backpressure Mooncake scheduler”, “site:github.com disaggregated inference prefill KV cache backpressure admission limits credits pinned queue”, “site:github.com sglang prefill preallocation reserve request tokens”, “site:usenix.org credits overload rpc server Breakwater”. Read A5 Figs 9–10 and early rejection, A6–8, A12, S37 lease lifecycle and S47 capacity controls.

## C3 · Do host experts delay a critical launch even under sensible isolation?

**Rejection.** Buying or reserving physical cores may beat complex control. A slower host expert branch by itself just repeats Alcor’s fit constraint.

1. Novelty · Open. S31 already caps host work and deals with transfer windows. S30 quantifies CPU effects. Inspect EP stacks for rank-aware launch protection before claiming a mechanism.
2. Adjacent · Survives. S32 dynamically shares experts in response to contention on PCs. Its local progress signal need not reflect a distant rank ready at a collective.
3. Combination · Survives. An offloaded branch may finish before device work ends yet delay another rank’s next submission through shared host resources. Separate this residual from the ordinary branch join with CPU timestamps and GPU events.
4. Simplicity · Open. A9–10, A13 make dedicated physical cores, NUMA binding and ordinary provisioning mandatory comparators. Test static caps, GPU EPLB, S31 and progress-based S32 plus fixed budget. Hold cost and socket placement constant.
5. Scale · Open. Sweep one slow rank versus uniform pressure with identical expert routes W21. Larger EP can amplify the maximum or hide it behind existing skew. Compare under both high reuse and prompt-heavy loads.
6. Oracle · Open. Remove only exposed host launch delays on the global dependency path. Simultaneous ranks do not add. Charge PCIe traffic and host work, and bound gains relative to a no-help oracle with identical GPU placement.
7. Correctness · Open. A11 source comments warn about ordering on a different backend. Require one contribution per token and expert, matching outputs and collectives completing in the same order under retries.
8. Feasibility · Open. S31 describes a non-NVIDIA deployment. Establish runnable expert path and accessible hardware first. Two devices screen launch interference but cannot establish distributed gains.
9. Relevance · Open. S30 identifies starvation under limited CPU allocation. S31 warns of DRAM and link pressure. Neither establishes launch starvation after pinning. Capture real run queue, tokenization, PCIe and DRAM counters in aligned windows.
10. Scoop · Open. F35, S32 and S33 advance placement and competition-aware assignment. Recheck live code before committing.

Searches included “CPU MoE load balancing overlap host cores starvation launch GPU control”, “MoE expert parallel CPU server competition attention offload”, “site:github.com MoE CPU offload NUMA affinity thread pools latency starvation ktransformers EP”. Read S31 p12, S30 and S32 abstracts, A9–11 and A13. Claims about inaccessible production controllers remain unresolved.
