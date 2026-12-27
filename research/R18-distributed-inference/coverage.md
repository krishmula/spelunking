# Coverage and audit guide · 26 December 2026

## Counts

|Unit|Count|Meaning|
|---|---:|---|
|arXiv search results on 22 pages|1,650|Repeated matches before union. One page per query, maximum 200.|
|Distinct arXiv IDs on those pages|1,254|Includes unrelated results, especially generic scaling terms.|
|Catalog records after additional sources and deduplication|1,330|Paper identities by arXiv ID or source and normalized title, not 1,330 verified relevant papers.|
|Discovery only|928|Unassessed. Exclude from claims.|
|Title screen only|235|Potential relevance on title. Not opened as evidence.|
|Opened source screen only|128|Paper page, abstract or selected passage. Supports only what was read.|
|Substantive paper reviews|39|Targeted full-text extraction with evaluation context. 41 reviews across four branches, two overlaps.|
|Papers screened at any level|402|235 + 128 + 39. Of these 167 have opened evidence.|
|Evidence ledger|229|167 paper sources, 49 repository items, 8 engineering sources, 4 trace descriptions and one thesis discovery source. No unverified citation counted.|
|DistServe citation edges|228|28 backward and 200 forward from OpenAlex. 67 normalized title matches. Edges are leads only, outside the paper counts unless separately cataloged.|

The paper count uses 23 proceedings pages or otherwise identified publications and 144 preprint sources. It does not measure peer-review status of every arXiv work. 36 of the 39 detailed extractions use arXiv as venue of access. The ledger keeps separate pages for documentation and raw code, release versus main, and issue versus implementation. They are not independent experimental confirmations. The [R17](../R17-distributed-parallelism/literature.tsv) crosswalk uses the same URL or arXiv ID only. Of R18's catalog records 646 have such a match. A missing match does not mean new research. R17 title-only hits without a durable identifier need manual reconciliation.

## How to use the files

- [literature.tsv](literature.tsv) gives mutually exclusive depth labels. Filter review first. D identifiers are discovery rows only. Q1 means the first data line of [search.tsv](frontier/search.tsv). Search queries are reproducible but index order changes. Titles, dates and author spellings are source metadata, sometimes including affiliations. Date may be first posting, indexed submission, conference date or just year, not necessarily PDF version.
- [matrix.tsv](matrix.tsv) gives one row per substantive paper. U means unverified or not extracted. Missing measures describe what a transfer claim would need. They do not establish an omitted experiment. [limitations.tsv](limitations.tsv) separates stated scope, proposed work and interpretation. Some placement rows preserve both author fields together to avoid turning scope into an explicit admission. The excerpt is an evidence anchor, not necessarily a quote about limitations. Precise locators are also in the result, artifact and scope fields.
- [ledger.tsv](ledger.tsv) is canonical. [Other sources](other-sources.tsv) can be filtered independently. Branch ledgers retain original numbering. [Aliases](aliases.tsv) map repeated primary sources, including parallel readings of SPLASH and the Singhania study. See [layout](frontier/layouts-matrix.tsv), [architecture](frontier/arch-matrix.tsv), [communication](frontier/net-matrix.tsv) and [serving and recovery](frontier/lead-matrix.tsv) for the unmerged evidence. Paper claims in those tables are author reports. Real hardware, emulation, analytical calculation, extrapolation and simulation should never be pooled.
- Deduplication used unversioned arXiv identifiers and normalized alphanumeric titles, preserving separately titled works when no clear common identity was available. DistServe's arXiv record is represented by the OSDI page. A title similarity check was applied against opened works. Retitling across venues, title collisions and corrected preprints remain possible. No abstract text dump or inaccessible citation is used as proof. The search index is not a bibliography of all references cited by every paper.

## Discovery rounds and stopping evidence

1. Independent searches began with layout/placement, architecture, collectives and distributed recovery. [Initial map](frontier/initial.md) was written before prior candidate review. Surveys [L11][L132], foundational techniques and engine sources were used to expand the taxonomy. The first three branches document synonyms, negative findings and coverage limits in their own notes.
2. The [citation sample](frontier/citations.tsv) uses OpenAlex work W4391045969, its referenced works and the first 200 citing records. The seed's reported total exceeded the sample. Search API throttling affected an early query. The later citation fetch succeeded. Followed alternative names including Gyges/Amoeba, Helix in placement versus attention, decode token ownership, rank eviction, shadow experts and interrupted requests. Followed implementation issues to PRs and queried failure, slowdowns, unsupported configurations, simulated results and backend reproductions.
3. Last four arXiv query yields were 6, 27, 12 and 3 additional identifiers. **This alone is not saturation.** The newer broad queries still exposed real mechanisms such as PipeLilt, EvoDP, RouteSizer and layer-overlapped CPU recovery. Later independent searches on C1 converged on full-block reuse, hybrid finer hits, cache-aware CP scheduling and a request to pick the maximum valid degree. C2 converged on survivor copies, shadows, DRAM restore, communication repair and storage declustering. Those searches changed the controls more than the two questions.
4. Lead follow-ups used “DCP prefix block hit rate reuse layout autotune”, “Helix partial-block reuse”, “context parallelism reuse granularity selection”, “EPIC EEP shadow repair”, “fault-aware EPLB”, “expert replication anti affinity”, “distributed storage skew replication”, “database skew distributed contention”, “deterministic inference tensor parallel sizes”, “multi tenant interference”, and “master's thesis inference GPU profiling”. New leads [L81]–[L99] checked adjacent mechanisms and relative applicability. Panel search strings are in pass2. No proof of global convergence, novelty or non-adoption follows.

## Coverage by lens

|Lenses|Depth and evidence|Most important remaining limit|
|---|---|---|
|01, 03, 14 checkpoint, recovery, faults|Deep [L1]–[L5][L60], additional [L8]–[L16]|No comparable fleet-wide joint failure and retry trace.|
|02, 10, 15 migration, elasticity, topology|Deep [L101]–[L104][L111][L133][L143]|Limited simultaneous fault and reconfiguration evidence.|
|04, 05, 06, 13 admission, memory, pools, queueing|Deep [L40][L41][L44][L48][L209]|Closed-loop demand changes across layouts. Private prompts.|
|07, 12 reservations and ownership|Focused [L40][L44][L70][L79]|No exhaustive review of connector lifetimes and formal consistency protocols.|
|08, 09 speculation and stealing|Focused [L41][L104][L218][L222][L228]|Limited cross-engine verification with mixed live demand.|
|11, 17, 20 isolation, energy, economics|Brief [L47][L51][L86][L91][L96][L99], energy [L128]|No facility trace or current price comparison.|
|16, 21, 23 placement, partition and capacity|Deep [L111][L128][L129][L208][L209]|WAN trials, mixed vendors, CPU and slow devices need more independent replications.|
|18, 19, 22, 24 metrics, overlap, copies, critical path|Deep [L301][L302][L311][L315][L320][L341][L345][L60]|No single study here isolates all four loss causes on a common trace.|
|Added failure domains and causal attribution|C1 and C2 proposals|No local engine or cluster evidence collected.|

**Where confidence is lowest.** Vocabulary sharding outside TPU, recurrent-state cutover, edge churn, true multi-region inference, enclosures with asymmetric links, journal and workshop coverage, doctoral work, paid datasets, private patches and failed internal implementations. Chalmers master's thesis [L54] was a discovery check. Neither a systematic ProQuest search nor citation-complete dissertation, patent, industrial or non-English coverage was established. An early repository documentation request was rate limited for one reviewer. Raw sources and the relevant docs opened separately. Planning access to source code does not prove reproducibility. Branches and preprints can change. No experimental result was independently reproduced.

## Cross-record reading index

[review-index.tsv](review-index.tsv) joins detailed paper rows by arXiv ID, URL or normalized title. R17 has 249 detailed sources, of which 203 carry paper or preprint labels. R18 has 39 detailed papers. The 22 common works give 220 paper identities across both records. Read the appropriate local ledger before citing. This index does not promote any prior-only source into R18 evidence. The 646 catalog matches above also include discovery-only records.
