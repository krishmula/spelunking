# OpenAlex discovery register

[Searchable TSV](discovery.tsv) · 25 December 2026 cutoff. This is an automated title screen. Counts describe work families indexed by OpenAlex. No paper read, claim, peer review, or novelty judgment follows from inclusion. Join against the ledger before using a record as evidence. Do not add counts from this file to the separately reviewed sources.

1,442 search hits → 1,041 OpenAlex IDs → 1,023 families, including 21 companion groups (software, data, media or corrections) and 3 after cutoff. Of the other 999 screened groups, **820 direct and 89 adjacent leads** pass the title filter. 90 deferred groups remain searchable. These are estimates of the discovery pool, not a count of distinct relevant studies.

## Search path

One page per query, up to 100 results, OpenAlex Works API with default ordering. q0–11 used search and q12–14 used citation filters. Counts on the right include both lead classes after merging. First means earliest query in this table and depends on the order.

|ID|Search or citation filter|Hits|Lead families|First here|
|---|---|---:|---:|---:|
|q0|LLM inference serving|100|85|85|
|q1|LLM serving scheduling|100|93|83|
|q2|LLM inference GPU utilization|100|99|92|
|q3|LLM inference disaggregated|100|92|64|
|q4|GPU inference multiplexing|100|89|81|
|q5|LLM inference kernel memory bandwidth|100|95|71|
|q6|LLM inference energy efficiency|100|96|76|
|q7|LLM inference workload characterization|100|95|57|
|q8|LLM inference communication overlap|100|96|46|
|q9|LLM serving agent workloads|100|94|67|
|q10|LLM inference small batch decode|100|99|48|
|q11|LLM inference performance modeling|100|97|32|
|q12|cites:W4392489911 (Sarathi-Serve forward)|100|72|33|
|q13|cited_by:W4392489911 (Sarathi-Serve backward)|42|24|20|
|q14|cites:W4407217670 (vAttention forward)|100|81|54|

## Interpretation and limits

- Direct leads match language model, transformer, prefill, KV cache, mixture of experts, speculative decoding or token generation terms with serving, efficiency, memory, latency, throughput or related systems terms. Some privacy, security, watermarking, generation of software and unrelated uses of LLMs were demoted. Adjacent leads match broader accelerator, deep learning or inference systems terms. Ambiguous titles produce false positives, and named systems without descriptive subtitles may be missed. Deferred means low title signal.
- Tags overlap and describe title words. They identify places to look, without asserting any evaluation result. The last column counts available abstract indexes only. Author names, dates, links and venues are unverified upstream metadata. An index date can differ from first publication. Missing source names are left blank.
- Merge by OpenAlex ID, then punctuation-, accent-, spacing- and case-insensitive title with poster labels removed. Group likely aliases after title and author comparison. QoServe/Niyama and the two MegaScale-Infer titles are examples. Related extended outputs are conservatively counted together for cloud-edge active inference, CALVO, XPerf/AgenticPerf and hybrid online/offline requests. These may include distinct contributions. Companion works are grouped separately. Prefer in-window proceedings or journal metadata. All OpenAlex IDs and DOIs are retained to reverse merges. Unrecognized title changes can still split one study.
- A new title can still repeat a known mechanism. Citation tails, incomplete DOI coverage, metadata lag and the single page limit make this unsuitable for proving search saturation. Citation edges refer to particular editions. Follow other editions and inspect full texts before concluding that a line stopped.
