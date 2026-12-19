# Fact check: title, Abstract, Introduction, Taxonomy, Conclusion

File checked: `paper/main.tex` (1215 lines). Data: `pool.tsv`, `extraction/*-core.tsv`, `extraction/{kv,spec,gpu}/*.md`, `refs.bib`, `tools/build_pool.py`, `tools/build_refs.py`, and `research/R*/ledger.tsv` (read only). Nothing in the paper or the ledgers was edited. No LaTeX build was run; references were checked by script.

Severity: `wrong` = contradicted by the data or by the paper itself. `unsupported` = stronger than the data or body shows. `minor` = small inconsistency.

## Summary

| Severity | Count |
|---|---|
| wrong | 6 |
| unsupported | 10 |
| minor | 14 |

---

## Wrong

### W1. The pool is not all from 2022 to 2026
- Line 26: "We screened 632 papers and preprints from 2022 to 2026"
- Evidence: `pool.tsv` `year` column. 617 rows are 2022 to 2026. 10 rows are older: 2003 (ARC), 2011, 2017, 2018 (3), 2020 (2), 2021 (2). 5 rows have no year (`''` x2, `n.d.` x2, `n/a` x1).
- The 100 selected papers and the 4 further papers are all 2022 to 2026 (core lists: 2022 x3, 2023 x19, 2024 x36, 2025 x29, 2026 x17 over 104 `refs.bib` entries). So the range is true of the selected set, not of the pool.
- Fix: "We screened 632 papers and preprints and review 100 in detail, all from 2022 to 2026, sorted into 17 technique groups."

### W2. "After removing duplicates" leaves about 19 duplicates in the 632
- Line 88: "After removing duplicates it held 632 papers and preprints: 340 ... 192 ... 59 ... and 41 under more than one topic."
- Evidence: `build_pool.py` merges rows by arXiv id, or by the first 50 title characters when a row has no arXiv URL. A paper entered once with an arXiv URL and once with a venue URL is kept twice. Matching the 90 `UNCHECKED` rows to arXiv rows on the first 40 normalized title characters finds 19 such pairs (for example Llumnix, KVCache in the Wild, Leviathan et al., POD-Attention, Prism, AdaServe, the Meta EAGLE report). After merging: 613 unique; spec 324, kv 186, gpu 58, more than one topic 45.
- The numbers 632 / 340 / 192 / 59 / 41 do match `pool.tsv` as it stands (41 = 25 kv+spec, 9 gpu+spec, 4 gpu+kv, 3 all three).
- Fix: rerun the pool with a title merge and update the five numbers (about 613 / 324 / 186 / 58 / 45), or write "After removing duplicate arXiv entries it held 632 rows".

### W3. Three of the 100 selected papers are not in the pool
- Lines 90 to 91: "From these we selected 100 for detailed review"
- Evidence: `ledger_rows` in the core lists. `gim2023prompt` (Prompt Cache): "none (not in pool)". `yu2022orca` (Orca): "(none; not in pool)". `agrawal2023sarathi` (Sarathi): "(none; not in pool)". No pool row has these titles. A fourth, `xiang2025aegaeon`, is in the pool but with no bibkey (`UNCHECKED`).
- Fix: "We selected 100 for detailed review: 97 from the pool and three founding papers that the searches had missed (Orca, Sarathi and Prompt Cache)."

### W4. "five targets" does not match the table
- Line 236 to 237: "This gives five targets, shown in Table~\ref{tab:taxonomy}, and 17 groups under them."
- Evidence: the Target column of `tab:taxonomy` has six entries: Cache read and memory, Repeated prefill, (safety), Tokens per forward pass, Requests per step, Idle and stalled time. The 17 groups (7 + 5 + 5) are reached only by counting "Risks of sharing", which sits under "(safety)" and under none of the five targets. Line 239 ("Two targets belong to the KV cache") does not mention it. `tab:compare` line 991 says this group cuts "nothing; a safety cost".
- Fix: "This gives five targets and 16 groups under them. A 17th group, risks of sharing, reduces no part of the budget. We include it because it limits how far prefix reuse can be used." Add one sentence after line 241 to the same effect.

### W5. "Every group marked as fully in the engines keeps the output unchanged" contradicts its own table
- Lines 1010 to 1012 (source of Abstract finding (a)): "Every group marked as fully in the engines keeps the output unchanged"
- Evidence: `tab:compare` has "In engines: yes" with "Exact: mostly" for Prefix reuse (line 986), Offload and transfer (line 989) and Self-drafting (line 995). The body also reports Medusa as "(not exact)" with TGI support (line 673), StreamingLLM in MLX (line 468), and 8-bit KV quantization in vLLM and SGLang (line 393).
- Fix: "Every group marked as fully in the engines keeps the output unchanged or nearly so, and the two groups that change it by design have reached engines only in their mildest forms."

### W6. "17 of 37" should be 18 of 37 by the paper's own counts
- Line 698: "Of the 37 papers reviewed in this section, 17 report results at batch 1 only or do not state a batch size."
- Evidence: 17 is the count of rows in `tab:spec` with "1" or "n.s." (10 + 7), but the table has 31 rows and the section has 37 papers. Of the six papers not in the table, DISCO (`mamou2024dynamic`) has "Batch size: not found; the ledger records a single-request setting" in its sheet. `tab:compare` agrees: it gives 2 of 5 for trees (so 3 not beyond batch 1, including DISCO), 3 of 6, 3 of 9, 0 of 4, which with Leviathan and Chen makes 2 + 3 + 6 + 4 + 3 = 18. The sheets give the same 18.
- Effect on the Abstract: "Nearly half" (line 31) still holds (18 of 37 is 49%).
- Fix: "18 report results". Optionally say that 6 of the 37 are not in `tab:spec`.

---

## Unsupported

### U1. Abstract finding (a) is stated as a rule; the body shows a tendency
- Lines 30 to 31: "Techniques that keep the model's output exact are the ones engines adopt."
- Lines 1201 to 1203 (Conclusion): "The methods that engines have adopted keep the model's output exact and are the simple forms of what the literature proposes."
- Evidence: see W5 for adopted methods that are not exact. In the other direction, many exact groups are not adopted: Scheduling "priority only" (line 1003), Trees "partly" (line 997), Under load "simple form" (line 998), and line 1019 "The adaptive versions ... remain research code". The body's own wording is "exactness predicts adoption" (line 1010).
- Fix (Abstract): "Almost all techniques that engines have adopted keep the model's output exact, and techniques that change it have been adopted only in their mildest forms." Fix (Conclusion): "Nearly all the methods that engines have adopted keep the model's output exact, and they are usually the simple forms of what the literature proposes."

### U2. Abstract finding (b) drops the exception the body states
- Lines 32 to 33: "where larger batches were measured the speedup falls as batch size grows"
- Lines 1197 to 1199 (Conclusion): "Speedups from speculative decoding ... shrink as the batch fills"
- Evidence: body line 699 to 700: "the speedup fell with batch size in every case except long-context generation"; line 946: "it is the one setting where speculation gains at large batch size" (MagicDec, 2.51 times at 100k tokens). Also, "in every case" in the body is not shown for every paper that measured larger batches: the sheets for BASS, the Meta EAGLE report and Xia et al. record a result at larger batch but no trend.
- Fix (Abstract): "where larger batches were measured the speedup falls as batch size grows, except for long contexts". Fix (Conclusion): add "except with very long contexts". Fix (line 700): "in every case that reports a trend, except long-context generation".

### U3. The three selection rules do not cover all 100 papers
- Lines 91 to 93: "using three rules: the founding papers of each technique group, methods that a serving engine has adopted, and the strongest work from 2025 and 2026"
- Evidence: `why_selected` in the core lists. At least 9 papers fit none of the three rules: vAttention ("Main alternative to PagedAttention"), Marconi, Kangaroo ("Named in the brief as a core self-draft method"), EAGLE-2, Token Recycling, DISCO ("Clean measurement"), MagicDec ("Most cited paper in the pool"), Llumnix, S-LoRA. All are from 2023 or 2024. Others were chosen as negative results or measurement studies (`gao2025rethinking`, `liu2025speculative`, `sivashanmugam2026elastic`) or because they are built on an engine, not adopted by one (QServe, Learning to Rank, ConServe). BASS is also "named in the brief".
- Fix: "using three main rules: ... and the strongest work from 2025 and 2026. We added a small number of papers outside these rules: widely used baselines, measurement studies and negative results."

### U4. "For every method we record the hardware, batch size and baseline" and "reviewed in detail"
- Lines 27 to 29: "For every method we record the hardware, batch size and baseline under which its result was measured, and whether a serving engine has adopted it."
- Line 68 to 70: "A review of 100 papers in which each method is listed with the conditions of its evaluation, in particular the batch size"
- Line 1196: "Recording the evaluation conditions of every method"
- Evidence: the 101 sheets in `extraction/{kv,spec,gpu}/` all have the nine headings (Problem, Mechanism, Step budget part, Evaluated under, Results, Limits, Stated future work, Engine support, Sources), so the claim at lines 93 to 95 about what was recorded is true. But (1) `tab:spec` has no hardware column and no baseline column; (2) many fields are empty: `tab:spec` has 7 "n.s." rows, and the sheets say "Batch size: not found" for Cascade, DeepSeek-V3, EAGLE-2, LayerSkip, SpecDec++, DISCO, Draft and Verify; (3) `tab:gpu` lists Orca and Aegaeon as "not available to us" (lines 833, 860), and the Orca sheet says "No ledger row" and describes the paper from other papers' text, so these two were not read; (4) the three tables have 27 + 31 + 29 = 87 rows, so 13 of the 100 papers are in no table (for example Mooncake, DISCO, Xia et al.).
- Fix (Abstract): "For each method we report the hardware, batch size and baseline under which its result was measured, where the paper states them, and whether a serving engine has adopted it." Fix (line 90): "From these we selected 100 for detailed review" plus a sentence: "For two of them, Orca and Aegaeon, we could not obtain the full text and rely on descriptions in later papers."

### U5. Not every technique reduces a part of the step budget
- Lines 23 to 24: "three families of techniques that each reduce a different part of that cost"
- Lines 59 to 61: "Every technique we cover either shrinks one part of that budget or gets more output from the same budget."
- Line 236: "We sort techniques by the part of the step budget they reduce."
- Evidence: the step budget is defined as the time of one decode step (lines 127 to 132), with four parts. Prefill is not one of them. The body says "Prefix reuse cuts prefill, not decode" (line 347), and three KV groups have the target "Repeated prefill". Risks of sharing cuts "nothing" (line 991). Model loading (ServerlessLLM, lambda-Scale) cuts loading time. Scheduling cuts "queueing delay" (line 1003).
- Fix (lines 59 to 61): "Most techniques we cover either shrink one part of that budget or get more output from the same budget. The rest avoid repeating prefill, which is the cost paid before the first decode step." Fix (line 236): "We sort techniques by the cost they reduce: a part of the step budget, or prefill that is repeated." Fix (Abstract): "three families of techniques that reduce that cost from different sides".

### U6. "Each can be settled by measurement on a single GPU" is not in the Open Problems section
- Lines 1208 to 1209: "Each can be settled by measurement on a single GPU."
- Evidence: Section `sec:open` never says "single GPU" or "one GPU" as the place to settle a problem. Line 1071 promises "For each we say what is known and what measurement would settle it", but only about 5 of the 13 paragraphs name a measurement (eviction in a paged engine, warm against cold start, largest batch with and without a draft, head acceptance on sparse states, first rejections from a trimmed vocabulary). The others name none: preemption and the prefix cache, eviction order at small capacity, the crossover batch size, self-drafting in a batch, splitting against tuned chunked prefill, fairness with ordering and preemption, interference between models. Some are not single-GPU by nature: "phase splitting leaves preemption open" (line 1164, DistServe, 32 A100) and the unified-memory questions (line 1173), which are about machines without a separate GPU.
- Fix: "Most can be settled by measurement on a single GPU or a single unified-memory machine." Also soften line 1071: "For each we say what is known and, where we can, what measurement would settle it."

### U7. "Serving a large language model is dominated by the decode step" is not in the body
- Line 19: "Serving a large language model is dominated by the decode step"
- Evidence: no body sentence says decode dominates serving cost. The Introduction says "the cost of serving is the cost of running forward passes" (line 40) and names two phases. The body treats prefill as the main cost in some cases: "repeated prefill dominates" (line 1042).
- Fix: "Most of the time spent serving a large language model goes to decode steps, each one forward pass ..." only if a source is added. Otherwise: "The cost of an output token from a large language model is set by the decode step, one forward pass that produces the next token for every request in a batch."

### U8. Cluster-level papers: the reason for inclusion is given for one only
- Lines 79 to 80: "Cluster-level systems appear only where their mechanism also matters on a single node."
- Evidence: cluster-level or multi-node papers in the core lists, with the evaluation the paper's own tables give: Mooncake (cluster pool), Llumnix (16 A10, multiple instances), Splitwise (2+2 DGX machines, simulated clusters), DistServe (32 A100), MuxServe (32 A100), Prism (32 H100, 58 models), ServerlessLLM (4-server cluster), lambda-Scale (24 H800 on 12 nodes), Aegaeon (production pool), TaiChi (multiple instances). The text gives the reason only for Mooncake (line 409: "included here because its transfer path is in vLLM"). The core lists hold reasons for Llumnix, Splitwise and lambda-Scale that the paper does not repeat. For MuxServe, Prism, ServerlessLLM, Aegaeon and DistServe no single-node reason is written anywhere. The paper admits the general point at line 873 ("do not apply to one GPU").
- Fix: either add a half sentence per paper (for example line 772: "Llumnix, a multi-instance system kept here because its priority headroom applies inside one node, migrates ..."), or change the scope sentence to: "Cluster-level systems appear where they founded a technique or where their mechanism also matters on a single node, and we mark them as such."

### U9. Topic counts are by R record, and one R record is not a speculative decoding search
- Lines 86 to 90: "structured searches in each topic ... 340 found under speculative decoding, 192 under the KV cache, 59 under GPU underutilization"
- Evidence: `build_pool.py` line `TOPIC = {"R01": "kv", "R03": "kv", "R09": "gpu"}  # all other R records: spec`. A paper's topic is the R record it was found in, not its content. R07 ("lab-paper-assumptions") is counted as spec; 26 pool rows come from R07 only, and they include FlashAttention-3, FlashAttention-4, FlashInfer, POD-Attention and about ten KV cache papers. `kv-core.tsv` notes for CacheGen: "Tagged spec in the pool but its content is KV transfer". Five of the eight R records are spec, which is why spec is 54% of the pool. "Structured searches" could not be checked: the ledgers record source, quote and bearing for 1,760 rows (975 of type paper or preprint before merging), but no search queries. "Over one semester" fits: ledger fetch dates run from October to December 2026.
- Fix: "The source pool is the union of the source ledgers of eight literature investigations run over one semester: five on speculative decoding, two on the KV cache and one on GPU underutilization. The ledgers also hold engine documentation and pull requests. Counting papers and preprints only, ... 340 were found in the speculative decoding investigations, ...". Drop "structured" unless the method is described.

### U10. "Cache compression saves memory reliably"
- Lines 1199 to 1200: "Cache compression saves memory reliably"
- Evidence: the body says results "show that fewer bytes are stored" (line 492) but also "KVzap's authors state that wall-clock speedup and memory savings were not explored" (line 375) and that outputs grew 1.55 to 1.76 times longer (line 372). "Reliably" is not in the body.
- Fix: "Cache compression stores fewer bytes per token, but its effect on step time inside an engine is seldom measured and sometimes negative."

---

## Minor

- M1. Lines 20 to 22, Abstract: "At small batch size the cost of that step is mostly the time to read the model's weights". The "small batch size" qualifier matches Background (line 135). But Background says this of the weights matmul, not of the whole step. The step-level claim rests on `tab:budget` only (73% at a 1k prompt, 51% at an 8k prompt), which the paper calls "not a result of this review" (line 164), and the body says the KV cache read dominates at long contexts (line 547). Fix: "At small batch size and short context ...".
- M2. Lines 96 to 97: "Many of the selected papers are preprints". True and can be a number: 58 of the 100 have no venue in `refs.bib` (62 of all 104 entries; 42 have `howpublished`). Fix: "More than half of the selected papers (58 of 100) are preprints".
- M3. Line 53: "The three lines are usually studied apart." No citation and no earlier survey is cited anywhere in the paper. Could not verify.
- M4. Line 272, `tab:taxonomy`: "Leviathan et al." is the representative of "Separate draft models", but the core list puts it in `foundations`, and `tab:compare` counts that group as 6 papers without it. Fix: use "DistillSpec, PARD, DFlash", or say in the text that the founding papers use a separate draft model.
- M5. Section 5 has a "Foundations" subsection (line 505) that is not a group in `tab:taxonomy` or `tab:compare`. Nothing explains this. Fix: one sentence at line 237: "The three founding papers of speculative decoding are treated before the groups and are not a group."
- M6. Group names differ between tables and headings: "Trees, adaptive length" (lines 275, 997) against "Trees and adaptive draft length" (line 598); "Splitting prefill and decode" (lines 283, 781) against "Splitting phases" (line 1004) and "Phase splitting" (lines 900, 958); "Separate draft models" against "Separate draft" (line 994); "Drafting by lookup" against "Lookup" (line 996); "Speculation under load" against "Under load" (line 998).
- M7. Line 280: "Sharing and loading" has target "Requests per step", but `tab:compare` line 1005 says it cuts "idle GPUs", which is the other target. Line 282: "Scheduling" has target "Idle and stalled time", but line 1003 says it cuts "queueing delay".
- M8. Lines 291 to 294: "The KV cache enters the step budget in three ways ... The seven groups below each act on one of these." Risks of sharing acts on none, and repeated prefill is not part of the step budget as defined.
- M9. Line 248 to 250: "Paged memory, for example, is a KV cache technique whose purpose is a larger batch size". If its purpose is batch size, the "primary effect" rule (line 247) would place it under "Requests per step". The sentence reads as a counterexample to the rule it illustrates. Fix: "whose secondary effect is a larger batch size".
- M10. Lines 33 to 34 and 867 to 869: finding (c) "most mature" is stated with the same strength in the Abstract and the body. Note only: the reason given (founding mechanisms are in the engines) is also true of paged memory and draft-model speculation, so it does not by itself separate this topic from the other two. Line 1149 gives a second reason (fewer open questions) that could be added.
- M11. Title. Fits the content. Section names match the title ("KV Cache Management", "Speculative Decoding", "GPU Underutilization"). Note only: about half the KV cache material is about prefill and TTFT, not the decode step.
- M12. Terminology (item 10). Places where a different word is used:
  - GPU underutilization: "GPU utilization techniques" (line 199); "The GPU work" (line 1193).
  - Small kernels: "a set of small fixed kernels" (line 23).
  - TPOT: "time per later token" (line 347); "faster per token" (line 395); "P99 token-gap target" (lines 838, 852), a metric that the Metrics section does not define.
  - Batch size: "maximum batch" (lines 471, 925) against "maximum batch size" (line 379); "a single request" used for batch 1 (lines 32, 971, 978, 1026) while the column is headed "Beyond batch 1"; "rows" for requests in a step (lines 727 to 730, 916), which is literal there but is the avoided word.
  - Forward pass: "pass", "target pass", "serial passes", "sparse pass" (lines 510 to 526, 994 to 997, 1136).
  - Decode step: "step" alone is used throughout (for example lines 45, 52, 1194).
  - Weights matmul: "limited by reading the weights" (line 507); "the weights are read for little output" (line 712). These describe the cost and may be meant.
  - Weight-read floor, step budget, TTFT: consistent. "Iteration", "ITL", "concurrency", "overhead" are not used ("concurrent programs" at line 460 is a workload).
  - Prompt length: "1k" (lines 169, 175, 191), "100k" and "4k" (line 648) against "16K", "32K", "4K to 32K" (lines 469, 471, 839).
- M13. LaTeX (item 11). All `\ref` resolve (19 labels; `eq:kvsize`, `eq:budget`, `eq:accept` are defined but never referenced, while `eq:floor` is). 104 cite keys, 104 `refs.bib` entries, none missing and none uncited. No em dashes or en dashes. Line 162 still has a footnote "TODO: confirm chip and memory size (the skeleton says M5)."
- M14. Outside my parts, seen while reading: `tab:budget` 8k column sums to 34.33 ms, printed as 34.4 (line 182). `tab:spec` gives DFlash as "SGLang" (line 669) while `spec-core.tsv` says "supported in SGLang and vLLM".

---

## Checked and found correct (22)

1. 632 rows in `pool.tsv` (but see W2).
2. 340 spec, 192 kv, 59 gpu single-topic rows.
3. 41 rows under more than one topic.
4. 100 unique bibkeys across the three topic core lists (34 + 37 + 30, less `kwon2023efficient`, which is in kv and gpu).
5. "Four further papers" cited only in Section 9: `open-core.tsv` has 4, each cited only at lines 1135 and 1142.
6. 17 groups: 7 + 5 + 5 in `tab:taxonomy`, the same 17 as the subsections of Sections 4 to 6 (less Foundations) and as `tab:compare`.
7. All 104 selected and cited papers are dated 2022 to 2026.
8. What was recorded per paper (lines 93 to 95): all 101 sheets have the stated fields.
9. Many selected papers are preprints (58 of 100).
10. "Over one semester": ledger fetch dates October to December 2026.
11. "Nearly half" of the speculative decoding papers (17 or 18 of 37).
12. Finding (c) has the same strength in Abstract and body.
13. "Small batch size" qualifier is present in the Abstract as in Background.
14. Five deployment scenarios (lines 1025 to 1058).
15. Contributions: each item is delivered and each section reference points to the right section (taxonomy, kv to gpu, interact, compare, open).
16. Interaction section marks each claim measured or argued, as the contribution says.
17. Weight quantization scope: QServe is described as a co-design with a 4-bit KV cache (line 386), which fits the stated exception. No other weight-quantization paper is reviewed.
18. Mooncake's inclusion is explained (line 409).
19. Representative methods in `tab:taxonomy` are in the group the core lists give, except Leviathan et al. (M4).
20. Conclusion: "sometimes negative" (line 370), "spend the same spare compute" (line 908), and the four named open problems (lines 1076, 1117, 1093, 1173) are all in the body.
21. Title section names match.
22. Cites, labels, refs and dash style (M13).

## Could not verify

- That the searches were "structured" and what queries were used (U9).
- "The three lines are usually studied apart" (M3).
- Engine support claims and paper results themselves. I checked the framing sections against the body and the sheets, not the sheets against the papers.
- The duplicate count in W2 is from a title-prefix match. One of the 19 pairs has slightly different titles (the sparse self-speculation paper), so the exact unique count may be 613 or 614.
- Whether the PDF builds cleanly. No LaTeX run was made.
