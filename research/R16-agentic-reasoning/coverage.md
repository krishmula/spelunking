# Coverage and uncertainty · 26 December 2026

## Counts and interpretation

|Stage|Count|How to audit|
|---|---:|---|
|Discovery leads in a separate citation and topic harvest|828|[Discovery](discovery.tsv). 392 had locally captured metadata. 59 overlap the reviewed catalog. Remaining 769 are leads of mixed relevance, including unrelated citations.|
|Distinct paper candidates across harvest and catalog|996|828 + 227 − 59. An upper inventory of identifiers, not a count of relevant studies.|
|Papers screened, inclusive of deeper reviews|227|[Catalog](catalog.tsv) filtered to paper and preprint. 211 were consulted as arXiv versions. A later venue was not inferred.|
|Screen only|135|Abstract or targeted source passages. No inference about absent experiments.|
|Substantively reviewed papers|92|79 preprint versions and 13 papers or journal articles with structured methods, findings and boundaries. Plus one separately counted PhD thesis.|
|Detailed evidence entries|95|[Matrix](matrix.tsv) and [limitations](limitations.tsv). Two independent entries each for PACE and intra-request branch orchestration. 93 distinct works including the thesis.|
|All canonical sources|288|227 papers, one thesis, 51 repository or documentation sources, five engineering sources, three trace resources and one secondary lead.|
|Evidence entries before deduplication|302|[Evidence](evidence.tsv) retains independent readings. [Crosswalk](crosswalk.tsv) maps every original ID to [ledger](ledger.tsv).|

Identity uses arXiv number across versions, abstract and PDF, or source URL otherwise. A paper and its software are different resources. Different publications of a project can still share data. This is not a count of independent replications. The thesis uses the checker's paper category in the ledger and its own category in the catalog. Frontier files use original IDs. L2045 was deliberately skipped. Empty fields mean unknown, unextracted or combined with another field. Use the source matrix for wording and the ledger for URLs. The discovery set is a separate harvest, not a serial funnel.

## How the search evolved

Independent passes covered reasoning, scheduling, state, production code, adjacent systems and economics alongside workload and replay inspection. Starting terms included test-time compute, meta-generation, process reward, overthinking, program serving, intercept, pause/resume, KV TTL, tool progress, prefix mutation, sandbox, fork/join, coflow, retry tax and energy per goal. See [reasoning query trail](frontier/reason-search.tsv), [state screen](frontier/state-screen.tsv), [scheduling sources](frontier/schedule-sources.tsv), [production trail](frontier/production.md) and [review queries](pass2/panel.md).

Backward tracing used arXiv identifiers in downloaded texts and topic indexes. Forward follow-up used named systems, competing papers, implementation links and issue-to-PR tracing. No exhaustive citation index or semantic nearest-neighbor corpus was available in this record. Final targeted searches combined “selection loss” with agent tool queues and retries, “shortest” with timing reorder and SART, and the exact arrival-conditioned voting title with OpenReview. These returned unrelated serving results or the same mirror. The independent review did change the picture materially [L7001] [L7008]. Diminishing returns apply to the last targeted searches only. The broader discovery inventory is not exhausted.

## Strength of coverage

- **Strong within the sample.** Coding agents, parallel reasoning, shared prefix lifetime, admission, tool delays, task scoring, replay, energy accounting and scheduling. Read the seven frontier matrices for detailed designs and anchors.
- **Moderate.** Cross-agent sharing, RAG, graph search, reward models, tool speculation, human interruption and crash recovery. Checkpoint contracts do not establish remote effects. Most accessible trace detail concerns coding. The broad model and hardware evidence comes from different workloads.
- **Thin.** Longitudinal human outcomes, multimodal and voice agents, proprietary production scheduling, end-to-end energy at the wall, migration under topology change, database side effects across providers, formal limits for adaptive stopping, workshops, master's theses, independent reproductions and historical abandonment. These are coverage limits, not novelty claims.
- **Access limits.** The primary OpenReview PDF for [L7100] could not be recovered. The mirror is discovery only. [L7010] was available as an abstract. Some framework documentation redirected or returned 404 as recorded in the production notes. No private provider traces, lab allocations or external validation runs. Code links indicate reported availability unless the implementation itself has a separate ledger entry.
- **Evidence discipline.** A substantive review means targeted full-text inspection, with sections and appendices used where relevant. It does not mean every supplement was fully audited. Combined author-scope fields can include reviewers' caveats. No absence claim rests on an abstract. No pooled performance estimate, universal waste percentage or field-wide adoption rate is supported.

The next update should prioritize the primary arrival-selection manuscript, newer AgentServeSim tool models, observed retry distributions by class and public paired outcomes. Withdraw either question if a direct controlled decision test is published.

The interrupted staging directory was preserved at [the audit copy](../../.audit/r16-interrupted/constraints.md). It used R15 provisionally. R16 is the sole active record for this investigation.
