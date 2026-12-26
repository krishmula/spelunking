# What was searched and what remains unknown

Snapshot 25–26 December 2026 IST. No experiment or performance reproduction. Search depth varies materially. Late searches for the two specific questions increasingly returned known work. Broad searches still returned new mechanisms. **No claim of landscape saturation.**

## Count by evidence level

|Artifact|Unit and count|Interpretation|
|---|---|---|
|[Discovery](discovery.tsv)|1,406 normalized title records|OpenAlex metadata after exact normalized title deduplication. Includes false positives, artifacts, possible alternate titles and adjacent works. This is not a verified paper count.|
|[Abstract screen](abstract-screen.tsv)|938 retained titles, 865 with indexed abstracts, 73 without|Automatic matching on inference, a control mechanism and a metric prioritized 459. Another 406 abstract records were deferred. A keyword match has no evidentiary weight.|
|[Catalog](catalog.tsv)|151 unique scholarly works screened at source, including two theses|149 paper or preprint records plus two theses. 127 arXiv venue records, some later published. The ledger uses the version consulted. Papers found outside the title search are included here.|
|[Matrix](matrix.tsv)|28 targeted full-text reviews, 123 other screens|28 include methods, results and relevant scope checks. Other screens range from abstracts to selected sections. No full audit of every appendix, proof or artifact. Unresolved means unestablished, never proof of absence.|
|[Limitations](limitations.tsv)|28 records|Author limitations and future work separated from interpretation. Some cells record no statement captured. Related entries may be comparisons, not later publications.|
|[Ledger](ledger.tsv)|189 distinct source URLs|151 scholarly sources, 31 repository files, issues or PRs, five trace documents and two engineering sources. These are evidence sources, not independent experiments.|
|[Crosswalk](crosswalk.tsv)|76 exact joins by arXiv or title, 75 without an exact join|Do not sum discovery and catalog counts. 5,368 directed reference entries among discovery titles, subject to index coverage. Reference counts measure this sample only.|

## Search design

The initial decomposition followed queue order, batch formation, state lifetime and placement. [L13] adds representation and retention. [L9] separates fleet and local decisions. [L25] and [L14] anchor the move to continuous membership and paged state. Scans then added legal workflow release, hardware interruption granularity, control delay, capacity restoration, application utility and disclosure. The original titles and abstracts used for automatic screening were indexed metadata. Technical claims use opened primary sources. Preprint dates can differ from index and conference dates. Unknown venue status stays open.

Fifteen ranked title searches, first 200 results at most per query, are recorded in [retrieval.py](frontier/retrieval.py). Token matching on the title assigned non-exclusive control, memory, fleet, priority, phase, energy, packing, measurement and application categories. The title filter retained records with a category and an inference or serving signal, dropping clear artifacts and selected unrelated scheduling uses. Full retrieval and matching logic is in [screen.py](frontier/screen.py). Repeating on a changing index can change keys. Do not mix snapshots. No paid APIs used.

Discovery also used semantic variants, production code, repository issue threads, conference records, workshop and thesis portals, negative-result searches, adjacent primitives, related-work sections and citations. The three parallel main search histories are in [policy](frontier/policy.md), [workloads](frontier/apps.md) and [clusters](frontier/cluster.md). Separate follow-ups covered [implementations](frontier/engines.md) and [neighboring systems](frontier/adjacent.md). Follow [L104] to [L105] and [L112] for competing fairness definitions, [L314] back to [L341] on adapting placement, and XPerf [L39] forward to [L205] and [L40]. Shared authors of [L30] and [L39] make these related lines of evidence. [L473] and [L5] are negative checks on timing attribution. [Review queries](pass2/panel.md) distinguish leads from accepted evidence.

The canonical ledger collapses independent duplicates. Raw cluster entries L316, L319 and L320 correspond respectively to L212, L113 and L128. The supplemental L38 is L457. Raw input tables preserve original retrieval IDs. Matrix details in the frontier chapters sometimes include fields combined in one cell. Code and issue claims are date- or revision-specific. Search snippets and unconfirmed leads do not support claims.

## Coverage by lens

|Depth|Lenses and anchors|Remaining uncertainty|
|---|---|---|
|Strong relative to this record|L-03 preemption [L11] [L114], L-04 admission [L106], L-05 cache [L314], L-11 tenants [L104] [L105], L-13 queueing [L103], information value [L101] [L102]|Few common engine settings. Real completions under cancellation, fairness with shared state and calibrated lower bounds remain uncertain.|
|Substantial|L-06 split phases [L303] [L310], L-10 load [L317], L-16 hardware [L206], L-17 power [L335], release and trace validity [L203] [L205] [L39] [L40]|Private traces, correlated link queues, current device generations and cross-site power limits.|
|Selective|L-02 migration [L307], L-07 reservations [L408], L-08 speculation [L207] [L227], L-12 ownership [L3] [L419], L-14 fault recovery [L324], control delay [L5]|No live race testing. Speculation quality and cancellation behavior not exhaustively traced.|
|Brief|L-01 restart [L336], L-09 work stealing via adjacent distributed scheduling [L458], L-15 topology change [L337]|Direct work stealing for KV-bearing jobs, repeated correlated failures, wide-area and mobile deployments need deeper work. No rejection by omission.|

## Outstanding limits

No authenticated fleet data, private tool arguments or complete matched public/private graph pair established. [L41] explicitly distinguishes examples from private archives. SFU thesis portal returned registration content on the attempted lookup. The initial GitHub API was throttled. Git revision lookups and raw files recovered the selected engines. No claim of exhaustive closed implementations, non-English literature, journal coverage, theses, failed replications, abandoned directions or a citation census. Automated matching favors English titles and abstracts, loses synonyms, and can merge same-title works. Many links point to updating arXiv pages. Artifact availability does not certify reproducibility. The record is particularly weak on independent cross-vendor replications, full-fleet economic costs, optimal offline solvers for attention-dependent service, long-horizon drift and direct energy metering. No global optimality or universal deployment gain follows.
