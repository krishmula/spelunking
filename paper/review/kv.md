# Fact check: KV Cache Management (main.tex lines 288 to 493)

Checked against the arXiv HTML of all 34 cited papers (fetched 2026-12-13), the notes in `extraction/kv/`, and the cited ledger rows. Line numbers refer to `paper/main.tex`.

Totals: 2 `wrong`, 5 `unsupported`, 14 `minor`.

## Wrong

### W1. Output length increase is from a selected subset
- **Line 372 to 374, and Summary line 490:** "outputs became 1.55 to 1.76 times longer on average, which can raise end-to-end latency"
- **Problem:** The 1.55 to 1.76 figures (Table 4 of the study) are not an average over the workload. They are computed on 200 ShareGPT requests chosen because compression already made their output longer. Over all 1,000 sampled requests the paper reports only that 21 to 27% of samples grew by at least 1.5 times, while 7 to 17% shrank by half.
- **Evidence:** https://arxiv.org/html/2503.24000 section 4.3: "We choose 200 requests from ShareGPT, in which KV cache compression techniques yield longer responses than FP 16 baseline when adopting LLaMA-7B. ... We report the average semantic score and relative length increase in Table 4." Also: "more than 20% of the samples show at least a 1.5 × increase in response length." Table 5 gives the per-method shares (longer by 50% or more: KIVI 24.5%, GEAR 27.1%, H2O 21.3%, StreamingLLM 26.4%).
- **Proposed replacement:** "and compression made outputs longer for a sizeable share of requests: 21 to 27% of sampled requests grew by at least half, and among 200 requests whose output grew, the mean growth was 1.55 to 1.76 times. Longer outputs can raise end-to-end latency"
- **Severity:** wrong

### W2. LRU gap is not limited to 24 GiB
- **Line 421 to 424:** "found least-recently-used within 0.4 points of the best online policy at 1~TiB of capacity, with larger differences only at the smallest capacity tested, 24~GiB"
- **Problem:** The paper says the gap persists well above 24 GiB on several traces. LRU catches up at 37 GiB on one trace and only at 60 to 462 GiB on others. The 0.4 point result is also stated for a six-policy subset on three extra traces (section 4.6), not for all 14 policies.
- **Evidence:** https://arxiv.org/html/2609.28870 section 4.6: "We evaluate a six-algorithm subset at four cache capacities in Figure 11". "At 24 GiB, LRU does not lead on any trace; on Qwen To-B, for example, S3-FIFO and ARC reach 0.491 versus LRU's 0.403. LRU catches up only at 60–462 GiB, compared with 37 GiB on FreeInference Trace." The abstract adds: "substantial headroom to Belady's optimum remains."
- **Proposed replacement:** "found least-recently-used within 0.4 points of the best online policy on every trace at 1~TiB of capacity. At 24~GiB, the smallest capacity tested, it led on no trace (0.403 against 0.491 hit ratio in one case), and on some traces it caught up only at 60 to 462~GiB"
- **Severity:** wrong

## Unsupported

### U1. vAttention decode gain is credited to the wrong cause
- **Line 309 to 313:** "vAttention removes that cost. ... Its gain over vLLM's paged kernel grows with batch size, from 1.05 times at batch 4 to 1.58 times at batch 32 for Llama-3-8B."
- **Table line 456:** "up to 1.99$\times$ decode throughput"
- **Problem:** The numbers are right, but the paper gives them for the FlashAttention-2 kernel with and without paging alike. The gain over vLLM comes from vLLM's slower decode kernel, not from removing paging. The paper says vAttention does not beat a good paged kernel in decode. Its own headline is 1.23 times end-to-end throughput, and its paging cost evidence is in prefill (paged kernels up to 37% and 42% slower).
- **Evidence:** https://arxiv.org/html/2405.04437 section 7.2: "FA2_Paged and FA2_vAttention outperform vLLM by up to 1.99×, 1.58× and 1.53×". "relative gains of FA2_vAttention and FA2_Paged increase over vLLM with the batch size". "vAttention is only as good as the state-of-the-art PagedAttention for decode throughput, as compared to prefills where it outperforms PagedAttention."
- **Proposed replacement (prose):** "In decode it only matches the best paged kernel; the paper's gains are in prefill, where paged kernels were up to 37 to 42% slower, and in end-to-end throughput, up to 1.23 times over paged FlashAttention-2 and FlashInfer kernels. Its 1.05 to 1.58 times decode gain over vLLM for Llama-3-8B (batch 4 to 32) is shared by the paged FlashAttention-2 kernel and reflects vLLM's slower kernel."
- **Proposed replacement (table headline):** "up to 1.23$\times$ throughput over paged kernels"
- **Severity:** unsupported

### U2. Production-trace paper is cited for the opposite of its conclusion
- **Line 417 to 421:** "Production traces show why that works: ... and a workload-aware policy improved the hit rate by only 1.5 to 3.9 points"
- **Problem:** The paper argues that LRU is suboptimal. The 1.5 to 3.9 figure is the gain over the best baseline (not LRU as such), is given in percent, and comes with a much larger latency gain that the sentence omits. "Only" is the review's word.
- **Evidence:** https://arxiv.org/html/2506.02634: "Existing workload-agnostic policies like LRU may miss the workload features we analyzed in §3, and we argue that they are suboptimal." "our policy WA achieves 8.1–23.9 % higher hit rate compared to other baselines, and it has a 1.5–3.9 % higher hit rate compared to the best of other baselines." "WA achieves 28.3–41.9% QTTFT reduction".
- **Proposed replacement:** "Production traces show reuse is recent: in one provider's traces, 80\% of reuse happens within ten minutes, or within ten seconds for API traffic. The authors still argue that least-recently-used order is suboptimal. Their workload-aware policy raised the hit rate by 1.5 to 3.9\% over the best baseline and cut queued TTFT by 28.3 to 41.9\%"
- **Severity:** unsupported

### U3. Summary pattern 1 is contradicted by the section itself
- **Line 487 to 490:** "the methods that engines adopted keep the output exact ... The methods that change the output, token eviction and aggressive quantization, remain research code"
- **Problem:** Three counterexamples are in this section or its ledger. (a) Table row StreamingLLM lists MLX as engine support, and that is token eviction. (b) Lines 393 to 394 say vLLM and SGLang ship 8-bit floating point caches and MLX ships group-wise integers; all are lossy. (c) Ledger R03:L127 records vllm-metal shipping TurboQuant with 3-bit values by default, and R03:L120 records experimental 4-bit NVFP4 in SGLang. Also, most exact-output rows (vAttention, Prompt Cache, CachedAttention, Marconi, CacheGen) are marked research, so "exact" does not predict adoption.
- **Evidence:** table line 468 ("MLX"); main.tex lines 393 to 394; ledger R03:L127 "vllm-metal ships TurboQuant KV (default K q8_0, V q3_0)"; R03:L120 "experimental nvfp4/fp4_mx"; R03:L124 "RotatingKVCache(max_size, keep) for window+sink".
- **Proposed replacement:** "First, most of what engines adopted keeps the output exact: paged memory, prefix reuse, offload, and simple eviction order. The exceptions are simple: fixed-window eviction in MLX and low-bit caches in vLLM, SGLang and MLX. The published score-based eviction and 2 to 3 bit quantization methods remain research code, and when measured inside an engine their gains shrink~\cite{gao2025rethinking}."
- **Severity:** unsupported

### U4. LMCache 15 times: baseline and workload pairing not in the paper
- **Line 405 to 407:** "reports up to 15 times the throughput of vLLM's built-in prefix cache on multi-round question answering"
- **Table line 477:** "up to 15$\times$ throughput"
- **Problem:** The 15 times figure appears only in the abstract and introduction, for LMCache combined with vLLM across several workloads, against open-source engines and commercial APIs together. The evaluation section's largest stated figure is 14 times over the strongest baseline at equal TTFT. The paper does not tie 15 times to vLLM's built-in prefix cache on multi-round question answering.
- **Evidence:** https://arxiv.org/html/2510.09665 abstract: "combining LMCache with vLLM achieves up to 15× improvement in throughput across workloads such as multi-round question answering and document analysis." Section 8.2: "LMCache achieves 2.3–14× higher query processing rate (i.e., throughput), at the same TTFT, than the strongest baseline across five evaluated models."
- **Proposed replacement:** "reports up to 15 times higher throughput when combined with vLLM, on workloads such as multi-round question answering and document analysis (2.3 to 14 times over the strongest baseline at equal TTFT in its single-node tests)"
- **Severity:** unsupported

### U5. 99% accuracy is for the system-prompt attack, not for another user's prompt
- **Line 431 to 433:** "An attacker who measures TTFT can detect cache hits with 99\% accuracy and recover another user's prompt token by token"
- **Problem:** The 99% per-token hit detection and the token-by-token search are reported for stealing a shared system prompt (89.0% recovery accuracy). The attack on a neighbouring user's request reports 81.4% in one trial and 95.4% after five.
- **Evidence:** https://arxiv.org/html/2409.20002: "For the prompt stealing attack, our evaluation indicates that the accuracy of detecting per-token cache hits or misses in the KV cache is 99% ... we recovered the system prompt token by token ... average recovery accuracy of 89.0%". "For the peeping neighbor attack, our measurements show an 81.4% accuracy in distinguishing hits from misses ... in a single trial. This accuracy improved to 95.4% ... after 5 trials".
- **Proposed replacement:** "An attacker who measures TTFT can detect per-token cache hits with 99\% accuracy and recover a shared system prompt token by token with 89\% accuracy; against a neighbouring user's request the hit detection is 81\% in one trial and 95\% after five"
- **Severity:** unsupported

## Minor

| # | Line | Quoted text | Issue | Evidence | Proposed replacement |
|---|---|---|---|---|---|
| M1 | 306 to 307 | "20 to 26\% slower than a contiguous kernel" | The comparison is with FasterTransformer's kernel. | 2309.06180: "20–26% higher attention kernel latency, compared to the highly-optimized FasterTransformer implementation" | "20 to 26\% slower than FasterTransformer's kernel" |
| M2 | 313 | "It is specific to NVIDIA GPUs." | The paper does not say this. It is a fair inference from the use of CUDA virtual memory calls and modified NVIDIA drivers, but the paper calls itself "portable" (across kernels). | 2405.04437: "the CUDA VMM APIs are implemented in the closed-source NVIDIA drivers" | "It depends on CUDA virtual memory calls and NVIDIA drivers." |
| M3 | 318 to 320, 458 | "about 95\% of full-cache task performance at more than twice the speed" | Correct, but the full-cache baseline is Nano-vLLM, not vLLM. | 2603.08743: "the performance of Zipage reaches around 95% of that of Full KV (Nano-vLLM)" | add "against a Nano-vLLM baseline" |
| M4 | 370 to 372 | "H2O ran prefill at 0.58 times and, with two GPUs, decode at 0.69 times ... the gain of StreamingLLM vanished above batch 4" | Numbers correct (Table 3, LLaMA-7B). Omitted: with one GPU, H2O and StreamingLLM decode was 1.34 times faster, and the paper says eviction methods keep their gain at long cache and large batch size. The StreamingLLM statement holds at KV length 1024 and is about the Hugging Face speedup not carrying over to paged and fused kernels. | 2503.24000: Table 3 decode row TP 1: "1.34× / 1.34×". "When the batch size exceeds 4 and the sequence length reaches 1024, the relative speedup on TRL does not show a significant advantage when measured against PagedAttention and FlashAttention." "For heavy settings with long KV length and high batch size, sparsity-based methods can maintain their throughput advantages" | "H2O ran prefill at 0.58 times the baseline speed; its decode was 1.34 times faster on one GPU but 0.69 times on two; StreamingLLM's speedup at a 1024-token cache was no longer significant above batch 4" |
| M5 | 395 to 396 | "ran 3 to 8\% faster per token ... for one model" | Matches the abstract, but the paper's Table 8 shows 0.9% at a 1024-token prefix for that model. A second model was 0.7 to 2.6% faster up to 1K. | 2605.05699 Table 8: Gemma-3 1B "−8.2%", "−0.9%", "−6.3%", "−3.2%" | "ran up to 8\% faster per token (0.9 to 8.2\% across prefix lengths) for one model" |
| M6 | 420 | "1.5 to 3.9 points" | Paper writes percent, not points. See U2. | 2506.02634: "1.5–3.9 % higher hit rate" | "1.5 to 3.9\%" |
| M7 | 464 | "4 A100; hybrid model" with "up to 34.4$\times$ token hit rate" | The hit-rate result uses a 7B hybrid model on an 8 A100 instance; 4 A100 is the Jamba TTFT test. The 34.4 times is against the authors' own vLLM extension on SWEBench. | 2411.19379: "serve it ... on four A100-40GB GPUs"; "p4d.24xlarge AWS instance with eight A100-40GB GPUs"; "4.5×, 7.3×, and 34.4× for LMSys, ShareGPT, and SWEBench" | Evaluated under: "8 A100 node; hybrid models"; headline: "up to 34.4$\times$ token hit rate over extended vLLM" |
| M8 | 468 | "22.2$\times$ over sliding window" | Baseline is sliding window with recomputation. A plain sliding window is as fast as StreamingLLM. | 2309.17453: "outperforms the sliding window recomputation baseline by up to 22.2× speedup" | "22.2$\times$ over sliding window with recomputation" |
| M9 | 468 | Engine support "MLX" | Evidence is ledger R03:L124: mlx-lm has `RotatingKVCache(max_size, keep)`, described as window plus sink. No row shows a named StreamingLLM port. | R03:L124 | "MLX (rotating cache with kept prefix)" or a table note |
| M10 | 471 | Engine support "unknown" (ThinKV) | The paper implements ThinKV in a modified vLLM, the same situation as rows marked "research" (CacheSolidarity, Marconi). The caption does not define "research" or "unknown". | 2510.01290 appendix: "All methods have been implemented in vLLM for a fair comparison" | Define both terms in the caption, for example "research: authors' code or fork only; unknown: no public code found". |
| M11 | 462 | Engine support "research" (CacheBlend) | The paper says its code is released in LMCache, which row 477 lists as supported in SGLang and vLLM. The ledger has no row for this, so the entry follows the note, but a reader may see a conflict. | 2405.16444 abstract: "The code is available at https://github.com/LMCache/LMCache." | "research (code in LMCache)" |
| M12 | 481 | "1 A100 or 4 H100; 10 to 40 requests/s" | The 70B model uses 2 of the server's 4 H100. The main tests run at 10 requests per second; 40 appears in a motivating figure. The swept range is only in a figure (see Not verified). | 2603.10726: "a server with 4 H100 GPUs ... we configure it with tensor parallelism TP = 2"; "at a rate of 10 requests per second (RPS = 10)" | "1 A100 or 2 H100; 10 requests/s, with a rate sweep" |
| M13 | 491 to 493 | "many results come from a single request or from the authors' own stack, so they show that fewer bytes are stored but not that a decode step in a batched engine gets shorter" | Supported for the eviction and quantization groups only (7 of 10 rows: H2O, Scissorhands, StreamingLLM, SnapKV, KVzap, KIVI, KVQuant are single request, own stack or untimed). The other single-request rows (Prompt Cache, CacheGen) measure TTFT, not stored bytes. H2O, SnapKV and KIVI did measure batched throughput, outside an engine. | table rows 459, 466 to 476 | "Second, many eviction and quantization results come from a single request or from the authors' own stack, so they do not show that a decode step in a batched engine gets shorter." |
| M14 | 451 to 483, refs.bib 894 | table preamble `{@{}l l X X l@{}}`; bib title `H\$\_2\$O` | (a) Plain `X` columns are justified; in two narrow columns at `\footnotesize` this gives underfull boxes and wide word gaps. (b) The bib title for H2O escapes the dollar signs, so it prints "H$_2$O" literally. (c) Prose and table write "H2O" with no subscript. No LaTeX is installed here, so the table was not compiled. | source | (a) `>{\raggedright\arraybackslash}X` for both X columns. (b) `{H$_2$O: Heavy-Hitter Oracle ...}`. (c) `H$_2$O`. |

No em dashes were found in the section.

## Claims checked and found correct

154 claims checked: 73 in prose and 81 table cells (27 rows, three checked cells each). 127 found correct, 27 covered by the findings above (some findings cover a prose sentence and a table cell).

"Did not do" claims that were verified:
- Zipage "only for offline inference with no TTFT measurement": correct. Paper: "all evaluations are conducted in the form of offline inference. Therefore, we do not report the Time to First Token (TTFT) metric".
- Scissorhands "reports memory and accuracy only": correct. The evaluation has accuracy and compression ratio only; throughput appears only as motivation.
- KVzap "wall-clock speedup and memory savings were not explored" and "would need paged kernels": correct, quoted from its Discussion. The table's "accuracy only; no timing" is right; the paper gives a FLOP estimate, not a timing.
- KVQuant "timing is for kernels only": correct (batch 1 kernel benchmark on one A6000).
- KIVI "throughput comes from the authors' own stack": correct (Hugging Face Transformers).
- Prompt Cache "time per later token is unchanged": correct (32 ms per token for both).
- "These papers study hit and miss timing only" (line 442): correct for all four. The attack paper uses eviction only to reset state; it also covers semantic caches, which is still hit and miss timing.
- H2O "was compared with offloading systems": correct.

MLSys 2025 study numbers: 0.58 prefill (TP 1 and TP 2) and 0.69 decode at TP 2 are correct. The batch 4 statement needs its condition (M4). The 1.55 to 1.76 statement is wrong as worded (W1).

## Not verified

- CacheSolidarity request-rate range "10 to 40 requests/s": the sweep is in Figure 9 only; the text gives 10 as the default and shows 40 in a motivating figure.
- MLSys 2025 Table 3 conditions (batch size and cache length behind 0.58 and 0.69): not given in the table or nearby text of the HTML.
- "14 policies" all within 0.4 points at 1 TiB on the two main traces: the 0.4 statement in the text is for the six-policy subset; the main-trace result is in figures.
- KVzap hardware: the paper states none, which matches the table.
- SafeKV request rates: none found in the text.
- "its transfer path is in vLLM" (Mooncake, line 410): rests on one ledger row, a third-party advisory title (R01:L73). The Mooncake paper itself does not say this. I did not check the vLLM source.
- Engine support column in general: checked against the notes and ledger rows only, not against the live repositories. All 27 entries agree with the notes; M9 to M11 mark where the evidence is thin.
- Table rendering: no LaTeX toolchain is installed on this machine, so overfull or underfull boxes were not measured.
- Workload-aware policy "1.5 to 3.9%": the paper does not say whether this is relative or in percentage points.
