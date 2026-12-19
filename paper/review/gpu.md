# Fact-check: Section "GPU Underutilization" (main.tex lines 707 to 875)

Checked against the papers, not the notes. 28 arXiv papers were fetched as HTML (`https://arxiv.org/html/<eprint>`). Orca was read from the open USENIX PDF (`https://www.usenix.org/system/files/osdi22-yu.pdf`). Aegaeon was read from an open author copy (`https://ennanzhai.github.io/pub/sosp25-aegaeon.pdf`); the ACM page returned 403. Engine-support entries were checked against the ledger rows the notes cite, and one ledger source (the SGLang PD-Multiplexing blog) was re-fetched.

Severity: `wrong` (contradicted by the paper), `unsupported` (evidence does not carry the claim, or it is overstated), `minor` (imprecise, missing qualifier, or consistency).

Totals: 2 wrong, 5 unsupported, 17 minor.

---

## Wrong

### W1. Sarathi-Serve "2.6 to 5.6 times" is not a range, and 5.6 is not stated against vLLM
- Lines 745 to 747: "it sustains 2.6 to 5.6 times the load of vLLM under a tail-latency target"
- Line 838 (table): "2.6 to 5.6$\times$ capacity"
- What is wrong: 2.6 and 5.6 are two separate "up to" maxima for two different models. They are not the low and high end of a range. The paper reports gains over vLLM well below 2.6 (1.48 and 1.65 under the relaxed target). The 5.6 figure is given with no named baseline; the body's Falcon-180B numbers against vLLM are 4.3 and 3.6.
- Evidence (https://arxiv.org/html/2403.02310):
  - Abstract: "For Mistral-7B on single A100 GPUs, we achieve 2.6× higher serving capacity and up to 3.7× higher serving capacity for the Yi-34B model on two A100 GPUs as compared to vLLM. When used with pipeline parallelism on Falcon-180B, Sarathi-Serve provides up to 5.6× gain in the end-to-end serving capacity."
  - Sec. 5.2: "resulting in 1.65× higher capacity compared to vLLM (1s, Yi-34B)".
  - Sec. 5.3: "resulting in a 1.48× increase in capacity under relaxed SLOs and 3.6× increase in capacity under strict SLOs"; Fig. 13: "increases Falcon-180B's serving capacity by 4.3× and 3.6× over vLLM's TP-only and hybrid-parallel configurations under strict SLOs."
- Proposed replacement (prose): "and it sustains up to 2.6 times the load of vLLM for a 7B model on one GPU, and up to 5.6 times for a 180B model split across eight GPUs, under a P99 target on the time between tokens~\cite{agrawal2024taming}."
- Proposed replacement (table): "up to 2.6$\times$ (1 GPU) and 5.6$\times$ (8 GPUs) capacity".

### W2. MuxServe row pairs the 19-model result with the 16-model workload
- Line 856: "MuxServe ... & 32 A100; 16 models & up to 1.8$\times$ throughput"
- What is wrong: the 1.8 figure comes from the synthetic workload with 19 models (Table 1: 12 + 4 + 2 + 1). On the 16-model real trace the paper reports at most 1.38 and 1.46.
- Evidence (https://arxiv.org/html/2404.02015): Sec. 4.2 (synthetic): "The throughput of MuxServe outperforms two baselines in all scenarios, achieving up to 1.8× improvement." Sec. 4.3: "In this real workload trace, we serve 16 LLMs with 32 GPUs ... MuxServe achieves up to 1.38× and 1.46× higher throughput compared with spatial partitioning and temporal multiplexing".
- Proposed replacement: "32 A100; 19 models (synthetic rates), 16 (real trace) & up to 1.8$\times$ throughput (synthetic); 1.38$\times$ (real trace)". Shorter option: change "16 models" to "19 models".

---

## Unsupported or overstated

### U1. Orca engine support "all engines"
- Line 833: "Orca ... & all engines"
- What is wrong: no ledger row backs this. The note says only "merged in vLLM" and cites Sarathi-Serve, which names three systems. "All engines" is a universal claim with no evidence in the sources.
- Evidence (https://arxiv.org/html/2403.02310, Sec. 2.5, as quoted in the note): Orca's batching "is being used in many LLM inference serving systems today e.g., vLLM, TensorRT-LLM, and LightLLM". The only SGLang evidence is indirect (ledger R09:L2, the SGLang v0.4 batch scheduler post).
- Proposed replacement: "vLLM, SGLang, others" or, to stay inside the direct evidence, "vLLM, TensorRT-LLM".

### U2. "MuxWise is merged in SGLang" and table entry "SGLang"
- Lines 796 to 797: "MuxWise is merged in SGLang."
- Line 852: "MuxWise ... & SGLang"
- What is wrong: the ledger shows that SGLang carries a PD multiplexing mode on green contexts, written by the MuxWise authors. It does not show that MuxWise (estimator, dispatcher, engine) is merged. The blog behind ledger row R09:L18 calls it a proof of concept with integration still on a roadmap. The MuxWise paper itself (v3, February 2026) says the system is not yet released. The mode is opt-in and needs overlap scheduling and chunked prefill turned off (R09:L19), and the tracking issue still had open items (R09:L125).
- Evidence:
  - https://www.lmsys.org/blog/2025-09-28-pdmux/ : "This post highlights our initial efforts to support a new serving paradigm, PD-Multiplexing, in SGLang." and "We have a proof-of-concept implementation of PD-Multiplexing, and the roadmap for full integration into SGLang is underway."
  - https://arxiv.org/html/2504.14489 (conclusion): "We plan to open-source MuxWise after publication."
  - Ledger R09:L19: "PDMux requires --disable-overlap-schedule and chunked prefill off."
- Proposed replacement (prose): "SGLang carries the core mechanism as an opt-in mode, PD multiplexing, which cannot be combined with its one-batch-ahead scheduler or with chunked prefill."
- Proposed replacement (table): "partly in SGLang (opt-in)".

### U3. Prism engine support "vLLM, SGLang"
- Line 857: "Prism ... & vLLM, SGLang"
- What is wrong: the table gives Prism the same entry as chunked prefill, which is in the engines' own code. The evidence (R09:L41) is for kvcached, a separate project that hooks into the engines, and kvcached is only Prism's memory layer. Prism's placement and request arbitration are not shown in any engine. The paper says Prism was built on SGLang. The prose at lines 807 to 809 ("through a layer that is now usable with vLLM and SGLang") is accurate; the table is not.
- Evidence: https://arxiv.org/html/2505.04021 : "We implemented Prism on top of SGLang" and "Prism's balloon driver, referred to as kvcached, has been open-sourced". Ledger R09:L41: "Open-source elastic KV cache for shared GPUs integrated with vLLM v0.30 and SGLang v0.5.20 (Oct 2026 release v0.1.6)".
- Proposed replacement: "add-on (kvcached) for vLLM, SGLang".

### U4. "This topic is the most mature of the three"
- Line 867 (and abstract lines 33 to 34).
- What is wrong: no criterion is given, and the paper's own tables do not support a ranking. Counting rows with an engine named in the last column: KV cache 5 of 27, speculative decoding 10 of 31, GPU underutilization 8 of 29 (6 of 29 after U1 to U3 are fixed). By that count speculative decoding has more adopted methods. The KV summary (lines 486 to 488) also says engines adopted paged memory, prefix reuse, offload and eviction order. What the evidence does support is narrower: the three founding mechanisms of this topic are in vLLM and SGLang, and two of them are on by default (ledger R04:L216, R09:L2, R09:L5).
- Proposed replacement: "This is the topic whose founding mechanisms are most fully in the engines." Then keep the next sentence. Apply the same wording in the abstract.

### U5. "Methods are rarely compared against a well-tuned chunked prefill"
- Lines 871 to 872.
- What is wrong: "rarely" is too strong for the papers in this section. Several do compare against a tuned chunked prefill: MuxWise tunes the token budget per workload, SLOWeave includes a tuned baseline, SLOs-Serve and ConServe compare against Sarathi-Serve style baselines. The claim does hold for some: DuetServe uses a fixed 8192 budget (R09:L117), DistServe's vLLM baseline has no chunked prefill, and a forum test found a split setup only won against an untuned chunk (R09:L76).
- Evidence: https://arxiv.org/html/2504.14489 Sec. 4.1 (quoted in R09:L118): "We follow SARATHI-Serve's methodology to calculate the token budget for each workload prior to experiments. It is offline tuned under specific TBT targets for each model." https://arxiv.org/html/2609.07883 lists "Sarathi-style tuned chunking" among its baselines (note) and reports against "Fixed-1024". Ledger R09:L76: "Tuned replicas were never beaten."
- Proposed replacement: "Some methods are compared only against chunked prefill with an untuned chunk size, or against none (DistServe, DuetServe), and where the chunk size was tuned the gap narrows."

---

## Minor

### M1. Orca row left empty although the paper is open access
- Line 833: "Orca ... & not available to us & step-level batching"
- What is wrong: the paper is free at USENIX, so both cells can be filled. "step-level batching" is a mechanism, not a result.
- Evidence (https://www.usenix.org/system/files/osdi22-yu.pdf): "We run our evaluation on Azure ND96asr A100 v4 VMs, each equipped with 8 NVIDIA 40-GB A100 GPUs ... We use at most four VMs". Abstract: "36.9× throughput improvement at the same level of latency" against FasterTransformer on a GPT-3 175B model. Models are 13B to 341B (Table 1).
- Proposed replacement: "up to 32 A100 (4 VMs); GPT-3 style models, 13B to 341B & 36.9$\times$ throughput at equal latency over request-level batching".
- The prose at lines 718 to 721 matches the Orca abstract and is correct.

### M2. Aegaeon "Evaluated under" left empty although an open copy exists
- Line 860: "Aegaeon ... & not available to us"
- Evidence (https://ennanzhai.github.io/pub/sosp25-aegaeon.pdf, Sec. 7.1): "Our testbed consists of two nodes with 16 GPUs in total, where each node is equipped with eight NVIDIA H800 80GB GPUs". Baselines are ServerlessLLM and MuxServe. The result cell (1.5 to 9$\times$ goodput) is correct: "sustains 2–2.5× higher request arrival rates or 1.5–9× more goodput".
- Proposed replacement: "16 H800 on 2 nodes; many models at low rates".

### M3. Aegaeon production figure: qualifiers are close but loose
- Lines 817 to 820: "reports that a production pool shrank from 1,192 GPUs to 213. That figure is the vendor's own and is measured against one model per GPU."
- The numbers are correct. Three points:
  - The paper calls it a beta deployment, not general production: "Aegaeon has been beta deployed in Alibaba Cloud Model Studio for over three months".
  - "One model per GPU" understates the baseline. The 47 models were served by 1,192 GPUs, about 25 GPUs per model, on dedicated instances kept with spare capacity. The paper: "These models were originally served by a total of 1,192 H20 GPUs" and "our production deployment typically utilizes redundant resources that exceed the minimum requirements".
  - The pool serves only rarely used models: "The arrival rates vary from 0.01 to 1.13, averaging 0.037."
- Proposed replacement: "and reports that in a beta deployment the GPUs serving 47 rarely used models fell from 1,192 to 213~\cite{xiang2025aegaeon}. That figure is the vendor's own, and the baseline is dedicated GPUs for each model."

### M4. Hopper crossover is an extrapolation
- Lines 728 to 729: "Dense decode stays limited by memory bandwidth only up to a batch size of 25 to 49"; line 834: "bandwidth-bound up to batch 25 to 49".
- The numbers are correct, but they are extrapolated from a sweep that stops at batch 8, with one check at batch 32.
- Evidence (https://arxiv.org/html/2609.12923, Sec. 5.9 and 5.10): "Within the swept range (B≤8), no decode dense-GEMM crosses for any model ... Linear extrapolation puts B∗ at ∼31, ∼25, ∼49, ∼45". "The crossover batches in §5.9 are linear extrapolations beyond the swept B≤8 range".
- Proposed replacement: "By the study's extrapolation, dense decode stays limited by memory bandwidth up to a batch size of 25 to 49".
- The other Hopper claims are correct: 64-row fragments ("fixed 64-row matrix fragments"), fill at most batch size over 64 ("caps every decode cell at ηM=B/64 regardless of tile choice"), and rows from speculative decoding ("Rows can only come from speculative, tree, or multi-token decoding").

### M5. "The engines serve requests first come, first served"
- Line 761.
- True of the defaults only. Both engines have other policies (ledger R09:L37 for vLLM priority, R09:L83 for SGLang priority, R03:L45 for SGLang's prefix-aware LPM and DFS-Weight orders).
- Proposed replacement: "By default the engines serve requests first come, first served".

### M6. "Of these, only priority scheduling has reached the engines"
- Lines 778 to 779.
- No ledger row contradicts it for vLLM or SGLang: none of the seven methods in the subsection is shown merged. But the sentence is loose in two ways. Priority scheduling is not one "of these" seven methods. And the vLLM version has a known gap: a waiting high-priority request could not displace a running one at `max_num_seqs`, with the fix still an open PR (R09:L38).
- Near counterexamples worth a clause: NVIDIA Dynamo ships request migration by token replay (R06:L80), which is the Llumnix use case one layer above the engine. SGLang and vLLM have open RFCs for the Continuum idea (R03:L164, R01:L251). SGLang ships prefix-aware queue orders (R03:L45).
- Proposed replacement: "None of these methods is in vLLM or SGLang. What the engines do have is plain priority scheduling with preemption."

### M7. DistServe 7.4 is an "up to", and "Its authors" has no clear owner
- Lines 785 to 789 and line 850.
- Evidence (https://arxiv.org/html/2401.09670): "DistServe can serve up to 7.4× more requests or 12.6× tighter SLO". The limits quoted at lines 787 to 789 are DistServe's (Sec. 7): "the design space for DistServe is significantly limited" and "chunked-prefill with piggyback [9, 3] may be preferred". Both quotes are accurate. "Its authors" follows a sentence about vLLM and SGLang and a citation of two papers, so the owner is unclear.
- Proposed replacement: "DistServe serves up to 7.4 times more requests ..." and "DistServe's authors note the limit:". Table: "up to 7.4$\times$ more requests".

### M8. Splitwise engine support describes the idea, not the system
- Line 849: "Splitwise ... & vLLM, SGLang"
- The ledger rows (R05:L31, R05:L47, R04:L65, R09:L76) show that both engines can split prefill and decode across instances. They do not show Splitwise's cluster scheduler, mixed pool or hardware choice in an engine. R04:L65 is an open PR, so the SGLang evidence is indirect; the MuxWise paper's "SGLang-PD" baseline is the better source.
- Proposed replacement: keep "vLLM, SGLang" and add to the caption: "For Splitwise and DistServe the entry means the engines can run prefill and decode on separate instances."

### M9. Llumnix headline
- Line 845: "tail latency 10$\times$ lower"
- Evidence (https://arxiv.org/html/2406.03243): abstract "improves tail latencies by an order of magnitude"; Sec. 1: "improves P99 first-token latency by up to 15× and P99 per-token generation latency by up to 2×".
- Proposed replacement: "P99 first-token latency up to 15$\times$ lower".
- The prose claim of 20 to 30 ms downtime is correct ("roughly 20-30 ms").

### M10. ConServe headline
- Line 847: "2.2$\times$ throughput"
- Evidence (https://arxiv.org/html/2410.01228): "reduces P99 latency by an average of 2.9×, while improving the offline throughput by an average of 2.2×".
- Proposed replacement: "2.2$\times$ offline throughput on average".

### M11. Sarathi-Serve hardware
- Line 838: "1 to 8 A100"
- One of the four setups uses A40: "LLaMA2-70B on 8 A40 GPUs".
- Proposed replacement: "1 to 8 A100, or 8 A40".

### M12. $\lambda$Scale hardware
- Line 861: "24 H800 on 12 nodes"
- Evidence (https://arxiv.org/html/2502.09922, Table 1): Testbed1 is 12 nodes with 1 H800 each; Testbed2 is 6 nodes with 4 H800 each. No setup has 24 GPUs on 12 nodes.
- Proposed replacement: "12 to 24 H800 on 6 to 12 nodes".

### M13. Learning to Rank row
- Line 844: "1 to 8 A100; 64 requests/s & P90 latency 2.8$\times$ lower"
- The paper ties 64 requests/s to a different number: "Under the rate of 64 requests/second, our proposed method improve the mean latency by up to 6.9× compared with FCFS". I could not find the rate at which the 2.8 figure was measured.
- Proposed replacement: "1 to 8 A100; request-rate sweep".
- Line 765: the predictor ranks requests by relative length and does not predict a length. Suggest "ranking requests by which will finish sooner".

### M14. "fixes for the GPU waiting on the CPU"
- Lines 869 to 871.
- Both engine facts are supported: vLLM async scheduling is the default (R09:L5, merged 2025-12-29) and SGLang runs its scheduler one batch ahead by default (R09:L2). Two caveats. vLLM switches it off for some features, "including pipeline parallelism and speculative decoding" (R09:L5), and SGLang's is off under PD multiplexing and two speculative decoding modes (R09:L19, R05:L97). And "fixes" is strong: the CPU study in this section ran with async scheduling on and still measured large slowdowns (note; https://arxiv.org/html/2603.22774).
- Proposed replacement: "as are measures against the GPU waiting on the CPU: by default, vLLM schedules the next step asynchronously and SGLang runs its scheduler one batch ahead."

### M15. "the studies ... are recent and cover one GPU model"
- Lines 873 to 875.
- Supported if it means the Hopper study alone ("Single H100 NVL, BF16, TP=1"). The plural is loose: Feather ran on an RTX 6000 Ada and the CPU study on H100, H200 and RTX Pro 6000, but neither looks inside a step at small batch size.
- Proposed replacement: "the one study of what happens inside a decode step at small batch size is recent and covers one GPU model."
- The middle open-problem statement ("need many GPUs or several instances") is supported: DistServe (32 GPUs and its own Sec. 7), Llumnix and TaiChi ("Due to single-node limitations, our experiments focus on multiple instances"), Splitwise, $\lambda$Scale.

### M16. Metric names are not consistent
- "token-gap target" appears only in the table (lines 838, 852). It is never defined, and the prose calls the same Sarathi-Serve target a "tail-latency target" (line 746). The Metrics subsection (lines 221 to 232) defines TTFT, TPOT, throughput and goodput only.
- "capacity" (lines 838, 846) is undefined. In both papers it means the highest request rate that meets the target, which is the paper's own definition of goodput.
- MuxWise "peak throughput" (lines 797, 852) is what the MuxWise paper calls goodput ("an average 2.20× goodput improvement").
- Throughput is defined as output tokens per second (line 226), but several rows report requests per second (FastServe, DistServe "more requests", semi-PD "more requests").
- Proposed fix: define one term for the time between two tokens of a request and use it in both places, for example "P99 target on the time between tokens". Use "goodput" for Sarathi-Serve, SLOs-Serve and MuxWise, or add "capacity" to the Metrics subsection.

### M17. Table and LaTeX
- No structural errors: 29 rows, each with 5 cells and a closing `\\`; `booktabs` and `tabularx` are loaded; all math is closed. I could not compile (no LaTeX on this machine), so overfull boxes and page fit of the `[p]` float are unchecked.
- Caption (line 827): "n/a marks measurement studies". Elastic KV (line 841) is marked n/a but is a mechanism plus a negative result. Either say "n/a marks studies with nothing to merge" or mark the row "research".
- The intro (lines 712 to 714) names five groups; the table's Group column has six labels (Loading is separate from Sharing). Either merge the label into "Sharing" or say six.
- The Metrics subsection (lines 229 to 232) promises that the tables state "batch size or request rate, context length, and baseline". This table has no baseline column, and most rows give no batch size or context length.
- Row order differs from prose order in Scheduling (VTC before Learning to Rank). Not an error.
- DuetServe (line 853): "Azure traces" omits the third trace, Mooncake Conversation. Optional.
- No em dashes found in the section.

---

## Checked and found correct

137 claims checked: 50 prose claims and 87 table cells (29 rows, three cells each). 107 are correct as written. 30 are covered by the 24 findings above.

Correct without comment (paper text confirmed):
- Feather: 2 to 10 times throughput, RTX 6000 Ada, smaller same-prefix batch beats larger mixed batch.
- CPU study: TTFT 1.47 to 7.11 times lower, 4 and 8 GPUs, 2 to 16 requests/s, "without requiring additional GPUs".
- Sarathi: mechanism, 1.33 times end-to-end throughput on A6000.
- POD-Attention: up to 59% faster attention, 1 to 2 A100, 4K to 32K context.
- SLOWeave: mechanism; 67.1 against 52.7 requests/s (A100, 8B model, against a fixed 1024 chunk).
- Elastic KV: about 1% median TTFT ("Mode B's median TTFT is about 1% lower than mode A's"), most KV with the small chunk, 1 A100, 40 background requests.
- FastServe: per-token preemption, MLFQ, host-memory offload, up to 31.4 times, 1 to 16 A100.
- VTC: fairness by tokens, work-conserving against rate limits, A10G, 27 clients, bounded gap.
- SLOs-Serve: dynamic programming, 4 A100, 6 scenarios, 2.2 times (geometric mean).
- Continuum: TTL pinning during tool calls, "over 8x" job completion.
- Splitwise: 1.4 times throughput at 20% lower cost.
- NanoFlow: mechanism, 8 A100, 1.91 times.
- MuxWise: 2.20 times average under a P99 target; the limit quote ("has no opportunity to outperform baselines such as chunked-prefill").
- DuetServe, semi-PD: SM split on one GPU with shared weights and cache; 1.3 times; 1.55 to 1.72 times.
- TaiChi: "PD aggregation is optimal under tight time-to-first-token (TTFT) and relaxed time-per-output-token (TPOT), while PD disaggregation excels under strict TPOT and relaxed TTFT"; up to 77% goodput.
- Prism (prose, hardware, cost), S-LoRA, ServerlessLLM (3.6 to 8.2 times), $\lambda$Scale (mechanism, up to 5 times tail latency).
- Aegaeon: token-level switching, 1.5 to 9 times goodput, 1,192 to 213.
- Summary: founding mechanisms in the engines; vLLM async scheduling default; SGLang one batch ahead.

## Could not verify

- Compilation and layout of `tab:gpu`: no `pdflatex`, `latexmk` or `tectonic` installed, and no `main.log` present.
- Ledger rows were taken as recorded. Only one ledger source was re-fetched (the SGLang PD-Multiplexing blog). The vLLM and SGLang docs, PRs and issues behind R04:L216, R05:L31, R05:L47, R04:L65, R09:L2, R09:L5, R09:L37, R09:L38, R09:L41, R09:L83 were not re-read.
- SGLang support for chunked prefill and for the prefill-decode split rests on indirect evidence: MuxWise and DuetServe use them as baselines, and the ledger rows are about related PRs.
- The baseline for Sarathi-Serve's 5.6 figure: the paper never names it next to the number.
- The request rate behind Learning to Rank's 2.8 figure.
- Aegaeon was read from an author-hosted PDF, not the ACM version of record. The text matches the ledger's quotes.
- arXiv pages were fetched at their latest version. Where the notes used an earlier version (SLOs-Serve v1, semi-PD v1), small differences are possible; the checked numbers matched.
