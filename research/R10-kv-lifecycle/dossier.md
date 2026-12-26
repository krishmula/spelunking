# R10 · When does a smaller KV cache cost more service capacity?

T-01 · 25 December 2026 · All 17 catalog lenses plus representation, fidelity, workload drift and measurement validity. Design only.

**No thesis recommendation yet.** One low-confidence measurement question merits screening. Can a deployment planner predict whether lower precision will help a hybrid model, cheaply enough to beat simply testing the options? The underlying effect has already been measured [L607]. A new result would have to improve a deployment decision on unseen workloads.

## Read the record

|Question|Artifact|
|---|---|
|How do problems and approaches fit together?|[Landscape and taxonomy](landscape.md) · [Cross-paper synthesis](synthesis.md)|
|Which works and observations support this?|[1,089 discovery records](literature.tsv) · [127 observations on 124 works](matrix.tsv) · [179-source ledger](ledger.tsv)|
|What do authors leave open?|[Limitations and future work](limits.md) · author columns in [movement](frontier/move-matrix.tsv) and [reuse](frontier/reuse-matrix.tsv)|
|What failed review?|[18 cards and both passes](candidates.md) · [decisions](decisions.tsv) · [independent searches](pass2/queries.md)|
|What would a decisive study require?|[Proposals and falsifiers](proposals.md) · [coverage and prior work](constraints.md)|

Detailed readings cover [allocation](frontier/core.md), [representation](frontier/rep.md), [movement](frontier/move.md), [reuse](frontier/reuse.md), [hardware](frontier/kernels.md), [adjacent systems](frontier/adjacent.md), [review threats](pass2/evidence.md) and [late findings](frontier/follow.md). Most discovery records have no evidence entry. The review is extensive but uneven. No result is independently reproduced.

## What changes the decision

1. **Bytes, traffic and usable history differ.** Quest [L111] can skip reads while retaining data. vToken [L6] can recover physical blocks from partial eviction. CoMixKV [L125] reports a KV peak reduction from 14.64 to 9.94 GiB while total peak falls only from 79.26 to 74.43 GiB. A capacity gain helps only if the server can use it.
2. **The next bottleneck can be a missing checkpoint.** Hybrid models need both attention data and the recurrent state at a compatible position. For one Qwen3.8-27B configuration, changing BF16 KV to FP8 doubled block length. At 1,468 shared tokens the hit rate fell from 18.3% to zero and p99 TTFT rose from 729 to 905 ms [L607]. The capacity analysis [L14] alone could not establish this. Different pool layouts and save schedules change the conclusion [L13] [L19] [L23].
3. **An answer can change while average accuracy stays nearly flat.** A fixed-prefix study found 166 different suffixes in 200 examples, with a one-point difference in accuracy [L701]. Exact checkpoint and split controls matter [L601] [L602]. A causal intervention alone is already prior work.
4. **A timeout does not confer permission to reuse memory.** Credits bound outstanding work [L622]. They do not prove an asynchronous write has stopped [L618] [L627]. Production reports motivate reliability work, but a new byte cap has weak research merit.

## Ranked shortlist

Only C5 reaches MEASURE-FIRST. C4 and C6 are included for comparison because they reached the panel. None qualifies for GO.

|Rank|Card and exact remaining decision|Nearest answer and strongest threat|Missing evidence and cheapest test|Status and access|
|---|---|---|---|---|
|1|C5. Can a checkpoint-aware predictor lower held-out precision-choice regret at matched quality and profiling cost?|[L607] shows the threshold. [L615] [L320] already plan deployment. [L703] may remove the penalty.|Estimate exposure to lost boundaries on exact traces. Compare to simple rounded hits and direct trials.|MEASURE-FIRST, low confidence. Local geometry ready, exact traces and CUDA unconfirmed.|
|Out|C4. Does restored recurrent state independently reverse consequential branch rankings?|[L12] [L603] [L701] cover decisions and substitution. [L601] tests a concrete precision fix.|A ranking-specific task failure missed by those controls. No standalone test recommended.|KILL. GPU hooks needed to revisit.|
|Out|C6. Does a peer cap protect healthy work beyond weighted credits?|[L619] [L622] [L623] already bound resources. [L234] quarantines.|Fleet impact after ordinary containment. No mechanism build recommended.|KILL. Incident data and multi-host RDMA unavailable here.|

### Independent ratings

|Card|Public gap|Evidence for problem|Potential impact|Technical depth|Feasibility|Reproducibility|Master’s fit|Scoop risk|
|---|---|---|---|---|---|---|---|---|
|C5|Low, planner overlap|Medium, measured on one stack|Medium, conditional on fork positions|Medium, interacting allocation and queueing|Medium, single device first|Medium, exact traces needed|Medium if validation succeeds|High, active engine changes|
|C4|Low, attribution precedents|Medium, real divergence but unclear utility loss|Low incremental|Medium, numerical controls|Medium, invasive hooks|Medium, backend sensitivity|Low as framed|High|
|C6|Low, standard credits|Medium, incident reports|High consequence, unknown incidence|Low for cap alone|Low, realistic failures|Low, rare field events|Low as framed|High|

## Recommendations by goal

- **Overall:** defer selection. A useful configuration rule could emerge without a paper.
- **Available hardware:** M5 geometry and trace bounds for C5 only. The machine cannot validate GPU goodput.
- **Measurement:** C5 is the sole conditional choice. The first result should be how often real returns straddle two different usable boundaries.
- **Larger hardware:** no independent winner. A second architecture and engine are the best use of additional resources if C5 passes screening.
- **High risk, high reward:** no validated choice. C6 has operational stakes, but a lab fault demonstration would not establish fleet value.

## Validation before commitment

Read [L23] alongside [L19] and identify actual save, eviction and restore events. Then distinguish physical capacity from useful prefix length. The premise fails if the two precision choices recover the same useful boundaries or a short trial picks the same winner. Review current exact replay and planners again before claiming novelty. The [full plan](proposals.md) specifies controlled interventions, quality, realistic arrivals, oracle, comparison budget and preset stop rules.

No R10 experiment has run and no E record was opened. Earlier E04/E06 and E07 supply methodological warnings about synthetic workloads and backend switches, not evidence that C5 will succeed. All prior-record connections and search limits are in [constraints](constraints.md).
