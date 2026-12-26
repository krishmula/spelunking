# Coverage and evidence audit | 25 December 2026

This record spans KV cache optimization and speculative decoding, separately and together. The review is deliberately broad and uneven in depth. It supports decisions about **what to screen**, not a publication-priority claim.

## Counts and how to use them

|Unit|Count|Interpretation|
|---|---:|---|
|Catalog records|807|Canonical URLs or arXiv IDs after deduplication, including unchecked leads.|
|Index only|593|Titles from discovery indexes. No technical evidence. Some may be peripheral, renamed or misindexed.|
|Screen|161|Opened publication pages, abstracts or selected material. Useful for identifying mechanisms. No exclusion inferred from a screen.|
|Targeted|53|Full-text sections, figures or tables inspected, including relevant supplements where available. Depth varies. This does not mean 53 line-by-line audits or reproductions.|
|Distinct inspected scholarly works|214|161 + 53, including surveys, adjacent systems papers, technical reports and theses. Not 214 peer-reviewed inference papers.|
|Publication evidence entries|221|Seven extra observations on the same works across independent searches.|
|Other evidence entries|39|26 repository entries, 8 engineering entries, 5 secondary discovery indexes. An issue and its follow-up can appear separately.|
|Ledger entries|260|221 + 39. A quote supports only its stated scope.|
|Candidate decisions|23|Two MEASURE-FIRST, fifteen KILL and six parked. Three questions reached the independent review.|

Use [literature.tsv](literature.tsv) as the publication index. Match any comma-separated evidence ID to [ledger.tsv](ledger.tsv) and the representative ID in [matrix.tsv](matrix.tsv). [Limitations](limitations.tsv) contains targeted studies only. Unknown, question marks and joint fields are explicit missing or combined observations. They never imply an experiment, release or future direction was absent. Venue often denotes the source inspected. The date on arXiv can describe initial submission while the current title and results reflect a later revision. No systematic proceedings crosswalk was available.

Duplicate pairs are L7/L214, L8/L225, L15/L230, L132/L305, L150/L304, L159/L207 and L210/L312. Retain both evidence IDs. One indexed AdaServe alias was folded into its EuroSys record. Deduplication uses stable IDs and normalized titles. Different names or independently assigned identifiers can still hide overlap. The raw [discovery extract](frontier/index.tsv) is intermediate. Four malformed month IDs excluded from the canonical file. Metadata probes, search results, failed opens and excluded tangents are outside the ledger counts. The ledger records retained evidence, not every HTTP request.

## Search sequence

1. Started with surveys [L10] [L18] [L54], exact sampling, paging and production engines. Independent searches split algorithms, KV and serving before earlier candidates were consulted. This reduced direct anchoring, though directory names were visible.
2. Extracted arXiv links and headings from five public reading lists [L70] [L71] [L72] [L73] [L74]. Separate initial query families included KV cache survey system-aware, speculative decoding co-design, invalidated KV under disaggregation, energy under goodput, negative speedups, draft KV retention and token streaming. Lists provide discovery only.
3. Followed baselines and subsequent comparisons in both directions. Examples include sinks and SnapKV to MagicDec, sparse verification to ASPIRE, VeriCache to Coda, original sampling to block verification, draft retention to later vLLM fixes and the December comment. Related-work sections and explicit follow-ups were used. There was no exhaustive citation-index crawl.
4. Revisited coding agents, reasoning, semantic acceptance, cold-state recovery and energy separately. Details in the [algorithm](algorithm/map.md), [cache](cache/map.md) and [serving](serving/map.md) search notes. Sought contradictory baselines, failed speedups, solver overhead, thermal and energy accounting, and traces. A stratified index pass sampled recent and early IDs by section. Some probes returned adjacent model training or unrelated tasks and were left outside the evidence set.
5. Read previous [R and E decisions](prior.md), generated cards and compared studies separately in [synthesis](synthesis.md). Reviewed representative public code and issue updates, including a negative case. Three fresh reviewers attacked the same three questions using [57 recorded search strings](pass2/queries.tsv). Read reviewer leads separately, keeping checked evidence and excluding inaccessible claims. See [candidate rulings](candidates.md).
6. Repeated full-text semantic queries for board energy ranking under bursts, residual draft value after stabilization, and idle draft capacity with shared prefixes. Repeated web queries combined Callo, PORTAL, elision and StaleSpec, energy per accepted token with idle and wake costs, and K=0 oscillation with capacity controls. Results converged mainly on [L1] [L3] [L336] and implementation documentation [L80] [L81]. The last two approaches added baseline details without establishing a new answer to C1 or C2. The wider search still found mechanisms late. Local diminishing returns on those questions do not imply field-wide saturation.

## Strength and blind spots

|Coverage|Assessment|
|---|---|
|Strongest|Exact verification and alternative drafters, KV representation and retrieval, serving under load, offloaded speculation, vLLM dynamic control, selected energy comparisons. Strong means multiple primary checks with negative controls, not complete replication.|
|Moderate|Agent edits, workload traces, workflow scheduling, heterogeneous placement, edge and compact recurrent state. Agent traces often lack one of original text, service timing, deployment identity or permission for release.|
|Thin|Work stealing, distributed failures and live topology changes, fairness in production, actual fleet prices, other accelerator vendors, multi-node energy, non-English and multimodal deployments. See the lens-by-lens [constraints](constraints.md).|
|Source diversity|Systems and ML papers dominate. Adjacent database replacement [L61], network hedging [L60], client speculation [L31], flash admission [L30], cluster fragmentation [L413], Berkeley dissertation [L32] and Chalmers master's work [L33] are examples. Journal, workshop, industrial design document, independent reproduction and thesis coverage remains selective.|
|Access|GitHub connector disconnected. Public pages and raw files worked, one REST query hit a rate limit. SGLang documentation paths moved, cookbook checked instead. StaleSpec OpenReview presented a browser check and the mirror did not open. A reviewer reported 403 for a redraft DOI. [L456] is the project page only. Private fleet telemetry, unshared author code and closed services remain unknown.|
|Verification|No runs, simulations, code reproduction, artifact builds or bookings. Results are author reports. No assumption that a PR ships, every issue is current, or an absent metric was never collected. Only confirmed model identities count toward cross-model independence. Claude quota was unavailable.|

The next literature work with highest decision value is obtaining StaleSpec's primary text, checking concurrent release notes and tracing forward citations to [L309] [L350] [L441]. Recheck the controls at the exact deployment revision before interpreting a future measurement.
