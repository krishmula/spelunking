# R17 coverage report

Counts are from [frontier/counts.json](frontier/counts.json), 2026-12-26, after the confirmation review. The JSON file has the current counts.

## How many papers, and how carefully

| Level | Count | Meaning |
|---|---|---|
| Search hits | 6,062 | Rows returned by our arXiv queries, with repeats |
| Distinct papers found | 3,170 | Same, without repeats |
| In scope by keyword | 2,207 | A filter on title and abstract. Nobody judged these one by one |
| In scope, not opened | 1,809 | Listed in [literature.tsv](literature.tsv) as "abstract filter only" |
| Sources opened | 728 | In [ledger.tsv](ledger.tsv), each with a quote |
| Of those, checked briefly | 479 | Enough to support one claim |
| Of those, read in depth | 249 | Full row in [matrix.tsv](matrix.tsv) |

One paper read by two subagents counts once in 728. There were 881 readings in total. Evidence entries are therefore not unique papers.

Most sources are recent: about 475 of 728 are dated 2026 and 151 are dated 2025. About half are preprints without peer review.

## How we searched

- **Sixteen discovery subagents**, one per area: tensor, pipeline, MoE, communication, scaling, topology, layout selection, adaptation, serving, model types, unequal hardware, production engines, industry, neighboring fields, and two that filled holes.
- **Bulk arXiv queries** across the whole topic.
- **Citation chasing**, engine repositories, pull requests, issues, release notes and engineering blogs.
- **Thirteen gap classes** in six independent passes, each with fresh searches.
- **First review:** four subagents, 18 cards, 65 source records, 60 of them new to the record.
- **Second review:** four different models, each with fresh searches, 35 source records.
- **Confirmation:** two models on the last three cards, each with fresh searches, 19 new sources. Their final wording has not had another round.

## What we probably missed

- **Unread papers.** The 1,809 unopened hits are the largest hole. Some will bear on a candidate.
- **Hardware:** InfiniBand in-network reduction, Google Pathways and JetStream, AMD MI350 and Helios racks, multi-chip Trainium and Gaudi, d-Matrix, FPGA clusters.
- **Companies:** Fireworks, Groq, Alibaba and Character.AI publish little that we could open. TGI multi-node was not covered.
- **Benchmarks:** MLCommons and InferenceX dashboards need a browser and were not read. One InferenceX model was queried through its public data service [L725].
- **Communication slice:** used arXiv only, with no web or GitHub search. Later passes partly covered this.
- **Failed fetches:** arXiv 2611.16219 returned 404. ECPrefix (DAC 2026) had no open PDF.
- **Papers reviewers cited that we could not open:** listed in [pass2/synthesis.md](pass2/synthesis.md). No conclusion rests on them.
- **The second review found decisive sources the first sweep missed:** the AMD network-sharing guide [L677], InferaSim [L686], and the one-year public trace [L695]. A sweep of this size still leaves holes, mostly in vendor documentation and papers from the last two months.
- **Language:** English only.

- **The confirmation review still found close work we had missed:** OrionInfer [L710], published in August 2026, and ATP's full text [L627]. Expect more like them.
- **Read only in part:** [L680] (abstract), [L712] (abstract), InferenceX [L725] (one model queried).

## Limits on trust

- Subagents wrote the readings. The lead read all slice reports and checked the claims that decide something against source text, not every row.
- Errors that got through and were corrected: C06 had the error of its rival model backwards, C07 took waiting for a peer as idle cost, and the share of scaling loss credited to coordination in [L520] was misread. See [synthesis.md](synthesis.md). More may remain.
- Counts such as "200 of 224 test attention-only models" come from keyword or subagent audits and are approximate. Two passes counted single-node papers differently, 60 and 41, because they used different definitions.
- "We found no" always means within these searches.
- The lead had seen one-line verdicts from earlier records before starting. Discovery subagents had not.
