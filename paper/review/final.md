# Final check before sending

Checked: `main.tex` (1,167 lines, md5 `f68bff1f...`), `refs.bib` (112 entries, md5 `8edfcb2b...`), both unchanged at the end of this check. Line numbers below are current.

## Verdict

Not ready to send as it stands. Ready after about an hour of mechanical fixes. No factual claim in the body was found to be contradicted by its source. The blocking problems are in what the professor sees first when flipping through the PDF:

1. The large comparison table (Table 7) prints on page 29, after the references, 11 pages from the text that discusses it.
2. 70 of the 112 references print as "Authors. Title, year." with no venue, no arXiv number and no link.
3. Tables 4 and 5 overflow the page; the last row of Table 5 runs into the page number.
4. Two notes to self and one missing character print in the reference list.

All four were fixed on a scratch copy with the changes proposed below (Table 7 moved to page 19, no float warnings, no missing character). The remaining items are wording.

Severity used here: `wrong` = contradicted by the source, or prints incorrectly. `unsupported` = the evidence does not carry the claim, or no source is given. `minor` = imprecise or inconsistent.

---

## Check 1. Were the reviewers' findings fixed?

72 findings were marked `wrong` (27) or `unsupported` (45) in the seven reports.

| Class | Count |
|---|---:|
| fixed | 63 |
| partly fixed | 7 |
| fixed but the new text has a problem | 2 |
| not fixed | 0 |

| Report | Finding | Class |
|---|---|---|
| background | F1 table rows derived, F2 "grows linearly" | fixed, fixed |
| kv | W1 output length, W2 LRU gap | fixed, fixed |
| kv | U1 vAttention, U2 production traces, U3 summary pattern, U4 LMCache 15x, U5 99% accuracy | all fixed |
| spec | W1 SuffixDecoding 2.8x, W2 EAGLE-3 1.81, W3 21-token tree, W4 "every case", W5 merged methods | all fixed |
| spec | W6 TriForce batch sizes | partly fixed |
| spec | U1 Kangaroo, U2 MagicDec 4k, U3 TurboSpec row, U4 17 of 37 | all fixed |
| gpu | W1 Sarathi-Serve range, W2 MuxServe row | fixed, fixed |
| gpu | U1 Orca "all engines", U2 MuxWise merged, U3 Prism, U4 "most mature", U5 "rarely compared" | all fixed |
| front-back | W1 pool years, W2 duplicates, W3 three not in pool, W4 five targets, W5 "every group", W6 17 or 18 | all fixed |
| front-back | U1, U2, U3, U6, U7, U8, U10 | fixed |
| front-back | U4 "for every method we record", U5 not every technique cuts the step budget, U9 topic counts by R record | partly fixed |
| interact-compare | W1 to W6 | all fixed |
| interact-compare | U1 to U6 | all fixed |
| open-problems | W1 eviction in an engine, W3 batch size with a draft, W5 24 GiB | fixed |
| open-problems | W2 interference measured | fixed but the new text has a problem |
| open-problems | W4 lookup isolation tested | partly fixed |
| open-problems | U1, U2, U4, U5, U6, U7, U8, U9, U12, U13 | fixed |
| open-problems | U3 preempted blocks, U11 unified-memory differences | partly fixed |
| open-problems | U10 pairs combined | fixed but the new text has a problem |

Note on spec W4: the new sentence says "in every case that reports a trend". I confirmed it against the numbers the reviewer quoted for EAGLE, EAGLE-3, PARD, DFlash and SMART. I did not re-read BASS at its largest batch size.

### Items not fully fixed

**C1-1. front-back U4, partly fixed.** `unsupported`
- Line 24: "For each method we report the hardware and the batch size or load under which its result was measured, where the paper states them, and whether a serving engine has adopted it."
- Lines 58 to 60: "A review of 100 papers in which each method is listed with the conditions of its evaluation, in particular the batch size, and with its adoption in serving engines"
- Line 1155: "Recording the evaluation conditions of every method changes the picture"
- What is wrong: Tables 3, 4 and 5 hold 27 + 31 + 29 = 87 papers. 13 of the 100 reviewed papers are in no table (Mooncake, the eviction-in-engines study, the M1 study, both eviction-policy studies, both timing-attack papers, Xia et al., the Meta EAGLE report, DISCO, the vLLM measurement study, the latency model, the batch correctness study). Table 4 has no hardware column.
- Replacement, line 24: "For each method in our comparison tables we report the batch size or load under which its result was measured, and for the KV cache and GPU tables the hardware, where the paper states them, and whether a serving engine has adopted it."
- Replacement, lines 58 to 60: "A review of 100 papers. The 87 that enter the comparison tables are listed with the conditions of their evaluation, in particular the batch size, and with their adoption in serving engines"
- Replacement, line 1155: "Recording the evaluation conditions of each method changes the picture"

**C1-2. front-back U5, partly fixed.** `minor`
- Lines 55 to 56: "A taxonomy of 17 technique groups across the three topics, organized by the part of the step budget each one reduces"
- Lines 244 to 245 (Table 2 caption): "Taxonomy. Technique groups by the part of the step budget they reduce, with representative methods."
- What is wrong: lines 51 and 226 now say correctly that some groups cut repeated prefill, which is not part of the step budget, and one group cuts nothing. These two places still say the old thing.
- Replacement: "organized by the cost each one reduces" and "Taxonomy. Technique groups by the cost they reduce: a part of the step budget, or repeated prefill."

**C1-3. front-back U9, partly fixed.** `minor`
- Lines 75 to 77: "eight literature investigations carried out over one semester: five on speculative decoding, two on the KV cache and one on GPU underutilization"
- Lines 79 to 80: "324 found under speculative decoding"
- What is wrong: `tools/build_pool.py` maps every R record except R01, R03 and R09 to speculative decoding. One of the five is `R07-lab-paper-assumptions`, which is not a speculative decoding search (31 pool rows come from it).
- Replacement: "four on speculative decoding, one on the assumptions made in systems papers, two on the KV cache and one on GPU underutilization" and "324 found by the speculative decoding and assumptions investigations". Or add: "A paper is counted under the investigation that found it, not by its content."

**C1-4. spec W6, partly fixed.** `minor`
- Line 628: "TriForce~\cite{sun2024triforce} & model plus partial KV & 1; 2 to 10 & 2.31$\times$ at 1; 1.9$\times$ at batch 6; 1.72$\times$ at batch 10 & research \\"
- What is wrong: "2 to 10" reads as a sweep. The paper tested batch 2, 6 and 10, and the context shrinks from 56K to 12K as batch size grows.
- Replacement: batch column "1; 2, 6, 10".

**C1-5. open-problems W4, partly fixed.** `unsupported`
- Lines 1082 to 1085: "and for a suffix tree that all requests on a server fill, neither eviction nor isolation between tenants is evaluated~\cite{oliaro2024suffixdecoding}. The analogous leak for prefix caches is established~\cite{song2024early}."
- What is wrong: the sentence still reads as a general claim. Line 1012 promises to say so "where work outside the reviewed set answers part of a question". It does here: SpecMem (arXiv 2610.31840, fetched today) reports "bounded per-user stores with LRU eviction" and that "local per-user scoping adds no acceptance but closes a measured cross-user leakage channel".
- Replacement: "and for a suffix tree that all requests on a server fill, the SuffixDecoding paper evaluates neither eviction nor isolation between tenants~\cite{oliaro2024suffixdecoding}. Outside the reviewed set, one tool-call system measured leakage between users through a shared draft store and closed it with per-user stores~\cite{<specmem>}. Whether the same holds for an engine's shared suffix tree under load is open." Add the paper to `refs.bib` (it is in the pool per the reviewer).

**C1-6. open-problems U3, partly fixed.** `unsupported`
- Line 896: "From our reading of the vLLM source, a preempted request is recomputed from the start, but its blocks return to the pool of reusable prefix blocks and may still be there when it resumes."
- Lines 1041 to 1043: "In current vLLM, by our reading of the source, a preempted request is recomputed, but its blocks return to the pool of reusable prefix blocks and may survive until it resumes."
- What is wrong: the claim is now marked as the author's reading, but "current" has no version, so the reader cannot check it. The reviewer recorded v0.31.0.
- Replacement: "In vLLM 0.31.0, by our reading of the source, ..." in both places.

**C1-7. open-problems U11, partly fixed.** `unsupported`
- Lines 1129 to 1133: "differ in ways that matter to all three topics: memory bandwidth is lower (133~GB/s on the machine behind Table~\ref{tab:budget}), there is no transfer between host and GPU memory to hide or avoid, and the cache competes with the operating system and other applications for the same memory."
- What is wrong: still no citation, and "lower" has nothing to compare against. `zhang2026siliconbench`, already in `refs.bib`, supports the third point (abstract: "memory use approaches physical capacity and throughput declines").
- Replacement: add `~\cite{zhang2026siliconbench}` after "for the same memory", and either give a data-center figure with a source or write "memory bandwidth is limited (133~GB/s on the machine behind Table 1)".

**C1-8. open-problems U10, fixed but the new text has a problem.** `unsupported`
- Lines 1124 to 1125: "Work outside the reviewed set combines some of these in pairs. All three together are open."
- What is wrong: no citation and no names. The reviewer named TRAIL (2410.01035), FastSwitch (2411.18424) and Equinox (2508.16646).
- Replacement: cite at least one of them, or write "Later systems combine them two at a time, for example predicted length with limited preemption~\cite{...}."

**C1-9. open-problems W2, fixed but the new text has a problem.** `minor`
- Line 765: "Sharing has a cost in compute: a study of co-located models measured a median slowdown of 1.57 times under contention, with a tail near 6 times, and attributes it to contention for memory bandwidth~\cite{bin2025jigslo}."
- What is wrong: the numbers are right (see check 3), but "a cost in compute" contradicts the cause given in the same sentence.
- Replacement: "Sharing has a cost in speed: ..."

---

## Check 2. Cross-section consistency

Everything below agrees everywhere it appears:

- Pool 613; topics 324 / 186 / 58 / 45 (recomputed from `pool.tsv`).
- 100 reviewed, 12 further, 112 cited, 112 in `refs.bib`, none uncited, none missing.
- 17 groups (7 + 5 + 5), five targets with 16 groups plus one, five scenarios.
- "17 of 37": recounted from Table 4 and the notes. Batch 1 only: Leviathan, Chen, DistillSpec, Online SD, Medusa, REST, Token Recycling, Lookahead (8). No batch size stated: Cascade, Draft & Verify, LayerSkip, Kangaroo, EAGLE-2, DeepSeek-V3, Sequoia, SpecDec++ in the table, plus DISCO outside it (9). Total 17.
- Table 7 "beyond batch 1": separate draft 3 of 6 (TriForce, PARD, DFlash), self-drafting 3 of 9 (EAGLE, EAGLE-3, Meta report), lookup 1 of 4 (SuffixDecoding), trees 2 of 5 (SpecInfer, SMART), under load 10 of 10. With the three founding papers (1 of 3, Xia et al.) this gives 20 of 37 beyond, 17 not, and "10 of 27" outside the under-load group. All match.
- EAGLE 1.73 to 1.21; EAGLE-3 in vLLM 1.75 to 1.01 at batch 56, in SGLang 1.81 and 1.38; MagicDec 2.51 and 0.76 to 0.90; TriForce; KIVI; ThinKV 13 to 290; DistServe 7.4 and 0.1%; Sarathi-Serve 2.6 and 5.6; MuxWise 2.2; batch 25 to 49; LRU 0.4 points and 24 GiB.
- Engine support in prose, topic tables and Table 7, except the items below.
- Abstract, Introduction and Conclusion match the body, except C1-1 and C1-2.

Problems:

**C2-1.** `minor`. Line 547: "The EAGLE family and multi-token prediction heads are in vLLM" against line 636, where EAGLE-2 has engine support "unknown". Replacement: "EAGLE, EAGLE-3 and multi-token prediction heads are in vLLM".

**C2-2.** `minor`. Table 6, line 854: "Phase splitting and KV transfer & conflict" against line 899: "Transfer is a small share of total latency on fast links". And line 853: "Prefix reuse and preemption & support" against line 896: "in a way that is also unmeasured". The table states as settled what the text calls small or unmeasured. Replacement: "small cost" for the first, "possible support (unmeasured)" for the second, or add a column that marks each row measured or argued.

**C2-3.** `minor`. Table 2 puts "Sharing and loading" under "Requests per step" and "Scheduling" under "Idle and stalled time" (lines 268 to 271). Table 7 says sharing and loading cuts "idle GPUs" and scheduling cuts "queueing delay" (lines 940, 942). Pick one description per group.

**C2-4.** `minor`. Lines 955 to 956: "outside the under-load group, 10 of 27 papers measure more than one request". The Table 7 rows above it add to 9 of 24, because the three founding papers are in no row. Replacement: "outside the under-load group, 10 of 27 papers, counting the three founding papers, measure more than one request".

**C2-5.** `minor`. Lines 518 to 519: DFlash "reports over 6 times on some tasks" against line 630 "5.1$\times$ at 1". Both are in the note (6 times is the best task on the Transformers backend, 5.1 is SGLang at batch 1). Say which: "over 6 times on some tasks in single-request tests".

**C2-6.** `minor`. Line 517 "3.67 times" and line 629 "3.67$\times$ at 1; 1.33 to 3.63$\times$ over range": two batch 1 numbers for PARD. Known from the spec report (M6), still there.

**C2-7.** `minor`. Line 745 "up to 7.4 times" against line 804 "7.4$\times$ more requests". Add "up to" in the table.

**C2-8.** `minor`. Line 283: "The seven groups below each act on one of these." Risks of sharing acts on none of the three. Replacement: "Six of the seven groups below act on one of these; the seventh limits how far reuse can go."

**C2-9.** `minor`. Table 1, lines 171 to 176: the 8k rows shown add to 34.3 ms, the Sum row says 34.4 ms (unrounded 34.36). Known from the background report (F7).

**C2-10.** `minor`. Line 788: "Hopper study". The name is never explained; the prose calls it a study on one H100. Replacement: "H100 utilization study".

---

## Check 3. New text introduced by the fixes

All checked against sources fetched today with curl. Every claim holds.

| Claim | Line | Source | Result |
|---|---|---|---|
| JigSLO: median 1.57x, tail near 6x, memory bandwidth | 765 | arxiv.org/html/2509.06261: "The median slowdown is 1.57x, while the tail reaches nearly 6x in the worst case"; abstract: "bandwidth contention among co-located instances" | holds; wording issue C1-9 |
| SCBench: eviction scores well below full cache on reused context | 990 | arxiv.org/html/2412.10319: "KV cache dropping methods, perform well only in the first request"; "Sub-O(n) memory is almost infeasible in multi-turn decoding" | holds |
| KV-Compress: eviction in a paged engine, throughput gain | 1021 to 1023 | abs/2410.00161: "evicts contiguous KV blocks within a PagedAttention framework"; "integration of our method with vLLM that increases total throughput by up to 5.18x". No TTFT in the paper. | holds |
| SpecSearch: critical batch size, four GPUs, one target, one drafter | 1059 to 1061 | html/2611.22296: "identifies the critical batch size (B*)"; "RTX 5090, H100, L40 and AMD MI300X"; "This study focuses on a single target model and a single diffusion-based drafter" | holds |
| Adaptive DHiSparse: 140 against 208 sessions | 1070 to 1072 | html/2610.13708: "At C256 the speculative configuration admits 140 sessions against 208" | holds |
| Yemets et al.: four kinds, Apple, batch 1, eviction helped, speculation lost | 1136 to 1138 | abs/2610.31479: "four optimization families"; "four Apple machines under a common single-request decode workload"; "KV-cache pruning can reach up to 1.75 times"; "all evaluated speculative decoding methods reduce throughput on Apple" | holds; see C3-1 |
| vllm-mlx and SiliconBench: 1 to 16 concurrent requests | 1138 to 1140 | abs/2601.19139: "4.3x aggregate throughput at 16 concurrent requests"; abs/2609.19169: "from concurrency 1 to 16" | holds |
| Shoham et al.: function calling, net gain | 1098 to 1099 | html/2603.05210: "Function Calling achieves 9.1% latency reduction and 10.0% throughput improvement" | holds |
| Williams et al.: subset chosen at each step | 1097 to 1098 | abs/2602.13836: "selects a vocabulary subset per decoding step" | holds |
| Orca row: up to 32 A100, 13B to 341B, 36.9x at equal latency | 787 | usenix.org/system/files/osdi22-yu.pdf: "8 NVIDIA 40-GB A100 GPUs ... at most four VMs"; Table 1 lists 13B, 101B, 175B, 341B; "36.9x throughput improvement at the same level of latency" | holds |
| Aegaeon row: 16 H800 on 2 nodes; 47 models, 1,192 to 213 GPUs | 774, 814 | ennanzhai.github.io/pub/sosp25-aegaeon.pdf: "two nodes with 16 GPUs in total ... eight NVIDIA H800"; "213 H20 GPUs, serving twenty-eight 1.8-7B models (TP=1) and nineteen 32-72B models (TP=4)"; "originally served by a total of 1,192 H20 GPUs" | holds |
| MacBook Air M5, 16 GB | 156 | `/home/ubuntu/spelunking/README.md`: "MacBook Air M5 (8-core GPU, 16 GB, fanless)"; `env.json`: "Apple M5", 17179869184 bytes | holds |
| How Table 1 was built | 154 to 158 | E00 README steps 5 to 7 and `summary.md`: five context lengths, fit 22.70 + 1.419 per 1k, 253 matmuls timed after the server stops, 133.4 GB/s best, floor 16.96 ms, 17.64 ms measured | holds |
| Selection paragraph | 75 to 94 | `pool.tsv`: 613 rows; 324 / 186 / 58 / 45. Core lists: 34 + 37 + 30 minus 1 shared = 100; 96 by bibkey plus Aegaeon (in the pool without a bibkey) = 97; Orca, Sarathi, Prompt Cache not in the pool; `open-core.tsv` 12; 58 of the 100 have no venue in `refs.bib` | every number holds; see C4-2 on the 58 |

**C3-1.** `minor`. Lines 1136 to 1138: "one study ported four kinds of optimization to Apple machines at batch 1 and reports that eviction helped". The paper evaluated four kinds (porting kernels is one of the four), and says pruning "can reach up to 1.75 times". Replacement: "one study evaluated four kinds of optimization on Apple machines at batch 1 and reports that eviction could help, by up to 1.75 times, and that every speculative method it tried lost".

**C3-2.** `minor`. Line 156: "We measured step time and idle time inside the engine". The script measured them from outside, on the running server, by reading the operating system's GPU time counter at the first and last output token. Replacement: "on the running engine".

---

## Check 4. Bibliography

All 112 entries have title, authors and year. All 110 arXiv entries were compared with the arXiv API for title, first author and year: no differences. That covers the 25 random ones (seed 20261213): agrawal2024taming, alazhar2026adaptive, barrios2026native, bin2025jigslo, cai2024medusa, chen2026dflash, chen2026faser, chu2025selective, gim2023prompt, kwon2023efficient, li2024eagle2, li2025continuum, li2025eagle, mamou2024dynamic, miao2023specinfer, pennas2026cachesolidarity, qian2024bass, sheng2023lora, wu2023fast, yu2025scale, zhang2023draft, zhang2023heavy, zhang2025jenga, zhao2025accelerating, ziashahabi2026aspire.

**C4-1.** `wrong`. 70 references print with no way to find them.
- Evidence: built `main.bbl`, for example "A. Agrawal, N. Kedia, ... R. Ramjee. Taming Throughput-Latency Tradeoff in LLM Inference with Sarathi-Serve, 2024." The style `abbrvnat` does not print the `eprint` field. The word "arXiv" occurs twice in the whole reference list. Line 92 says 58 papers "are listed here as preprints", but nothing in the list marks them.
- Fix (tested on a scratch copy): in `tools/build_refs.py`, give every entry with no venue `howpublished = {arXiv preprint arXiv:<eprint>}`, and entries with a venue `note = {arXiv:<eprint>}`.

**C4-2.** `unsupported`. Lines 92 to 94: "Of the 100 reviewed papers, 58 are listed here as preprints, either because they have not been peer reviewed or because we could not confirm a venue".
- What is wrong: about half of the 58 are published. The sentence tells the professor that most of the evidence is unreviewed when it is not, and OSDI and NeurIPS papers appear bare in the list.
- Evidence: Semantic Scholar batch lookup by arXiv id today returns a venue for 30 of the 58. I trust the ones with a DBLP conference key or that are well known: agrawal2024taming (OSDI 2024), cai2024medusa (ICML 2024), chen2025towards (ASPLOS 2026), duan2024muxserve (ICML 2024), fu2024break (ICML 2024), fu2024efficient (NeurIPS 2024), li2024eagle (ICML 2024), li2024eagle2 (EMNLP 2024), li2024snapkv (NeurIPS 2024), li2025eagle (NeurIPS 2025), lin2024qserve (MLSys 2025), liu2023scissorhands (NeurIPS 2023), mamou2024dynamic (ENLSP workshop 2024), pan2025kvflow (NeurIPS 2025), qian2024bass (ACL 2024), sadhukhan2024magicdec (ICLR 2025), sheng2023fairness (OSDI 2024), siavashi2026dissecting (IISWC 2026), xia2022speculative (Findings of EMNLP 2023), zhang2023heavy (NeurIPS 2023), zhang2025jenga (SOSP 2025), zhang2025tail (NeurIPS 2025), zheng2023sglang (NeurIPS 2024), zhou2023distillspec (ICLR 2024). Returned by Semantic Scholar but worth a second look: an2025pard (ICLR), li2025nightjar (Journal of Systems Architecture), liao2026zipage (ACL 2026), pennas2026cachesolidarity (Middleware 2026), rathi2026requests (ACM SIGOPS ATC 2026), yao2024cacheblend (ACM TOCS; I know it as EuroSys 2025). From memory only, not confirmed today: zhu2024nanoflow (OSDI 2025), chen2024sequoia (NeurIPS 2024), liu2024kangaroo (NeurIPS 2024).
- Among the 12 further papers, the arXiv comment field gives a venue that `refs.bib` lacks: li2024scbench ("Accepted at ICLR 2025"), williams2026speculative ("Findings of ACL 2026"), ziashahabi2026aspire ("Accepted to COLM 2026"), yemets2026evaluating (two NeurIPS 2026 workshops).
- The notes and core lists record no venue that `refs.bib` misses; the gap is in the lookup, which used only the arXiv comment field.
- Fix: fill `published_venue` in the core lists for the entries above, rebuild, and replace the count. If there is no time: "Of the 100 reviewed papers, 58 are listed without a venue. Many of these have since been published; we did not confirm each venue."

**C4-3.** `wrong`. Notes to self print in the reference list.
- `refs.bib` line 752: `howpublished = {arXiv (comment says accepted by IEEE TIFS)}` prints as "arXiv (comment says accepted by IEEE TIFS), 2024." Replacement: `howpublished = {IEEE Transactions on Information Forensics and Security, to appear}` (the arXiv comment says "accepted for publication by IEEE Transactions on Information Forensics and Security (TIFS)").
- `refs.bib` line 251 (`gim2023prompt`): `note = {arXiv comment: To appear at MLSys 2024}` prints after "MLSys 2024, 2023." Delete the note.
- `refs.bib` line 311 (`huang2025adaspec`): the `note` repeats the venue after "SoCC 2025, 2025." Delete the note.

**C4-4.** `wrong`. `refs.bib` line 938: `title = {{λScale: Enabling Fast Scaling ...}}`. The character is not in the font. The log says "Missing character: There is no λ (U+03BB)" and the title prints as "Scale: Enabling Fast Scaling". Replacement: `{{$\lambda$Scale: Enabling Fast Scaling ...}}` (tested). The table row at line 815 already uses `$\lambda$Scale` and prints correctly.

**C4-5.** `minor`. Aegaeon authors are initials only (`refs.bib` line 851). From the paper's first page: Yuxing Xiang and Xue Li and Kun Qian and Yufan Yang and Diwen Zhu and Wenyuan Yu and Ennan Zhai and Xuanzhe Liu and Xin Jin and Jingren Zhou. Title, venue (SOSP '25, October 13 to 16, 2025, Seoul) and first page 1030 match.

**C4-6.** Orca entry checked against the USENIX PDF: authors, title, OSDI 22, Carlsbad, pages 521 to 538 all correct. No change needed.

**C4-7.** `minor`. Entries marked VERIFY: `extraction/gpu-extra.bib` marks `yu2022orca` (now verified, C4-6) and `xiang2025aegaeon` (author names, C4-5). `extraction/kv-extra.bib` has none. The two VERIFY comments are also copied into `refs.bib` (lines 10 and 924 to 925), attached to the wrong entries. They do not print; remove them.

**C4-8.** `minor`. Other printing problems:
- `gim2023prompt`: "Seung-seob Lee" prints as "S. seob Lee". Write `{Seung-seob} Lee`.
- `sivashanmugam2026elastic`: title has "Serving:A Working" with no space (as on arXiv). Add the space.
- Venue and year disagree in print because the year is the arXiv year: "MLSys 2024, 2023.", "ICML 2023, 2022.", "NAACL 2024, 2023.", "OSDI 2026, 2025." and others. Use the venue year, or drop the year from the venue string.
- `deepseekai2024deepseek2` prints about 200 authors over many lines. Write `author = {{DeepSeek-AI}}`.
- `H$_2$O`, `Draft \& Verify`, and accented names (Íñigo, Ré, Munhá, François) print correctly. All titles are double-braced, so capitalization prints as on arXiv, including "SARATHI". No entry contains `S$^3$R`.

---

## Check 5. Build

Built with tectonic into `/tmp/claude-1001/-home-ubuntu-spelunking/c32c35db-3dc8-49ae-9610-83c8292ad8ea/scratchpad/final-build2/`.

- 29 pages: text to page 21, references pages 21 to 28, Table 7 alone on page 29.
- No LaTeX errors. No undefined references or citations.
- Warnings other than underfull boxes:
  - "Float too large for page by 37.42044pt on input line 656" (Table 4).
  - "Float too large for page by 47.95569pt on input line 818" (Table 5).
  - "Missing character: There is no λ (U+03BB)" at `main.bbl` line 677 (C4-4).
  - tectonic: "internal consistency problem when checking if main.bbl changed" and "TeX rerun seems needed, but stopping at 6 passes". This remains after the fixes below and the output is complete; I read it as a tectonic quirk.
- Table pages (from `main.aux`): Table 3 (KV cache) page 9, Table 4 (speculative decoding) page 13, Table 5 (GPU) page 16, Table 6 (interactions) page 17, Table 7 (comparison) page 29. Also Table 1 page 4, Table 2 page 5.

**C5-1.** `wrong`. Table 7 is on page 29, after the references. It is cited on page 18. Cause: line 911 `\begin{table}[t]`; the table is taller than LaTeX allows at the top of a page, so it waits until the end. Fix: `\begin{table}[tp]`. Tested: it moves to page 19.

**C5-2.** `wrong`. Tables 4 and 5 are taller than the page. In the extracted text of page 16 the last row of Table 5 touches the page number ("research16"). Fix (tested, both warnings go away): after `\footnotesize` at lines 615 and 778 add `\setlength{\tabcolsep}{4pt}\renewcommand{\arraystretch}{0.9}`.

**C5-3.** `minor`. Each topic table sits on a page of its own two to four pages after its section starts (Table 5 for Section 6 lands inside Section 7). This is tolerable with `[p]` floats, but a `\clearpage` before Section 7 would keep Table 5 inside Section 6.

I could not render pages to images. This machine has no pdftoppm, mutool, Ghostscript, ImageMagick, or browser, and no Python PDF renderer. I extracted the page text with the `pypdf` copy in the scratchpad, which confirms what is on each page and the collision in C5-2, but not column widths or visual spacing. Someone should look at pages 9, 13, 16 and 19 after the fix.

---

## Check 6. Read as the professor would

Against the sample survey (arXiv 2603.20397: systematic review, five directions, per-category analysis, seven deployment scenarios):

| Element | Present? |
|---|---|
| Background formulas | Yes. Four equations: KV cache size, step budget, weight-read floor, expected accepted tokens. |
| Taxonomy | Yes, as Table 2. No figure. |
| Per-category sections with comparison tables | Yes. Sections 4 to 6, Tables 3 to 5. |
| One large comparison table | Yes, Table 7, but it prints on the last page (C5-1). |
| Mapping to deployment scenarios | Yes, five scenarios in Section 8.2, as prose only. |

The paper has no figure at all. A taxonomy tree and a small table of scenario against recommended technique would bring it closer to the sample. `minor`.

Section lengths are in proportion: KV cache 191 lines, speculative decoding 203, GPU 160, open problems 140, interactions 72. No section is out of proportion.

### The three weakest passages

**C6-1.** `unsupported`. Engine-support statements carry no source anywhere. Examples: line 375 "8-bit floating point in vLLM and SGLang, an experimental 4-bit format in SGLang, and group-wise integers in MLX"; lines 547 to 548; line 708 "Chunked prefill is now the default in vLLM and is in SGLang"; lines 823 to 825 "vLLM schedules the next step asynchronously by default and SGLang runs its scheduler one batch ahead"; the last column of Tables 3 to 5. The captions say "as recorded in our sources", and the sources are not in the paper. Adoption is one of the paper's two headline columns, so this is the largest gap in support. Fix: add one short table or a set of footnotes giving, per engine, the version and the documentation page or pull request, with an access date. At minimum state the versions once in Section 2.3: "Engine support refers to vLLM 0.31, SGLang 0.5.x, ... as documented in December 2026."

**C6-2.** `unsupported`. Lines 947 to 952: "First, exactness predicts adoption. In every group that is fully in the engines, the form the engines ship keeps the output unchanged". The evidence shows that what was adopted is mostly exact. It does not show that exact methods get adopted: most exact rows in Tables 3 to 5 read "research". Replacement: "First, what engines adopt is almost always exact. In every group ..." The Abstract (line 25) already uses the careful form.

**C6-3.** `unsupported`. The claim that carries the whole framing has one laptop and one extrapolation behind it. Line 20: "At small batch size and short context the cost of that step is mostly the time to read the model's weights from memory". Lines 132 to 134: "At small batch size the arithmetic is small and the cost is mostly reading the matrices from memory." Lines 479 to 481: "at small batch size a forward pass is limited by reading the weights". None has a citation; the worked example is "one model on one machine" by the paper's own words. Fix: cite `siavashi2026dissecting` and `leviathan2022fast` at line 134, and write "is typically limited".

Also weak, already listed: the unified-memory paragraph (C1-7), the vLLM source reading (C1-6), and the uncited "pairs" sentence (C1-8).

### Leftover notes, internal labels, glossary

- No TODO, no R or E record numbers, no "ledger" or "extraction sheet" in the printed text. No em dashes.
- `minor`. Lines 279, 470, 673 are TeX comments that name internal files ("% Sheets: extraction/kv/, core list: extraction/kv-core.tsv"). They do not print. Remove them if the source is sent.
- `minor`. "pool" is used for the screened set at lines 75, 79, 82, 90 and 1012. It is defined at line 75, so it reads acceptably. "the screened set" would avoid the internal word. Lines 387, 1030, 1042 and 1070 use "pool" for memory pools, which is fine.
- `minor`. Line 333: "time per later token" should be "TPOT".
- `minor`. Lines 931 to 934 (Table 7): "target passes per token" should be "forward passes of the target per token".
- `minor`. Line 430 "concurrent programs" and line 1139 "1 to 16 concurrent requests". These are the sources' own load settings, not batch sizes, so they may stay; "requests at once" avoids the word.
- Line 215 spells out "Time per output token" once to define TPOT. That is needed in a paper.
- "batch size", "decode step", "forward pass", "weights matmul", "small kernels", "step budget", "weight-read floor", "TTFT" and "TPOT" are used as the glossary asks everywhere else.
- `minor`. MLX, llama.cpp and TGI appear in tables and prose without being introduced. Section 2.3 names only vLLM and SGLang. Add one sentence.

---

## What I could not check

- Page images: no renderer on this machine (see check 5).
- Engine-support statements against engine documentation or code. I checked them only for agreement inside the paper.
- Reviewer findings marked `minor` in the seven reports. Only `wrong` and `unsupported` were tracked.
- Whether BASS's speedup at its largest batch size is below its batch 1 speedup (spec W4).
- The venues in C4-2 beyond the arXiv comment field and one Semantic Scholar lookup. Three are from memory and marked so.
- The three papers the reviewer named for C1-8 (TRAIL, FastSwitch, Equinox). I did not fetch them.
- Body claims that the section reviewers had already marked correct. I re-verified only the text added after their reports.
