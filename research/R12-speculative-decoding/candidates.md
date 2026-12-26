# R12 questions and first review

## C1 · Does admission hide a change in acceptance?
L-04/08/13. LightSpec skips mixed newcomer batches and updates shared survival only at eligible full width [L14]. Under short-request churn, can feedback age predict and reduce lost SLO-compliant completions vs newcomer-only masking, TableTune exploration/decay [L18], SGLang [L3], ECHO and exact LightSpec, preserving exact outputs? Hypothesis: joint budget selection hides the very depths needed after a shift. Replay acceptance tapes with matched load and varying admission clustering. Kill if fresh full information cannot buy 5% or masking closes the gap. Local replay, one GPU for causal claim. Main threat is a one-line fix.
## C2 · Who pays for relaxed verification?
L-08/11/13. Length inflation [L16] changes the offered work. Can we predict a sign reversal between relaxed users' own speedup and strict users' deadline goodput at fixed arrivals, answer quality and hardware vs exact-only, length-matched replay, fair token charging [L19], slack scheduling [L28] and simple partitioning? Hypothesis: burst-correlated extra residence matters beyond total tokens. Compare paired client traces on one GPU with exact and approved relaxed reasoning traffic. Kill if ordinary length accounting explains harm or quality constraint fails. Local traces only, real mixed service unconfirmed.
## C3 · When does flexible pairing lose?
L-02/06/09/15/16. NebulaSD already estimates state readiness, moves KV and measures exposed waits [L15]. Can correlation between simultaneous draft and target migrations across a shared uplink predict when fixed affinity beats flexible scheduling in SLO completions per accelerator, beyond per-transfer estimates, measured link queues, hysteresis and static partitioning? Hypothesis: correlated bursts make both stages miss overlap windows together. Replay transfer deadlines then paired two-host tests with equal mean bytes and controlled cross traffic. Kill if ordinary queue prediction suffices or paths never share a bottleneck. Multi-node access unconfirmed.

### First attacks, in checklist order
Attack | C1 | C2 | C3
---|---|---|---
Novelty | Narrows to mixed update exclusion [L14][L18] | Narrows to bystanders [L16] | Narrows to joint misses [L15]
Adjacent | Open, compare bandit [L26] | Open, fit fair cost [L19] | Open, test prefetch slack [L28]
Combination | Survives, actions censor feedback [L14] | Open, match lengths [L16] | Open, separate paths [L15]
Simplicity | Open, mask [L3] | Open, charge tokens [L19] | Open, sticky queues [L15]
Scale | Open, measure eligible gaps [L14] | Open, sweep saturation [L8] | Open, rate sweep [L15]
Oracle | Open, reveal all progress [L14] | Open, erase extra work [L16] | Open, free transfers [L15]
Correctness | Survives, leave verification unchanged [L14] | Open, quality gate [L16] | Open, audit versions [L15]
Feasibility | Open, obtain GPU [L14] | Open, mixed runtime [L16] | Open, obtain hosts [L15]
Relevance | Open, measure churn [L14] | Open, establish co-residency [L19] | Open, establish topology [L15]
Scoop | Open, track [L21][L22] | Open, track [L16] | Open, track [L15]

## Pass 2 and ranking

All four reviews, the search terms, dissent and source rulings are in [pass 2](pass2/review.md). [Proposals](proposals.md) supplies the variables, resource cards, baselines, negative-result interpretation and frozen decision rules for C1–C3. These are test priorities. None clears an experimental gate.

|Attack|C1|C2|C3|
|---|---|---|---|
|Novelty|Narrows to omission of otherwise informative incumbent observations [L228][L59]|Narrows to endogenous residence after direct peer cost [L38][L16]|Narrows to placement prediction beyond measured crossover [L15]|
|Adjacent|Narrows, partial update familiar in databases [L406]|Narrows to residual after isolated-share protection [L409]|Narrows, slack and coflows exist [L40][L403]|
|Combination|Survives as a causal question, decision affects eligibility [L14]|Open, compare matched trajectories [L38]|Open, verify joint dependency [L408]|
|Simplicity|Open, mask and expire exact keys [L59][L18]|Open, cap thinking and charge work [L49][L19]|Open, compare static partition [L50]|
|Scale|Open, measure key reuse in live batches [L14]|Open, verify quality at natural lengths [L45]|Open, shared versus separate paths [L15]|
|Oracle|Open, audit trajectory support [L231]|Open, remove incremental residence [L16]|Open, test free transfer ceiling [L15]|
|Correctness|Survives conceptually with unchanged acceptance. Verify state [L327]|Open, quality veto and exact isolation [L16]|Open, audit ownership on movement [L32]|
|Feasibility|Open, obtain live GPU time [L42]|Open, per-request implementation and service access [L37]|Open, multi-host transfer logs [L15]|
|Relevance|Open, measure actual churn [L31]|Open, require credible mixed use [L49]|Open, show repeated shared migrations [L50]|
|Scoop|Narrows to measurement, fast adoption [L46][L52]|Open, track proposal [L29][L37]|Open, track partitions [L50]|

|Priority|Public gap|Evidence for problem|Impact|Depth|Feasibility and cheap test|Reproducibility|Thesis fit|Scoop risk|
|---|---|---|---|---|---|---|---|---|
|1 C1 MEASURE-FIRST|Low, near substitutes [L52]|Medium for omission [L229], low for harm|Medium if frequent|Medium, selection and control|Medium overall, cheap local support audit|High for rule, medium for real traces [L231]|Medium only if transferable|High [L410]|
|C2 MEASURE-FIRST, conditional|Low [L38]|Low for joint harm, strong for length change [L16]|Medium if mixed service exists|Medium, causal attribution|Low until quality and deployment gates, cheap paired length screen if available|Medium, sampling and model drift|Low until a useful relaxation wins|High [L37]|
|C3 MEASURE-FIRST, conditional|Low [L40]|Medium for transfer stalls [L15], low for new predictor|High potential only if pooling is deployed|High, coupled resource dependencies|Low, traces and multi-host control missing|Low, topology-sensitive|Low without partner|High [L407][L408]|

C2 and C3 are tied as conditional leads. They have no verified deployment premise for the specific study. C1 leads on the availability of a falsifier, not proven upside. All upside ratings are hypotheses. No meaningful lower bound on service improvement has been established.

## Screened out before the panel

Each row is a deliberately narrow claim, rejected at the first conclusive gate. The last column is the falsifier or condition for revisiting it. No hardware is required to settle the stated prior-art objection. Compute for a different, revived question is unestimated and access unconfirmed. No pass 2 for a failed first gate.

|Card and lenses|Question and reason it looked plausible|Disposition and evidence|Shortest check or changed condition|
|---|---|---|---|
|C4 01/03/12/14|Can a new rollback checker expose processor state errors after rejection?|KILL novelty. Branch-aware contract probes [L327], grammar failures and fixes [L333][L334][L336][L337], R04|Only revisit a demonstrably different state transition. Exact replay at each rejection boundary|
|C5 04/08/16|Can batch-aware draft depth prevent throughput collapse?|KILL novelty. [L34][L18][L3]. Runtime propagation matters [L30]|Hold graph path constant, as E07 demands|
|C6 08/10|Can a router learn to choose drafts online using acceptance?|KILL novelty. [L108][L27][L411][L55]|Beat all-expert feedback after charging residency and training|
|C7 05/08|Can compressing draft KV alone free capacity?|KILL premise of automatic conversion. Stored savings without peak relief [L328], R11-C3|Demonstrate fewer peak allocations at an admission threshold|
|C8 06/09/10|Can a shared draft pool balance multiple targets?|KILL novelty [L211][L15], R05|C3 tests a distinct placement prediction, not pooling|
|C9 04/11/13|Can a verifier budget protect one user from another's speculation?|KILL broad novelty [L38][L13], R05-C9′|C2 requires an output-length effect beyond direct delay|
|C10 05/08/11|Can agent drafts retrieve a previous edit from a session index?|KILL novelty [L106][L107][L157]|Actual job time with prefix caching enabled and scoped access is different. R11-C1 overlaps|
|C11 08/16|Can a single fused sampler accelerate mixed sampling?|KILL broad novelty [L319][L331]|Measure end-to-end gains after an equivalent fused baseline|
|C12 04/17|Can accepted work predict energy savings at fixed batch?|KILL novelty [L219]. R11-C2 already asks about service transfer|Reopen there with measured idle-adjusted service traces|
|C13 01/05/12|Can linear-attention rollback avoid saving every recurrent state?|KILL novelty [L224], R04-C8|Require an incompatible state architecture|
|C14 04/08|Can hazard modeling handle full acceptance as censored feedback?|KILL novelty [L410]. C1 treats deletion of whole observations|Recover omitted incumbent feedback beyond position censoring|
|C15 07/13|Can speculation be disabled under heavy demand?|KILL broad novelty [L209][L17], R04-C1|Separate disabling from actually reclaiming capacity|
|C16 08/16|Can a target train extra heads or predict parallel draft blocks?|KILL broad novelty [L102][L110][L105]|Compare equal training tokens, hardware and target quality|
|C17 08/12|Can joint block verification improve exact progress over local rejection?|KILL novelty [L304][L313]|Show lower wall time after scoring and sampling on a new constraint|
|C18 06/15|Can moving the draft to the edge hide network cost?|KILL generic novelty [L39][L213]|Distinguish payload transfer from per-round KV migration|
|C19 05/16|Does large batch size always make speculation unattractive?|KILL universal premise [L202][L210]|Hold context, KV representation and attention implementation constant|
|C20 04/08|Can scheduling optimize agent job duration rather than isolated requests?|KILL broad novelty [L24]|A new claim needs real tool dependencies and matched tool outcomes|

### Search keys

C1–C3 search logs are in pass 2 and [coverage](coverage.md). For the early exclusions see [proposal families](frontier/alg.md) for C6/10/16, [verification](frontier/ver.md) for C4/7/11/13/17, [systems](frontier/sys.md) for C5/8/9/12/15/18/19 and [adjacent work](frontier/adj.md) for C14. C20 used agent job completion time, joint scheduling and speculative decoding. Screens establish the existence of an approach. They do not certify its claimed performance.
