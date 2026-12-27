# R18 · Candidate register

## C1 · Do coarser prefix hits cost more than context sharding saves?

L-04/05/06/18/21/23/24. Single full-attention cache group, same TP and backend. Decode context parallelism (DCP) replaces duplicate KV with different token ranges [L36]. A rank page of B tokens can become a logical block of dB at degree d [L24]. The alignment resolver returns scheduler size on one group [L37]. Reuse normally stops at a complete block [L34]. Check effective alignment in the actual scheduler first. Hybrid partial hits already exist [L21]. This is a question about choosing a layout, not inventing partial hits.

Can a predictor using the distribution of exact shared-prefix lengths modulo dB reduce held-out on-time completion regret versus an equally calibrated length, load, occupancy and coarse-hit predictor when selecting DCP degree for repeated long prompts at fixed GPUs and quality? Hypothesis: near a tie, many short extensions of long prefixes pay for repeated tail prefill, reversing the preferred layout. Per eligible warm hit, the direct extra work in tokens is B floor(r/B) − dB floor(r/(dB)), at most (d−1)B for identical residency and eligible common length r. Exclude the required last recomputed token before rounding. At 512-token observation resolution [L32] even the sign of a layout decision can be uncertain. Separate that observability question from materiality on exact traces.

Screen paired exact sessions with full reuse and optimistic free recovery of all rounding loss. Kill if alignment identical or optimistic savings immaterial. Strongest threats are smaller legal blocks, existing fine hits, TKNP [L209] and capacity-aware planning [L129]. Long decodes dilute savings. M5 can inspect token traces only. Need 2–8 connected GPUs and actual timing. See proposals.md for gates and resources.

## C2 · Which expert copies shorten a node outage?

L-01/03/09/10/11/12/13/14/15/16/17/19/20/22/24. DeepSeek's hierarchical policy groups copies within nodes for locality [L241]. EEP restores coverage via local copies, GPU transfers or DRAM [L1]. ReviveMoE explicitly calls for node-aware redundancy [L2]. Lazarus already optimizes survival in training [L6]. Broad fault-aware placement is rejected. A surviving copy may still sit behind a busy link, and removing the last DRAM read may leave the slowest repair unchanged.

At fixed per-rank slots and normal goodput within 2%, can placement minimizing the worst repair-link completion time over single-node losses lower p95 time to restore unique on-time completions versus the best of group-local EPLB, anti-affinity, balanced copy counts, minimum missing bytes and reactive EEP repair, with exact expert coverage and identical retry semantics? Hypothesis: dispersed copies of a few experts relieve shared source bottlenecks more than minimizing missing bytes. Keep routing fixed. No dropped experts. Time all retries from original arrival. Strongest threat is that detection, spare capacity, or client replay dominates regardless of placement. Screen a fractional best repair and free-transfer bound first. A single node cannot establish the effect. Local placement analysis needs demand records. Require four or more real nodes for confirmation. See proposals.md.

## Pass 1 · Independent attacks on the two narrowed questions

Queries included "DCP prefix caching granularity block size", "context parallelism block fragmentation reuse", "fault tolerant expert replica placement correlated failures", "expert redundant EPLB fault domain", "MoE inference failure recovery replica placement", "tensor parallel KV failure GQA", plus frontier/search.tsv and branch logs.

|Attack|C1|C2|
|---|---|---|
|Novelty|Survives provisionally. [L21] implements hits, [L209] compares layouts. Neither result establishes this selector.|Survives provisionally. [L2] names the goal, [L1] repairs after failure. Need a comparison against joint placement.|
|Adjacent|Survives. [L32] exposes a different observation unit from [L24].|Survives. [L7] covers correlated survival, [L6] training continuity. Neither objective equals exposed repair under ongoing arrivals.|
|Combination|Survives. The same degree changes capacity and the reusable unit [L24] [L36].|Survives. Normal node locality and repair source diversity compete for the same slots [L241] [L1].|
|Simplicity|Open. Sweep minimum supported B and backend, then a one-feature threshold [L37].|Open. Test one replica swap and greedy spread before search [L241].|
|Scale|Open. Repeat at saturation and long outputs [L129].|Open. Distinguish correlated loss from independent ranks and test spare pools [L1].|
|Oracle|Open. Price the bounded lost suffix and compare winner margin [L34].|Open. Remove only exposed transfers, retain retry and detection [L1].|
|Correctness|Survives. Identical token sequences, positions and cache identity required. No new consistency claim [L34].|Survives. Require full coverage and count original requests [L1] [L2].|
|Feasibility|Open. Need exact traces, coarse hashes insufficient [L32].|Open. Need accessible repair implementation and topology [L1].|
|Relevance|Open. Production DCP exists [L36]. Exact repeated tails unknown.|Open. Incident study [L12] does not establish target node loss frequency.|
|Scoop|Open. Check hybrid and GPU alignment changes [L21] [L37].|Open. Covariance placement [L243] and elastic EP [L141] are moving.|

## First-pass exclusions

The claim in each row is the full proposed contribution being screened. These failed the unanswered or evidence gate before a build was warranted. The smallest tests describe what would demonstrate the mechanism, not recommended experiments. For all exclusions the status is KILL as a novelty claim. Compute readiness is immaterial to the cited rejection. Local work would only inspect configuration or traces. Cluster access is unconfirmed and no runtime estimate is justified for a rejected build.

|ID and lenses|Mechanism, why now, question and cheapest test|Decisive attack and scale caveat|
|---|---|---|
|C3 · 16/21/23|Can a KV-aware planner predict whether another replica beats wider TP? Sweep matched feasible plans, then lift capacity on 8 GPUs.|Novelty Kills. Analytical and multicluster comparisons exist [L129][L105]. A new fabric alone adds little.|
|C4 · 02/04/10/21|Can a switch threshold prevent losses from temporary KV pressure? Replay one burst through TP shrink versus always switch on one 8-GPU host.|Novelty Kills. Drain threshold [L143], transition headroom [L101], preempt and replay [L103]. Cross-node policy transfer remains untested here.|
|C5 · 06/15/21|Can distinct plans reduce TTFT and TPOT at fixed device count? Compare split and chunked service across two groups.|Novelty Kills [L30][L90][L29]. Added network contention would require a sharper question.|
|C6 · 09/10/16|Can unequal nodes contribute without lockstep? Partition by measured layer rate versus equal layers on two unlike devices.|Novelty Kills [L111][L112][L139]. WAN variability may still matter.|
|C7 · 05/19/22|Can replicating experts or omitting remote deliveries save traffic? Count needed destinations versus all-gather at EP8.|Novelty Kills for the counting claim [L341] App G and replication [L241][L320]. Projected deliveries are not real time.|
|C8 · 18/19/24|Can interleaved measurements reverse a standalone collective ranking? Compare single-message loops with a dependent layer on two hosts.|Novelty Kills [L345] §5.2.1. More shapes alone would be replication.|
|C9 · 01/12/14|Can serving continue after partial EP loss? Fail a rank in an EP group versus full restart.|Novelty Kills [L1][L3][L60]. Whole-node loss is also covered. The narrower C2 was separately reviewed.|
|C10 · 08/10/22|Can co-activation-aware replicas preserve MTP while improving balance? Compare routed and forced-balanced prefill and decode on one EP8 group.|Novelty Kills [L222][L243]. Changing selected experts violates the requested function.|
|C11 · 05/18/21|Can partial cache hits eliminate DCP rounding? Probe a prefix one sub-block short of a virtual boundary on two devices.|Adjacent Kills as generic mechanism [L21][L72][L73][L74]. Uniform GPU support and cost still need checking for C1.|
|C12 · 04/08/13|Can changing draft length with stage balance remove PP bubbles? Compare PP2 with a tuned static partition and fixed speculation.|Novelty Kills [L41]. Cross-host causal attribution is a different study.|
|C13 · 15/19/20|Does activation compression become harmful on faster fabrics? Compare identical tensors and quality on PCIe and NVLink.|Novelty Kills the general observation [L301]. A clean link-only intervention would improve attribution but lacks a new decision here.|
|C14 · 05/07/13|Can a decode rank drain for an old long request without reserving every rank? Compare one aged request plus small arrivals against immediate dispatch.|Novelty Kills [L40] §4.3 and App A. Smaller deployments may see no starvation.|
|C15 · 17/20/23|Can smaller checkpoints win by admitting more despite slower kernels? Match batch and then saturate two GPUs.|Novelty Kills [L43][L20]. Widening, quality and bandwidth need separate controls.|

### Remaining attacks on excluded claims

The novelty veto stands independently of these checks. The cells record the strongest additional objection or open test. S means Survives that objection only, N Narrows, O Open with the next check, K Kills. Evidence and scope are the matching row above. Hardware and access are Open for every row, with the smallest configuration given above. A scoop concern describes overlap, not proof of a deployed feature.

|ID|Novelty|Adjacent|Combination|Simplicity|Scale|Oracle|Correctness|Feasibility|Relevance|Scoop|
|---|---|---|---|---|---|---|---|---|---|---|
|C3|K|S model-specific|N queue effects|O static grid|O arrivals|O plan regret|S fixed outputs|O access|S observed|O planners|
|C4|K|S transient fit|N timing only|O drain|O WAN|O free switch|O atomic boundary|O access|S measured|O dynamic layouts|
|C5|K|S phase split|N link|O chunking|O switch contention|O free transfer|O KV mapping|O access|S deployed|O phase engines|
|C6|K|S flow|N jitter|O exclude slow peer|O WAN|O flow bound|O move state|O access|S measured|O mixed vendors|
|C7|K|N multicast|N actual time|O local filter|O fan-out|O free delivery|O exact route|O access|S trace|O runtime|
|C8|K|S delayed waits|N new patterns|O dependent replay|O congestion|O free sum|O precision|O access|S measured|O libraries|
|C9|K|N storage|N deadlines|O hot host|O survivors|O free restore|O client retry|O access|S deployed|O elastic EP|
|C10|K|S covariance|N acceptance|O static|O wide EP|O fixed routing|O output check|O access|S measured|O split PRs|
|C11|N single group|K|N cost|O smaller page|O long decode|O lost suffix|O rollback|O access|S reported|O upstream|
|C12|K|S pipeline|N WAN|O tune chunks|O more stages|O perfect fill|O accept rate|O access|S measured|O scheduling|
|C13|K|S coding|N quality|O skip compression|O wider TP|O saved wire time|O accuracy|O access|S measured|O kernels|
|C14|K|S aging|N affinity|O FIFO|O skew|O no queue|O page accounting|O access|S replay|O routers|
|C15|K|S precision|N admission|O batch cap|O longer history|O infinite KV|O quality|O access|S measured|O formats|

**Unpromoted leads.** Gray-device ejection needs a trustworthy distribution of slowdown duration and a cheaper detector than timeouts. Progress reversal [L311] is an acknowledged hazard. A live incidence study first needs observable progress with bounded perturbation. [L341] explains why naive tracing is unsafe for timings. Per-layer search, replicated activation elision and compiler support remain landscape branches, not validated gaps.

## Pass 2 · Final decisions

[Panel arguments, query logs and verification](pass2/review.md). The status applies to the question on each card. No selector or placement implementation is recommended. Excluded broad mechanisms remain excluded. See [proposals](proposals.md) for the resource fields, scoring rules and the information available to each control.

|Attack|C1|C2|
|---|---|---|
|Novelty|Survives narrowly. Degree selection exists [L44], as does the bound [L74]. Test incremental decision value only.|Survives narrowly. [L2] already names the goal. [L60] demonstrates recovery. Require post-overlap benefit at fixed healthy cost.|
|Adjacent|Survives. Granularity analysis [L410] does not establish a serving decision.|Survives. Scatter [L71][L80] is a baseline. The conflict with healthy locality [L241] must be real.|
|Combination|Survives. Virtual page and distinct capacity change under the same switch [L69][L36].|Survives. Healthy and failed routes share limited slots and links [L1][L241].|
|Simplicity|Open. Try direct counts, smaller pages and native fine hits [L72][L73].|Open. Compare randomized spread, one swap and overlapped host reload [L405][L60].|
|Scale|Open. Test short extensions and long outputs. [L411] is aligned.|Open. Exclude entire hosts with multiple surviving sources [L415].|
|Oracle|Open. Test whether free recovery of the bounded lost suffix can flip any choice [L74].|Open. Keep retry, remove exposed transfer. 219–371 ms [L60] already fails the proposed absolute margin in that regime.|
|Correctness|Survives. Keep model and namespace fixed. Check final token and exclude incompatible paths [L70][L414].|Open. Require surviving sources, valid slots and exactly-once accounting [L415][L412].|
|Feasibility|Open. [L66] supports local screening. Hardware and tokenized sessions unconfirmed.|Open. Route records and isolated RDMA cluster unconfirmed [L1].|
|Relevance|Open. Need frequent decision changes, not merely real hit traces [L48].|Open. Require an outage target or incident economics [L12].|
|Scoop|Open. Recheck [L74][L404] before hardware work.|Open. Recheck [L79][L81][L406][L412] before hardware work.|

## Shortlist and independent ratings

|Priority|Evidence and confidence|Impact and depth|Feasibility and reproducibility|Thesis fit and risk|
|---|---|---|---|---|
|1 C1 MEASURE-FIRST|Low gap confidence. High confidence in the alignment rule [L69], low evidence of decision regret. Production relevance medium [L66].|Medium potential impact if a choice reverses. Medium depth from combining residency, suffix cost and queue response.|High feasibility of a cheap screen, moderate for a live study. Public traces reproducible at 16-token granularity. Backend portability uncertain.|Medium only if it beats the deterministic rule. High scoop risk [L74]. Local screen runnable, GPU validation blocked.|
|2 C2 MEASURE-FIRST|Low gap confidence. Recovery is real [L1][L60], placement-sensitive outage cost weakly supported. Fleet relevance unconfirmed.|High conditional impact for strict continuity. High depth from failure-domain feasibility, placement and critical paths.|Low feasibility of a decisive test today. Low reproducibility without a partner and instrumented failure stack. High test cost.|Low near-term fit. High scoop risk [L412]. Blocked on data and cluster. A negative free-transfer bound should end it.|

The rank orders screening value under low confidence. No evidence yet warrants choosing either as a thesis. Recheck the gates before any E record.
