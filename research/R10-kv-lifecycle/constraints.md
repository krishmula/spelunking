# R10 · T-01 KV cache optimization
2026-12-25. Discovery. Thesis and systems paper, assume one year. Design only. Local Apple hardware, GPU and trace access to verify. User requested all relevant lenses. Include all, plus numerical fidelity, representation, workload drift and measurement validity.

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

## Final coverage, December 25

Record complete as a scoped review, no experiment. Local machine verified by system query as Apple M5, 16 GiB. NVIDIA, cluster, private traces and exact fork data unconfirmed. One-year planning assumption only. No previous candidate guided the independent initial streams.

### Search trail

|Wave|Discovery route|What changed|
|---|---|---|
|1|Independent representation, movement and reuse subagents plus allocation review. Surveys [L3] [L4] [L126] [L127], PagedAttention, vAttention, hybrid page design, memory hierarchy and failure queries.|Split logical retention from physical reclamation, reuse from restore and movement from safe ownership.|
|2|Four GitHub indexes, then DataCite DOI lookups. Follow references from [L15] to [L13], [L21] to [L233] and [L618], and follow-on comparisons of CacheBlend [L204] in [L304] and [L324].|Discarded several coarse directions. References are discovery leads until opened.|
|3|Independent hardware, adjacent systems and synthesis subagents. Thesis repositories, workshops, industry tracks, traces, cache replacement, RDMA and device lifecycle. Search details in frontier notes.|Added energy boundaries, trace censoring, completion semantics and simple controls.|
|4|Three completed panel reviews with fresh [queries](pass2/queries.md). Direct source checks, raw upstream docs, code and PDF sections.|Hit discontinuity measured, state intervention already done, admission credits already proposed.|
|5|Separate title search and targeted PDF checks [L701] to [L716]. Follow-up terms included writeback, document edits, public prefix cost attribution, video invalidation, joint state quantization, transfer and deterministic scheduling.|Added direct transplantation control, split-free replay, joint scheduling bounds and cost attribution.|
|6|Hybrid precision goodput predictor, GDN 784 1568, TTFT planner, block-size simulator and prefix reuse. Rechecked [L319] and [L320], opened [L801].|Mostly existing working-set, reuse and padding results. Added a simple replay baseline. No new design family in this targeted round.|

The last rounds increasingly returned variations on known controls for C4–C6. The late transplant and exact replay findings rule out a claim of global saturation. Citation tracing was targeted, including forward searches by method name. No complete citation graph, paid-index systematic review or embedding-based search was performed. Search matched conceptual analogies and alternate terminology. No full negative reproduction campaign. Search snapshots and rapidly revised manuscripts need refreshing before proposal submission.

### Counting and provenance

- [literature.tsv](literature.tsv) holds 1,089 deduplicated discovery records including one separately identified MIT thesis. 124 have evidence, comprising 123 paper-level works including reviews and two adjacent abstract checks, plus the thesis. 965 are discovery only. Inclusion in discovery does not establish relevance or peer review. Adjacent topics include video generation, training and modeling. Do not count these as 1,089 substantive reviews.
- [matrix.tsv](matrix.tsv) holds 127 observations for those 124 works. CacheBlend, Preble and Penelope each received two reviews. [ledger.tsv](ledger.tsv) holds 179 unique source URLs including 55 other sources. Repeated independent readings of two issues and three papers use [aliases](frontier/aliases.tsv). Join on ledger_id. The original per-stream TSVs preserve local observation IDs. Quotes are short primary excerpts, often from abstracts. Consult the matrix and detail files for actual methods and locators.
- Discovery indexes were [October2001](https://github.com/October2001/Awesome-KV-Cache-Compression), [TreeAI-Lab](https://github.com/TreeAI-Lab/Awesome-KV-Cache-Management), [Zefan-Cai](https://github.com/Zefan-Cai/Awesome-LLM-KV-Cache) and [jjiantong](https://github.com/jjiantong/Awesome-KV-Cache-Optimization). Metadata resolved through [DataCite](https://api.datacite.org/dois). Prefix 10.48550, titles containing KV cache and KV-cache, prefix caching, key value cache, KV offloading, KV compression, sparse attention AND inference, hybrid LLM AND serving, KV transfer, KV reuse, inference AND paged attention. Nine pages requested for KV cache, up to 100 records per other query. Pages can overlap. Supplementary records screened for cache terms in title or abstract. Lexical tags are keyword matches for navigation only.
- Dedup uses unversioned arXiv IDs, followed by normalized title checks. Matched TaDA proceedings to its arXiv record. Grouped two TraCT IDs and two XStreamVGGT IDs conservatively by title and first author. See related_record for alternate IDs. The cross-layer thesis and paper are separate publications from overlapping research, never independent replications. Revised titles and different identifiers can still hide duplicates. Date is repository date where available. Publication venue is recorded only where checked. Unknown fields, including hardware count, omitted metrics, artifact operability or reproducibility, mean unverified. Most formal proceedings, PhD theses and private engine deployments were not independently audited.
- Access limits included GitHub API throttling recovered by HTML, a reviewer’s docs rate limit recovered with raw source, and an uninformative NVIDIA multimodal documentation fetch. No deployment state inferred from an open issue, closed PR or mutable main branch. No private incident rates. Most PDF reviews were targeted passages, selected appendices and tables. The thesis, some adjacent sources and some discovery checks are metadata or abstract only. No consequential absence claim depends on a missing field.

### Coverage by lens

|Depth in this sample|Lenses and checks|Open boundary|
|---|---|---|
|Deepest|L-01 checkpoints [L7] [L12] [L703], L-05 hierarchy [L201] [L215], L-06 disaggregation [L203] [L218], L-16 placement [L2] [L503], representation and fidelity [L104] [L701]|Hardware portability and simultaneous quality, energy, queue and correctness measurements|
|Substantial|L-04 admission [L313] [L616], L-10 balancing [L207] [L220], L-11 isolation [L311] [L312], L-12 ownership [L212] [L621], L-13 queueing [L221] [L622], L-14 recovery [L210] [L711], drift and measurement [L115] [L128] [L325]|Missing fleet rates, public/private reuse mixes and online interactions|
|Brief|L-02 migration [L205], L-03 preemption [L1] and E02, L-07 leases [L235] [L236], L-08 speculation [L317] [L318], L-17 power [L507] [L508]|Long sequences of failures, verification across backends, whole-node energy and shared power caps|
|Thin|L-09 stealing via related routing only [L207], L-15 topology [L210] [L629]|No systematic sweep of work stealing or live resharding. No rejection follows from thin coverage.|

### Prior records read after initial discovery

Used dossier summaries, decision tails, E record findings and index. Prior measurements were not rerun. R01 concerns warm and thrashing states. Separate warmup trajectories in C5. R03 and E02 concern self-recovery after preemption. Only pilots ran, so avoid assuming a known rate. E04’s scripted prefix deferral benefit largely vanished on E06’s held-out window. Do not revive deferral without real sibling pressure. E05 found no layout victory over a noisy copy control. E00 gives a short-prompt case dominated by weights matmul. E01 remains planned. E07’s depth result changed with backend dispatch, motivating matched kernels.

R04 found no general speculative systems survivor. R05 concerns suffix sharing across tenants, R06 draft hardware faults, R07 draft vocabulary and tool decisions. Keep provenance, hardware error and vocabulary separate from state fidelity. R08 tests fair tuning of split serving, so charge direct profiling. R09 already studies stale routers, so avoid claiming routing anew. The changed condition in C5 is recurrent checkpoint granularity tied to attention format, with new measured boundary evidence [L607]. It does not revive any earlier negative experiment. No R02 directory or E03 record was present at the initial inventory. R11 appeared during work and was left untouched.
