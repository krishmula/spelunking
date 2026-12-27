# Coverage and audit

26 December 2026. Search outcome is a scoped map, not a census. No new measurements, deployments or E records.

|Unit|Count|How to interpret it|
|---|---:|---|
|Retained discovery records|883|Title and identifier deduplication, including adjacent leads. Use as a reading queue. Unverified records can contain metadata errors, unrelated hits and alternate versions.|
|Metadata only|48|No usable abstract triage.|
|Machine abstract triage only|620|Indexed text matched a rule. No human-level review claimed.|
|Source screen only|150|Opened primary abstract, targeted passage or repository landing page for a scholarly work. Includes 39 arXiv feed abstracts, two theses and preliminary reports.|
|Targeted full text|65|Distinct works with mechanism and evaluation extraction from complete papers. Includes selective section and appendix reading. No claim that every line or supplement was checked.|
|Screened or deeper|215|150 plus 65. Use [matrix](matrix.tsv) for this set.|
|Ledger|300|222 paper or preprint entries, including multiple versions of the same work. 78 other entries including traces, implementations and discovery material. One entry per URL. Eight repeated source URLs mapped in [aliases](aliases.tsv).|

[Catalog](literature.tsv) records all retained identities. The last two stages are the useful paper count. Do not count a preprint, proceedings entry, repository, thesis extension and engineering post as independent confirmations. The VTech TraCT thesis and paper are distinct documents about the same system. The first three specialist matrices use original IDs. Look up aliases before joining to the canonical ledger. The joined matrix keeps multiple readings of a work separated by // where appropriate. Fields left empty, NC or unknown mean unextracted. Author caveats and our critiques are separate in [limitations](limitations.tsv). The locator generally points to the result. Specific pages for limitations appear where extracted. Venue may identify a repository or a later index match, date may be first posting or index date. For claims about precedence check the version in the specialist file directly.

## Search trail

1. Initial independent passes used web queries, terminology variants, survey taxonomies, PDF references, related work and software links. See [stage searches](frontier/pd.md), [component searches](frontier/cuts.md), [memory searches](frontier/memory.md) and [operational searches](frontier/operations.md). The supplied draft behind [L23] was represented by its published discovery index. Broad surveys [L546] [L547] [L548] and collective communication [L136] were used to check the boundaries. Surveys and derivative lists did not establish novelty.
2. Forward expansion through OpenAlex used the latest up to 200 citing results per seed. Discovery tags cite0, 1, 2, 3, 4, 5, 6 and 8 indicate DistServe, Splitwise, Mooncake, Sarathi-Serve, Llumnix, MegaScale-Infer, CacheGen and InfiniGen. The Orca title query missed, so the proceedings were opened separately [L531]. Title searches 9–13 were disaggregated serving, KV cache transfer, disaggregated LLM, fault tolerant LLM serving, and LLM serving energy. OpenAlex and doi denote metadata enrichment. Coverage is biased toward indexed preprints and newer citations. Backward and forward references are discovery edges, not endorsements.
3. The arXiv feed query q2 matched prefill AND decoding AND serving in abstracts, ordered by submission, 339 entries. [Expansion](frontier/expansion.tsv) preserves direct screens including optics, autoscaling, retrieval, precision and edge placement. Other bulk queries on disaggregation, offload, faults, traces, memory, MoE, speculation, multimodal and WAN traffic failed or were rate-limited. Direct arXiv paper fetches, proceedings, OpenAlex and web searches supplied alternative coverage. Most engineering leads came from GitHub, NVIDIA, AMD, llm-d, PyTorch and vendor or university publications. The ACM Cadence page and Illinois publication page were inaccessible directly. The latter work was reviewed via [L106]. The arXiv record [Cancellation Is Not Enough](https://arxiv.org/abs/2611.08684) was withdrawn pending institutional review. Its results were excluded.
4. Investigated negative findings and engineering adoption independently [economics](frontier/economics.md), compared prior records [history](prior.md), then conducted [hostile review](pass2/review.md). Two complete independent reports. The other two provided no usable verdict. Reviewer leads were reopened. The latest code pass uncovered a real example of a long wait [L519] and the later parallelism record introduced the strongest negative evidence [L513]. The final searches mainly refined timing, configuration and control conditions. Local returns diminished for the three questions. Broader saturation is unproven, particularly for non-English industrial work, recent preprints and private fleet incidents.

## Strength by boundary

|Coverage|Supported|Weak or inaccessible|
|---|---|---|
|Deepest|P/D, tuned colocation, partial routing, caches and memory tiers, expert splits, leases and crossover mechanics|Same engine under paired real failures, matched tuning effort across hardware generations|
|Substantial|Media placement, pipeline reconfiguration, recovery, power and provisioning, real and simulated network contention|Multi-site billing, tenant fairness, representative cancellations, controller interactions and field failure denominators|
|Selective|Draft and verification, edge computing, CXL, hardware proposals, remote permissions, databases, operating systems, adjacent scheduling and networking|Theses beyond two direct examples, negative replications, comprehensive theory, privacy, edge reliability, non-GPU devices and simultaneous failures|

No benchmarking artifacts were executed. Availability claims reflect the publication or repository as inspected. A public implementation can differ from the evaluated branch. No general lack of adoption or absence of experiments is inferred from missing cells.
