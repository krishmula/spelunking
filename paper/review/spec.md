# Fact check: Speculative Decoding section

Scope: `main.tex` lines 495 to 705 (`\section{Speculative Decoding}`, `eq:accept`, `tab:spec`, Summary).
Method: all 37 papers fetched from `https://arxiv.org/html/<eprint>` and searched as text. Figures (images) were not read. Engine support was checked against the notes and the cited ledger rows only (no live engine docs fetched).

Findings by severity: 6 `wrong`, 4 `unsupported`, 9 `minor`.

---

## Wrong

### W1. SuffixDecoding: 2.8 times is not EAGLE-3's speedup
- Lines 589 to 591: "it reports 5.3 times on a SQL agent benchmark, against 2.8 times for EAGLE-3~\cite{oliaro2024suffixdecoding}"
- Problem: 2.8x is how much faster SuffixDecoding is than EAGLE-2/3, not EAGLE-3's speedup over plain decoding. EAGLE-3's own speedup is then about 5.3 / 2.8 = 1.9x.
- Evidence: https://arxiv.org/html/2411.04975 "In AgenticSQL, SuffixDecoding obtains a mean speedup of 5.3× over vanilla decoding, a 2.8× improvement over EAGLE-2/3, and 1.9× higher than Token Recycling."
- Fix: "it reports a mean of 5.3 times on a SQL agent benchmark, 2.8 times faster than EAGLE-2 and EAGLE-3~\cite{oliaro2024suffixdecoding}"

### W2. EAGLE-3: 1.81 times at batch 2 is the SGLang number, not vLLM
- Lines 622 to 623: "The EAGLE-3 authors' own engine tests show 1.81 times at batch 2 and 1.01 times at batch 56 in vLLM~\cite{li2025eagle}."
- Problem: two tables are mixed. In vLLM the batch 2 figure is 1.75x. 1.81x at batch 2 is from SGLang, where batch 56 gives 1.34x and batch 64 gives 1.38x. The SGLang runs were done by the SGLang team, not the authors.
- Evidence: https://arxiv.org/html/2503.01840 Table 5 (vLLM): "EAGLE-3 / 1.75x / 1.68x / 1.58x / 1.49x / 1.42x / 1.36x / 1.21x / 1.01x" for batch 2, 4, 8, 16, 24, 32, 48, 56. Table 3 (SGLang): "EAGLE-3 / 1.81x / 1.82x / 1.62x / 1.48x / 1.39x / 1.32x / 1.38x / 1.34x / 1.38x" for batch 2 to 64, "The experiments were conducted by the SGLang team."
- Fix: "The EAGLE-3 paper reports engine tests: in vLLM, 1.75 times at batch 2 falling to 1.01 times at batch 56; in SGLang, 1.81 times at batch 2 and 1.38 times at batch 64~\cite{li2025eagle}."

### W3. The 21-token tree result is from SGLang, and the sentence contradicts itself
- Lines 617 to 621: "A measurement study of the methods shipped in vLLM found that all of them beat plain decoding, but by less as batch size grew: EAGLE fell from 1.73 times at batch 1 to 1.21 times at batch 128, and a 21-token tree fell below 1 at batch 64~\cite{liu2025speculative}."
- Problem: the tree test was run in SGLang v0.5.9, not vLLM. Also "all of them beat plain decoding" and "fell below 1" cannot both describe the same set.
- Evidence: https://arxiv.org/html/2601.11580 "We next evaluate tree-style verification in SGLang v0.5.9 ... We use SGLang for this study because the draft-tree path in the vLLM version we evaluated is not yet sufficiently optimized". "By batch size 64, the k=21 tree falls below 1× speedup on all workloads for both models, whereas the chain remains above 1× throughout." And for vLLM: "Across all workloads, every SD variant outperforms the no-SD baseline."
- Fix: "A measurement study of the methods shipped in vLLM found that all of them beat plain decoding, but by less as batch size grew: EAGLE fell from 1.73 times at batch 1 to 1.21 times at batch 128. In a separate test in SGLang, a 21-token draft tree fell below 1 at batch 64 while a 3-token chain stayed above 1~\cite{liu2025speculative}."

### W4. Summary: "the speedup fell with batch size in every case"
- Lines 699 to 700: "Where larger batches were measured, the speedup fell with batch size in every case except long-context generation."
- Problem: the overall trend holds, but "in every case" is false. Short-context counterexamples:
  - EAGLE-3 in SGLang: 1.32x at batch 32, 1.38x at 48, 1.34x at 56, 1.38x at 64; also 1.81x at 2 to 1.82x at 4 (Table 3, 2503.01840). The abstract advertises this: "EAGLE-3 achieves a 1.38x throughput improvement at a batch size of 64."
  - EAGLE (first paper): Vicuna 7B 2.65x at batch 3, 2.76x at batch 4. https://arxiv.org/html/2401.15077 "the speedup ratio at bs=4 is higher than at bs=3".
  - BASS: OPT 13B FP16 mean speedup 2.16x at batch 1, 2.34x at batch 2, 2.13x at batch 4; CodeGen 16B 2.31x at 1, 2.43x at 2 (Tables 1 and 2, https://arxiv.org/html/2404.15778).
  - DFlash in SGLang, Qwen3-Coder-30B-A3B on MBPP: "3.2× / 3.0× / 3.2× / 3.3× / 3.1×" for batch 1, 4, 8, 16, 32, which is flat (Table 3, https://arxiv.org/html/2602.06036).
  - Papers that do fall monotonically: PARD (3.63, 3.16, 2.59, 1.90, 1.33 for batch 1 to 16), EAGLE-3 in vLLM, the vLLM measurement study, SMART's MSD baseline, DFlash on Qwen3-4B and 8B, SpecInfer (stated in text).
  - Long-context exceptions as claimed: MagicDec (rises with batch size above the critical length), TriForce (1.89x at batch 2 with 56K, 1.90x at batch 6 with 19K, 1.72x at batch 10 with 12K; context shrinks as batch grows, so not a clean sweep).
- Fix: "Where larger batches were measured at short context, the speedup at the largest batch size was below the speedup at batch 1 or 2 in every case, though not always at every step: EAGLE-3 in SGLang levelled off near 1.35 times from batch 32 to 64, and DFlash on a 30B mixture-of-experts model stayed near 3 times from batch 1 to 32. Long-context generation is the exception."

### W5. Summary: which methods engines merged
- Lines 700 to 702: "The methods that engines merged are the ones with low drafting cost and no second model to manage: trained heads and lookup."
- Problem: contradicts the section's own table and the ledger. Separate draft models are merged too: the generic draft model mode in vLLM and llama.cpp (rows 662, 663), PARD in vLLM (row 668), DFlash in SGLang (row 669).
- Evidence: ledger R04:L128 "vLLM lists EAGLE, LiLiCorr, MTP, draft model, PARD, n-gram, suffix ..."; R04:L153 "llama-server supports a draft model and several n-gram history methods"; R05:L97 lists DFLASH as an SGLang mode.
- Fix: "Engines have merged all three draft sources: separate draft models, trained heads and lookup. Trained heads have the widest support (Section 4.3)." Or drop the sentence.

### W6. TriForce row: batch sizes tested
- Line 667: "TriForce~\cite{sun2024triforce} & model plus partial KV & 1; 6 & 2.31$\times$; 1.9$\times$ at batch 6 & research \\"
- Problem: the batching table covers batch 2, 6 and 10, not only 6, and the context length changes with the batch size.
- Evidence: https://arxiv.org/html/2404.11912 Table 4: "(2,56K) ... 0.0 / 1.89×", "(6,19K) ... 0.0 / 1.90×", "(10,12K) ... 0.0 / 1.72×".
- Fix: "1; 2, 6, 10" and "2.31$\times$ at 1; 1.9$\times$ at batch 6 (19K context); 1.72$\times$ at batch 10 (12K)".

---

## Unsupported

### U1. Kangaroo row: batch size 1 is not stated in the paper
- Line 672: "Kangaroo~\cite{liu2024kangaroo} & shallow layers, adapter & 1 & up to 1.68$\times$ & research \\"
- Problem: the note read "Under single-sequence verification" as batch 1. In the paper that phrase means verifying one drafted sequence instead of a token tree. The word "batch" does not occur in the paper. Spec-Bench is run one request at a time, but Kangaroo does not say so.
- Evidence: https://arxiv.org/html/2404.18911 "Under single-sequence verification, Kangaroo achieves speedups up to 1.68× on Spec-Bench"; no match for "batch" in the full text.
- Fix: batch column "n.s." (or "n.s. (Spec-Bench)").

### U2. MagicDec: "the same method" at 4k
- Lines 645 to 649: "a draft that reads a compressed cache gives up to 2.51 times at 100k tokens. At 4k tokens the same method gives 0.76 to 0.90 times, a slowdown~\cite{sadhukhan2024magicdec}."
- Problem: the two numbers come from different setups. 2.51x is SnapKV self-speculation of LLaMA-3.1-8B on 8 H100 at batch 41. 0.76 to 0.90x is LLaMA-3.1-8B self-speculation on 8 A100, batch 32 to 256, in the appendix table. In that same table LLaMA-2-7B-32K at 4k is faster with speculation (1.02 to 1.21x self-speculation, 1.13 to 1.32x with a TinyLlama draft), so "at 4k it is a slowdown" holds for one model only.
- Evidence: https://arxiv.org/html/2408.11049 Table 2: "Llama3.1-8B / SnapKV / CWE / 8xH100 / 100000 / 41 / ... / 2.51". Table 3(c) "LLaMA-3.1-8B Self Speculation": "4000 / 32 ... 0.90", "4000 / 256 ... 0.76". Table 3(b) "LLaMA-2-7B-32K Self Speculation": "4000 / 32 ... 1.02", "4000 / 128 ... 1.21". The paper: "GQA model like LLaMA-3.1-8B tends to have higher S_inflection".
- Fix: "... gives up to 2.51 times at 100k tokens (LLaMA-3.1-8B, batch 41). At 4k tokens the same model gets 0.76 to 0.90 times at batch 32 to 256, a slowdown, while an older model without grouped-query attention still gains 1.02 to 1.21 times~\cite{sadhukhan2024magicdec}." Table row 692: "2.51$\times$ at 100k; 0.76 to 0.90$\times$ at 4k (LLaMA-3.1-8B)".

### U3. TurboSpec row: "partly in vLLM"
- Line 686: "TurboSpec~\cite{liu2024turbospec} & any, length by goodput & request rate & up to 3.16$\times$ lower latency & partly in vLLM \\"
- Problem: the note says "research code only for the goodput controller". What vLLM ships is a static user table that uses neither acceptance nor goodput, and no ledger row ties it to TurboSpec.
- Evidence: ledger R04:L129 "vLLM dynamic SD is a user-supplied batch-size to K table ... It does not use acceptance or context length"; R04:L132 says the runtime-only milestone "is still unmet in 2026".
- Fix: "research (built on vLLM)". The Summary's last sentence already describes the vLLM table correctly.

### U4. Summary count: "17 report results at batch 1 only or do not state a batch size"
- Line 698: "Of the 37 papers reviewed in this section, 17 report results at batch 1 only or do not state a batch size."
- Problem: 37 is right (37 keys in `spec-core.tsv`, all cited). My recount gives 18, or 17 only if SuffixDecoding is moved out because of its one 8-task vLLM test. The table lists SuffixDecoding as batch "1", so table and count disagree.
- Recount:
  - Batch 1 only, stated (8): leviathan2022fast, chen2023accelerating, zhou2023distillspec, liu2023online, cai2024medusa, he2023rest, fu2024break, luo2024turning.
  - Batch 1 for all speedup comparisons, plus one end-to-end run with 8 tasks at once (1): oliaro2024suffixdecoding ("on a single H100 GPU with batch size 1"; "run with a concurrency of 8 tasks running simultaneously").
  - Batch size not stated (9): chen2023cascade, zhang2023draft, elhoushi2024layerskip, liu2024kangaroo, li2024eagle2, deepseekai2024deepseek2, chen2024sequoia, huang2024specdec, mamou2024dynamic.
  - More than one batch size (12): xia2022speculative (latency and throughput curve, memory at batch 1 to 32), sun2024triforce (1, 2, 6, 10), an2025pard (1 to 16), chen2026dflash (1 to 32), li2024eagle (1 to 4, throughput at 7), li2025eagle (1 to 64), tang2025efficient (1 and larger), miao2023specinfer, wang2026smart (1 to 32), qian2024bass (1 to 16), liu2025speculative (1 to 128), zhang2025correctness (headline at 8).
  - Large batch only (1): sadhukhan2024magicdec (32 to 256).
  - Open-loop request rates or traces (6): liu2024turbospec, li2025adaserve, huang2025adaspec, li2025nightjar, chen2026faser, kong2026interpretable.
- Fix: "Of the 37 papers reviewed in this section, 18 report speedups at batch 1 only or do not state a batch size." If 17 is kept, change the SuffixDecoding row to "1; 8 tasks at once" so the table agrees.

---

## Minor

### M1. Formula assumption not stated
- Lines 517 to 518: "If each draft token is accepted with probability $\alpha$, the expected number of tokens from one target pass is~\cite{leviathan2022fast}"
- The formula, alpha and gamma match the source. The source states the assumption and calls it an approximation.
- Evidence: https://arxiv.org/html/2211.17192 "If we make the simplifying assumption that the βs are i.i.d., and denote α=E(β), then the number of tokens produced by a single run of Algorithm 1 is a capped geometric variable, with success probability 1−α and cap γ+1". Later: "the simplifying assumption that the βs are i.i.d. being only an approximation".
- Fix: "If each draft token is accepted independently with the same probability $\alpha$ (a simplifying assumption in the source), the expected number of tokens from one target pass is~\cite{leviathan2022fast}"

### M2. EAGLE row: "1; up to 8"
- Line 674. Speedup ratios are given for batch 1 to 4. Batch 8 is the largest that fits for plain decoding; EAGLE's largest is 7, and only throughput is given there.
- Evidence: https://arxiv.org/html/2401.15077 Table 7 "Batch size / 1 / 2 / 3 / 4 / Throughput / Vicuna 7B / 2.90x / 2.87x / 2.65x / 2.76x / 1.97x"; "the maximum batch size (bs) for vanilla autoregressive decoding and EAGLE are 8 and 7".
- Fix: batch "1 to 4 (throughput at 7)"; headline "2.1 to 3.8$\times$ at 1; 2.76$\times$ at 4".

### M3. EAGLE-3 row does not name the engine
- Line 676: "3.0 to 6.5$\times$ at 1; 1.01$\times$ at 56". 1.01x at 56 is vLLM only; SGLang gives 1.34x at 56 and 1.38x at 64 (see W2).
- Fix: "3.0 to 6.5$\times$ at 1; 1.01$\times$ at 56 (vLLM); 1.38$\times$ at 64 (SGLang)".

### M4. BASS row: "up to 8+"
- Line 691. Tables run batch 1, 2, 4, 8 for OPT 13B and CodeGen 16B, and 1 to 16 for the 7.8B model (2.15x at 8, 1.70x at 16).
- Evidence: https://arxiv.org/html/2404.15778 Table 3: "8 / ... 5.8 ms / 2.15×", "16 / ... 8.0 ms / 1.70×".
- Fix: batch "1 to 16"; headline "2.15$\times$ at batch 8; 1.70$\times$ at 16".

### M5. SMART: "a fixed-tree method"
- Lines 611 to 613: "a fixed-tree method fell from 2.20 times at batch 1 to 0.82 times at batch 32."
- The numbers are right. The baseline is MSD, a multimodal method whose tree is built per context by a likelihood rule with a fixed node budget, measured on vision-language tasks on an RTX Pro 6000. "Fixed-tree" is not the paper's description.
- Evidence: https://arxiv.org/html/2604.09731 "MSD degrades sharply (RTX Pro 6000: 2.20×→0.82× from batch 1 to 32; L40S: 1.82×→0.90× from batch 1 to 12)"; "Likelihood-maximizing tree methods such as Multimodal Speculative Decoding (MSD)".
- Fix: "a tree method that keeps the same tree budget at every batch size fell from 2.20 times at batch 1 to 0.82 times at batch 32 on a multimodal model."
- Row 685: "15.4\% over EAGLE-3" is the abstract's LLM average and matches the body's temperature 1 figure ("+19.6% at T=0 and +15.4% at T=1"). The batch size for that number is not stated in the text I could read; the 1 to 32 sweep is the MSD table. Suggest "15.4 to 19.6\% over EAGLE-3".

### M6. PARD: 3.67 against 3.63
- Lines 543 to 544 and 668: "3.67 times ... at batch 1" and "3.67$\times$ at 1; 1.33 to 3.63$\times$ over range".
- The paper's abstract says 3.67x, but its tables give 3.63x for the same 264.88 tokens per second, and its batch 1 column is 3.63x. The row shows both for batch 1.
- Evidence: https://arxiv.org/html/2504.18583 abstract "up to 3.67× speedup on LLaMA3.1-8B, reaching 264.88 tokens per second"; Table 5 "PARD / 3.63 / 3.16 / 2.59 / 1.90 / 1.33" for bs 1, 2, 4, 8, 16.
- Fix: row "3.63$\times$ at 1 (3.67 in abstract); 1.33$\times$ at 16".

### M7. Rows whose headline is not over plain decoding
- Caption: "Speedups are over decoding without speculation unless noted".
- Line 688 AdaServe "up to 1.9$\times$ goodput": against the best baseline system. https://arxiv.org/html/2501.12162 "improves goodput by up to 1.9× compared to the best performing baselines".
- Line 690 FASER "up to 53\% more throughput": against other speculative systems. https://arxiv.org/html/2604.20503 "up to 53% higher throughput and 1.92× lower latency than state-of-the-art SD systems".
- Fix: add "over best baseline" and "over prior speculative systems".

### M8. DFlash and SuffixDecoding rows
- Line 669 DFlash engine "SGLang": the paper also reports vLLM runs and the ledger says vLLM's dynamic mode "was tested with Eagle, Eagle-3 and DFlash" (R04:L129). https://arxiv.org/html/2602.06036 "Table 12: vLLM results for Qwen3.5-9B". Fix: "SGLang, vLLM".
- Line 681 SuffixDecoding batch "1": see U4. Fix: "1; 8 tasks at once (end to end)".

### M9. SpecInfer row: "1 to 4+"
- Line 682. The text names batch 1, 2 and "BS ≥4"; the exact sizes are in figures I could not read. The 1.5 to 2.8x headline is against vLLM, TGI and FasterTransformer without speculation in the distributed setting, with no batch size attached in the text.
- Evidence: https://arxiv.org/html/2305.09781 "For small batch sizes (i.e., BS = 1 and 2) ... For large batch sizes (i.e., BS ≥4)"; "SpecInfer's performance improvement over existing systems reduces as the batch size ... increases."
- Fix: keep, or write "1, 2, 4 and above".

---

## Checked and found correct

Specific items the task asked about:
- Item 5, formula: present in Leviathan et al. with the same meaning of alpha and gamma, "one target pass" matches "a single run of Algorithm 1". Only the assumption is missing (M1).
- Item 6, "independently": supported by both papers. Chen et al.: "the work in this manuscript was undertaken concurrently and independently of the work on speculative decoding from Leviathan et al. (2022)". Leviathan et al.: "an independent implementation of speculative decoding (Chen et al., 2023) showed similar 2X-2.5X improvements on Chinchilla 70B."
- Item 8, under-load numbers: 1.73 to 1.21 (correct, Llama3.1-8B on GSM8K), tree below 1 at batch 64 (correct number, wrong engine, W3), 42 to 95% verification (correct), 1.01 at batch 56 in vLLM (correct), 1.81 at batch 2 (wrong engine, W2), 2.51 at 100k and 0.76 to 0.90 at 4k (numbers correct, framing U2), 90.8 to 97.3% (correct, against batch 1 plain decoding).
- Item 9, negative claims:
  - "Both founding papers measured at batch 1": correct ("We measure walltime improvements with a batch size of 1"; "We run the tasks at batch size 1 with SpS and ArS").
  - Xia et al. "relaxed the acceptance rule and so was not exact": correct ("Spec-Verification allows the decoding results of SpecDec to be slightly different from AR greedy decoding").
  - Draft & Verify "needs no extra weights": correct.
  - "None of these papers evaluates an eviction policy": correct. SuffixDecoding only says "it is also straightforward to incorporate cache eviction (e.g. LRU)". Token Recycling ablates three rules for overwriting its fixed table, which is not eviction from a shared store.
  - "all main results are at batch 1" for the lookup group: correct for REST, Token Recycling, Lookahead and SuffixDecoding's comparisons.
  - Table "n.s." for Cascade, Draft & Verify, LayerSkip, EAGLE-2, DeepSeek-V3, Sequoia, SpecDec++: correct; none states a batch size for its results.
  - "only a simple form in an engine: vLLM accepts a user-supplied table": matches ledger R04:L129 and R05:L145.
- Item 10, LaTeX: `amsmath`, `booktabs`, `tabularx` are loaded; all 37 cite keys resolve in `refs.bib`; `\ref{sec:background}` resolves; no em or en dashes in the section. A build log already in the session scratchpad (timestamp equal to `main.tex`) shows two underfull boxes in the table at line 694 and no overfull box or error there.

Counts (approximate): about 185 discrete claims checked (124 table cells in 31 rows, about 60 prose claims). 19 findings touch about 24 of them. About 160 were found correct, including every mechanism description, the draft source column, and these headline numbers: Leviathan 2 to 3x, Chen 2 to 2.5x, DistillSpec 10 to 45%, OSD 1.42 to 2.17x, Cascade 81%, TriForce 2.31x and 1.9x, DFlash over 6x, 5.1x and 2.8x, block of 16, Draft & Verify 1.21 to 1.99x, LayerSkip 1.34 to 2.16x, Kangaroo 1.68x, Medusa 2.2 to 2.8x, EAGLE 2.1 to 3.8x, EAGLE-2 3.05 to 4.26x, EAGLE-3 3.0 to 6.5x, DeepSeek 85 to 90% and 1.8x, REST 1.62 to 2.36x, Token Recycling under 2 MB and about 2x, Lookahead 56 to 120x arithmetic and 1.5 to 2.3x, SuffixDecoding 5.3x, SpecInfer 1.5 to 2.8x, Sequoia 4.04x, SpecDec++ 2.04 to 2.26x, SpecDec++ and DISCO about 10%, SMART 2.20 and 0.82, TurboSpec 3.16x, AdaSpec 1.23 to 1.79x, AdaServe 1.9x, Nightjar 27%, FASER 53%, BASS 2.15x at batch 8, the Meta report's three engineering points, and the latency model's conclusion.

Engine support column: all entries other than U3 and M8 agree with the notes and ledger rows (R04:L27, L46, L128, L129, L153, L241; R05:L97, L155; R06:L25, L26). Two caveats that are not errors: the Leviathan and Chen rows rest on the generic draft model mode, which no ledger row ties to those papers by name, and llama.cpp MTP support is evidenced only by two bug reports.

## Could not verify

- SpecInfer's exact batch sizes and where its 1.5 to 2.8x holds: only in figures, which the HTML text does not expose.
- The batch size behind SMART's 15.4% figure: not stated in the text I could search.
- Whether Kangaroo, LayerSkip, Sequoia, EAGLE-2, SpecDec++ and DISCO in fact ran at batch 1: none says so. Sequoia hints at it ("the tree structure used in [28] for batch size 1").
- Current engine support: checked against the ledger rows (fetched 2026-10-20), not against live vLLM, SGLang, llama.cpp or TGI docs. Whether vLLM's "MTP" mode is DeepSeek-V3's module specifically is not shown by the ledger.
- Overfull boxes: no LaTeX engine is installed for me to rebuild, so the LaTeX check relies on the existing build log noted above and on reading the source.
- arXiv HTML serves the latest version of each paper; numbers in earlier versions may differ (the ledger notes this for Nightjar).
