# R10 inventory and pass 1

Numbering follows the source map, not rank. The issue is whether a new claim survives, not whether an existing intervention has value.

|Card and lenses|Mechanism, exposed assumption and proposed test|Pass 1 decision|
|---|---|---|
|C1 L-05/16|Find a faster universal page size as contexts grow. Compare VMM, tuned paged kernels, short and long traces.|KILL. Opposite effects already measured in Fig 18b [L1] and indirection bypassed [L2]. No invariant optimum implied.|
|C2 L-05/17|Repack holes left by sparse eviction to admit more requests without changing live tokens.|KILL. [L5] attacks skew and [L6] already relocates live tokens. Compare both before any narrower proposal.|
|C3 L-01/05/16|Place sparse checkpoints, offload cold ones or reconstruct a suffix to lower TTFT in branching agents.|KILL. [L7] through [L12] cover these alternatives. Append-only last-state caching is a strong simple answer. Approximate replay changes the contract.|
|C4 L-01/12 plus fidelity|Can a paired state substitution test isolate **additional branch-ranking reversals due to a restored recurrent checkpoint**, beyond ordinary cache-path and batch-shape changes, at fixed attention KV, token boundary, backend and suffix shape? Compare resident exact state, restored bytes, separately recomputed state and compressed restore. Measure decision loss and useful throughput on real branching tool choices.|Open. [L18] reports score drift and [L13] finds uncontrolled variability. [L22] already measures margin flips. Only causal separation of recurrent-state provenance under actual checkpoint policies could remain. An exact byte copy should be null.|
|C5 L-05/16/17|Can a predeployment model predict when *narrower attention KV reduces SLO goodput* by coarsening recoverable recurrent boundaries despite greater nominal capacity? Hold recurrent precision fixed. Compare aligned versus independent pools, fine hit units, tuned checkpoint spacing, and empirical best static dtype by workload. Require unchanged task quality.|Open. [L14] models capacity, [L13] tests pool geometry, [L15] proposes finer paging. Joint workload-dependent reversal, not padding, is the target. If current engines decouple these units the question may vanish.|
|C6 L-06/07/13/14|Can a peer-scoped budget on unresolved destination bytes bound collateral loss of healthy traffic after a stalled read, without reusing any destination before completion or proven transport quiescence? Compare immediate circuit breaking, per-peer credits, connection reset, drain, restart, staging and spare replica at fixed capacity.|Open. [L21] already proposes reset and re-handshake. Only loss before detection, repeated across peers and compared at matched healthy cost, could warrant more.|
|C7 L-05/12|Use earlier prompt order to predict approximate repair failures in rolling workloads.|KILL as posed. [L304] studies history and document repair. Full prefill wins under one decision rule [L306].|
|C8 L-04/10|Route to the most cached replica adjusted by request shape.|KILL. [L207] and [L220] plus R09. Multiple stale routers deserve separate treatment there.|
|C9 L-08/16|Pick speculative depth by context length to reduce KV traffic.|KILL as a general rule. E07 found a backend switch. Require a fixed-path advantage before reopening.|
|C10 L-02/03/09|Defer for a shared prefix under pressure before stealing work.|Park. E04 scripted benefit did not persist in E06. No newly verified sibling-rich trace here.|

### Additional screened leads

These are discovery leads, excluded before the panel. No claim of closure.

|ID and lens|What would have to be true|Reason to withhold promotion|
|---|---|---|
|C11 L-05/12|Persistent approximate writers change later tool actions at equal repair cost. Compare immutable storage with replacement after repair.|Park. [L304] and [L326] already manipulate history or writer. [L327] questions whether the path writes through. [L714] and [L716] make contiguous repair mandatory. Need a confirmed production path and derivative reuse frequency.|
|C12 L-11/07|Incremental charges on explicitly public prefixes restore tenant fairness under churn.|Park. [L311] anticipates shared accounting, [L715] finds ambiguous cost meters. No verified public overlap distribution. First bound harm after a separate public pool and equal sharing. Never infer authorization from content.|
|C13 L-01/05|Rebuilding dependent visual patches delays edited sessions.|Park. Explicit direction [L314]. [L315] reports model selection failure. Need consecutive dependent edits before eviction, plus controls for alternate carriers [L705].|
|C14 L-17/16|A token or bit policy saves energy per correct response despite longer reasoning.|Park. Context energy [L507] and changed answer length [L128] are separate measurements. Need joint board, host and quality data. No evidence here for incremental benefit over simple budget tuning.|
|C15 L-15/14|Restore a live mixed-state request after tensor parallelism changes.|Park. [L210] explicitly limits topology. [L205] covers migration. Need a real topology-changing event trace, state layouts and a bound against replay before selection.|
|C16 L-13/06|Adapt transfers versus recomputation to congestion.|KILL generic selection. [L202] [L211] [L504] already manipulate encoding, transfer and regeneration. Different objectives alone do not show an unmet need.|
|C17 L-05/08|Keep a compact cache for speculation and verify against the full one.|KILL generic design [L318]. Charge full backup, transfer and repair versus target-only decode.|
|C18 L-04/09|Move work within a radix frontier without losing hits.|KILL generic claim [L708]. A different engine would need materially different dependency constraints.|

## Pass 1 attack log

Search families included cached branch logprob invariance, numerical drift and state transplant, GDN and Mamba FP8 alignment, pool sizing and prefix recovery, NIXL timeouts and destination fencing. Terms and evidence by stage are in constraints.md. Each cell records the initial challenge, before the panel. Open empirical claims are tests, never findings.

|Attack|C4|C5|C6|
|---|---|---|---|
|Novelty|[L12] Table 5 measures action agreement. Rank attribution only.|[L14] already estimates capacity. Predict service sign only.|[L234] already bounds quarantine. Only incremental peer protection.|
|Adjacent|[L22] has margin changes.|[L320] simulates serving.|[L236] leases prevent publication, not device writes.|
|Combination|Need errors missed by action tests.|Joint discontinuity between placement and reuse is plausible [L23].|Credits plus timeout may be routine.|
|Simplicity|Exact state [L12] is a control.|Tune spacing or use separate pools [L13].|First-timeout isolation [L21].|
|Scale|Open frequency of consequential choices.|Long aligned prefixes dilute rounding.|Spare capacity may absorb faults.|
|Oracle|Only wrong decisions fixable by restoring exact state count.|Replay saved work against lost boundaries before prediction.|At most avoidable collateral block-seconds.|
|Correctness|[L13] confounds require fixed shape and exact replica.|Hold recurrent precision and quality constant.|No release on elapsed time [L232].|
|Feasibility|GPU hooks needed [L18].|Local geometry screen. GPU needed for goodput.|Need multi-peer lab and incident evidence.|
|Relevance|Score drift observed. Wrong action prevalence unknown.|[L14] offline. Need loaded evidence.|[L21] one incident. Fleet impact unknown.|
|Scoop|[L11] [L12] active compression.|[L15] finer paging underway.|[L233] timeout work underway.|

## Pass 2 independent adversarial review

Read [search terms](pass2/queries.md), [brief](pass2/brief.md), [new evidence](pass2/evidence.md) and [source checks](pass2/checks.tsv). All configured at medium. Codex work returned gpt-6.3-astra, Antigravity returned gemini-4-neon-medium. Cursor returned a review for grok-4.7, executed model unspecified. Claude Opus 5.5 interrupted before provider start. Retry cancelled when the user reported quota exhaustion. Discovery subagents used the inherited Codex model. The panel did not originate the cards. All three usable reviews challenged all three cards. Later index checks by the lead are marked separately.

|Reviewer|C4 shortest objection|C5 shortest objection|C6 shortest objection|
|---|---|---|---|
|Codex|[L603] already isolates state, [L12] measures decisions. Show new harm.|A bug or poor static tuning could explain any reversal [L611] [L612].|Weighted credits. No incident distribution shows need beyond them [L626].|
|Gemini|Exact bytes imply a null absent a changed path or bug [L605].|One allocator can create the entire effect [L606] [L14].|Standard containment applied to teardown bugs [L627] [L628].|
|Cursor|[L601] tests snapshot precision. [L602] identifies split artifacts.|[L607] already shows the hit cliff. Replay and direct measurement are hard to beat.|[L619] covers producer caps, [L622] decoder bytes. Waiting for safe completion remains.|
|Lead follow-up|[L701] transplants state, [L705] separates carriers. No independent contribution for the proposed diagnostic.|[L703] [L704] [L616] move checkpoint placement, joint caching and admission. Demand value beyond these controls.|[L234] and [L623] explicitly propose caps or credits. Cross-peer stalls [L624] can defeat per-peer accounting.|

|Attack after new evidence|C4|C5|C6|
|---|---|---|---|
|Novelty|Kills method claim [L603] [L701].|Low confidence. Exact prediction target still uncertain. [L607] already answers the example.|Kills cap as mechanism [L622] [L623].|
|Adjacent|Exact categorical fork [L604].|Calibrated planning [L615] must be beaten.|RDMA credits [L626], failover [L629] [L630].|
|Combination|No demonstrated consequence beyond [L12] Table 5.|Only useful if capacity and hit predictors select different deployments and the joint choice wins.|Credit weighting alone insufficient contribution.|
|Simplicity|Exact snapshots and suffix repair [L601] [L603].|Open against direct profiling and full-grid replay. Stop if tied.|Open operational value beyond circuit break [L408].|
|Scale|Open natural near-tie frequency.|Open after batching, pressure and trace drift.|Open after spare replicas and routing.|
|Oracle|[L18] cannot bound actual task loss.|[L607] shows tail impact, not capacity at matched quality. Bound in proposal.|Occupancy on one host is not recoverable fleet goodput.|
|Correctness|Identical bytes and kernel inputs should give the same result under deterministic execution.|[L609] [L611] require regression-free baselines. [L702] is fake quantization.|[L618] [L627] distinguish error from quiescence.|
|Feasibility|Debugging feasible but causality requires hooks.|Local bounds feasible. CUDA and trace validation blocked.|Independent transport completion and incident data needed.|
|Relevance|No decision loss established beyond existing work.|Measured tail reversal at a boundary [L607]. Natural incidence open.|[L21] operational issue, prevalence open.|
|Scoop|High [L601] [L701].|High [L610] [L612] [L703].|High [L619] [L620] [L621].|

**Disposition.** KILL C4 and C6 as research proposals. Preserve falsifiers in proposals.md. C5 is MEASURE-FIRST only as the predeployment prediction question already specified in pass 1. The block effect and a generic calculator are rejected. A publication claim requires a demonstrable advantage over calibrated profiling. No new mechanism is endorsed.
