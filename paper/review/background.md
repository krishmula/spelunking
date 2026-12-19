# Fact check: Background section

Scope: `paper/main.tex` lines 101 to 232 (`\section{Background}` up to `\section{Taxonomy}`).

Result: 0 `wrong`, 2 `unsupported`, 11 `minor`. Every number in the worked example matches the experiment record. Every claim attributed to a cited paper matches that paper.

Sources used:

- E00 README: `/home/ubuntu/spelunking/experiments/E00-serving-cost/README.md`
- E00 full run: `/home/ubuntu/spelunking/experiments/E00-serving-cost/runs/20261012-011313-full/` (`summary.md`, `env.json`, `part3.json`, `part2.jsonl`)
- E00 script: `/home/ubuntu/spelunking/experiments/E00-serving-cost/run_experiment.py`
- Journal: `/home/ubuntu/spelunking/experiments/JOURNAL.md`
- vLLM paper: https://arxiv.org/html/2309.06180 (v1)
- SGLang paper: https://arxiv.org/html/2312.07104
- Sarathi-Serve paper: https://arxiv.org/html/2403.02310 (v3)
- DistServe paper: https://arxiv.org/html/2401.09670 (v3)

## Findings

### F1. The table rows are derived, not measured inside the engine (`unsupported`)

- Line 159: "Table~\ref{tab:budget} shows a step budget that we measured for illustration."
- Lines 169 to 171 (caption): "Step budget of one decode step at batch 1 ... vLLM with MLX kernels"
- What is wrong: the text reads as if each row was measured inside vLLM. Only the step time and the idle time were measured in the engine. The weights matmul was timed in a separate process after the server stopped. Attention is the slope of a straight-line fit of step time against context length. Small kernels is what is left over. So the 1k "Sum" is the fit value plus idle, and its match with the measured 24.2 ms is not an independent check. The small kernels row also absorbs any slowdown of the matmuls inside the engine.
- Evidence: E00 README, "The step budget. Weights matmul from part 3, attention from the slope, small kernels = intercept minus weights matmul, idle from part 2." Same file, "Part 3 times the matmuls outside the engine, so if the engine runs them slower, 'small kernels' absorbs the difference". Same file, step 6: "After the server stops, a fresh process loads the same model and times its 253 real 4-bit matmuls at one row".
- Proposed replacement (line 159, plus one added sentence): "Table~\ref{tab:budget} shows a step budget that we built from three measurements for illustration. We measured step time and idle time inside the engine at five context lengths, took attention as the slope of a straight-line fit of step time against context length, timed the 253 weights matmuls alone outside the engine, and assigned the rest of the fit's intercept to small kernels. The small kernels row therefore also holds any extra cost of running the matmuls inside the engine."

### F2. "grows linearly" is the method's assumption, not a finding (`unsupported`)

- Lines 190 to 191: "Second, attention is small for a short prompt and grows linearly with context, here by about 1.4~ms per 1k tokens."
- What is wrong: the 1.4 ms figure is correct (1.419 in the summary, 1.42 ± 0.16 in the README). But linear growth was assumed when the fit was made. The five measured points leave residuals of up to 1.3 ms around the line, which is close to the whole 1.5 ms attention value at 1k. The table itself shows the effect: the 8k sum is 34.4 ms against 33.2 ms measured.
- Evidence: full run `summary.md`, Part 2: GPU ms per step 21.61, 24.18, 25.62, 29.71, 33.19 at 128, 1024, 2048, 4096, 8192 tokens. "Fit: GPU ms per step = 22.70 + 1.419 x (context / 1000). The slope is attention". Fit minus measured: +1.27, -0.03, -0.01, -1.20, +1.13 ms. E00 README: "slope 1.42 ± 0.16 ms per 1k context".
- Proposed replacement: "Second, attention is small for a short prompt and grows with context. A straight-line fit over five context lengths gives about 1.4~ms per 1k tokens ($\pm 0.16$), and single points lie up to 1.3~ms off the line."

### F3. TODO footnote can be resolved (`minor`)

- Line 162: "\footnote{TODO: confirm chip and memory size (the skeleton says M5).}"
- What is wrong: the footnote would print in the PDF. The record states the machine.
- Evidence: `/home/ubuntu/spelunking/README.md` line 3: "a MacBook Air M5 (8-core GPU, 16 GB, fanless)". Full run `env.json`: `"machine": "Apple M5"`, `"gpu_cores": "8"`, `"ram_bytes": 17179869184`, `"vllm": "0.31.0"`, `"vllm_metal": "0.31.0"`, `"mlx": "0.32.1"`. `/home/ubuntu/spelunking/research/R08-spec-decode-paper-gaps/constraints.md` line 24: "MacBook Air M5 (8-core GPU, 16 GB unified memory, fanless). vLLM 0.31.0 + vllm-metal, MLX 0.32.1."
- Proposed replacement (lines 161 to 162): "served by vLLM 0.31.0 with the vllm-metal backend and MLX 0.32.1 kernels on an Apple MacBook Air (M5, 8-core GPU, 16~GB unified memory, no fan)." Delete the footnote.

### F4. The bandwidth figure is the best reading, not the typical one (`minor`)

- Line 163: "Measured memory bandwidth was 133.4~GB/s"
- What is wrong: 133.4 is the best of the bandwidth test. The median was 132.2. The floor (17.0 ms) and the 96% on line 189 both use the best value. With the median they would be 17.1 ms and 97%.
- Evidence: full run `summary.md`: "Memory bandwidth tonight: 132.2 GB/s median, 133.4 best. ... Floor at the best bandwidth: 16.96 ms."
- Proposed replacement: "The best measured memory bandwidth was 133.4~GB/s (median 132.2), so Equation~\ref{eq:floor} gives a weight-read floor of 17.0~ms." On line 189: "96\% of the best measured bandwidth".

### F5. The floor statement needs its conditions stated (`minor`)

- Lines 147 to 148: "Because every weight matrix is read once per decode step, memory bandwidth sets a lower bound on step time."
- Lines 154 to 156: "No scheduling or caching technique can make a decode step faster than this floor. A technique can only move the step closer to the floor, shrink $W$, or get more output tokens from each step."
- Assessment: sound as written for scheduling and KV caching, because neither changes how many weight bytes one forward pass reads. No source is cited, and none is needed if the conditions are stated. Four conditions are missing. (a) $W$ must mean the bytes read in one step, not the model's size. Early exit, layer skipping, sparse weights and mixture-of-experts models read less than the full model. In E00, $W$ is the 253 matrices that are multiplied, with the tied embedding matrix counted once as the output head. (b) The weights must be far larger than the processor caches, which holds for any model of GB size. (c) $\beta$ is for one device. Splitting the model over several GPUs raises it. (d) The bound is tight only while the step is limited by memory. At large batch size the arithmetic dominates and the floor is far below the step time. The second sentence's list of three options also leaves out raising $\beta$.
- Evidence: `run_experiment.py` lines 303 to 307 (only `QuantizedLinear` and the tied `QuantizedEmbedding` are counted). vLLM paper, section 2: decode "often uses matrix-vector multiplication ... becomes memory-bound".
- Proposed replacement: "A dense forward pass reads every weight matrix once, so memory bandwidth sets a lower bound on step time. For $W$ bytes of weights read per step and a memory bandwidth of $\beta$ bytes per second ..." and "No scheduling or KV cache technique can make a decode step faster than this floor, because none of them changes $W$ or $\beta$. A technique can only move the step closer to the floor, read fewer weight bytes per step, or get more output tokens from each step. The floor is a tight bound only at small batch size, where reading the weights dominates the step."

### F6. The three points do not map one to one onto the three topics (`minor`)

- Line 197: "These three points correspond to the three topics of this review."
- What is wrong: point 2 (attention) maps to KV cache. Point 3 covers both speculative decoding ("more than one token per request") and GPU utilization ("a step that serves more requests"). Point 1 (the weights matmul is at 96% of bandwidth) maps to no topic. Also, the idle time that the next sentences give to the GPU topic is 0.03 ms in the example, so the example does not show it.
- Evidence: lines 188 to 200 of `main.tex`; table row "Idle 0.03 ms".
- Proposed replacement: "These points motivate the three topics of this review. ... GPU utilization techniques raise batch size and remove idle time, which is near zero in this single-request example but not under load."

### F7. Displayed 8k rows add to 34.3, the table says 34.4 (`minor`)

- Line 182: "Sum & 24.2 ms & 34.4 ms"
- What is wrong: nothing in the data. 34.4 is the rounded sum of unrounded parts (34.36). A reader who adds the displayed rows gets 17.6 + 11.6 + 5.1 + 0.03 = 34.33.
- Evidence: full run `summary.md`: "Weights 17.64, Attention 11.62, KV write + other 5.07, GPU idle 0.03, Sum 34.36 ms".
- Proposed fix: add to the caption "Sums use unrounded parts." Also say in the text that the 8k sum is 1.1 ms (3.4%) above the measured step time, which is within the fit's error.

### F8. Goodput definition drops "maximum" and "per GPU" (`minor`)

- Lines 226 to 228: "\emph{Goodput} is the request rate a system sustains while a stated share of requests meet their TTFT and TPOT targets~\cite{zhong2024distserve}."
- What is wrong: close, but DistServe defines the maximum rate, and defines it per GPU.
- Evidence: https://arxiv.org/html/2401.09670 section 1: "maximize per-GPU goodput, defined as the maximum request rate that can be served adhering to the SLO attainment goal (say, 90%) for each GPU provisioned". Abstract: "the maximum rate that can be served within both TTFT and TPOT constraints on each GPU".
- Proposed replacement: "\emph{Goodput} is the highest request rate a system sustains while a stated share of requests (for example 90\%) meet both their TTFT and TPOT targets. DistServe reports it per GPU~\cite{zhong2024distserve}."

### F9. TPOT definition and the "equals step time" sentence (`minor`)

- Lines 223 to 225: "(TPOT) is a request's decode time divided by its output tokens. TPOT equals step time unless the prefill of other requests stretched some steps."
- What is wrong: (a) the common formula divides the time after the first token by the output tokens after the first, since the first token belongs to TTFT. (b) Step time changes during a request as its context grows and as the batch changes, so TPOT equals the mean step time over the request's decode steps, not one step time. In E00 the two were measured in different parts of the run and differ by 5 to 8% with no other request present (TPOT 23.0 and 35.9 ms, step time 24.2 and 33.2 ms).
- Evidence: E00 README result tables. DistServe: "time per output token (TPOT) of each request for the decoding phase".
- Proposed replacement: "(TPOT) is the time from a request's first output token to its last, divided by the number of tokens after the first. TPOT equals the mean step time over the request's decode steps unless the prefill of other requests stretched some steps."

### F10. Throughput is not always counted in tokens (`minor`)

- Line 226: "\emph{Throughput} is output tokens per second over all requests."
- What is wrong: correct and common, but two of the papers cited in this section count requests. Sarathi-Serve uses "Capacity, defined as the maximum request load (queries-per-second) a system can sustain while meeting certain latency targets". DistServe reports requests per second.
- Evidence: https://arxiv.org/html/2403.02310 section 2.4; https://arxiv.org/html/2401.09670 section 1.
- Proposed replacement: "\emph{Throughput} is output tokens per second over all requests. Some papers report requests per second instead."

### F11. "Continuous batching" is not the name the cited sources use for Orca (`minor`)

- Lines 207 to 209: "\emph{Continuous batching} adds new requests to the batch and removes finished ones at every decode step ...~\cite{yu2022orca}."
- What is wrong: the mechanism and the credit are right. The vLLM and Sarathi-Serve papers both call Orca's mechanism iteration-level scheduling or batching. A reader who opens Orca will not find "continuous batching". Also, a newly added request joins with its prefill, not with a decode step as line 108 defines one.
- Evidence: https://arxiv.org/html/2309.06180 section 2.3: "iteration-level scheduling (Yu et al., 2022) ... After each iteration, completed requests are removed from the batch, and new ones are added." https://arxiv.org/html/2403.02310 section 2.5: "Orca introduced a fine-grained iteration-level batching mechanism where requests can dynamically enter and exit a batch after each model iteration."
- Proposed replacement: "\emph{Continuous batching}, which Orca introduced as iteration-level scheduling, adds new requests to the batch and removes finished ones after every forward pass, instead of waiting for a whole batch to finish~\cite{yu2022orca}."

### F12. Formula wording: say "head dimension", and note sharing (`minor`)

- Lines 115 to 116: "$H_{kv}$ key-value heads of dimension $d$"
- Lines 121 to 122: "a batch of $B$ requests with $n_i$ tokens each holds $M_{\text{token}} \sum_{i=1}^{B} n_i$ bytes"
- What is wrong: the formula is correct. It agrees with the vLLM paper's count and gives 147,456 bytes per token for Qwen3-4B (36 layers, 8 heads, 128 per head, 2 bytes). "of dimension $d$" should say that $d$ is the size of one head, not the hidden size. The batch total is an upper bound once requests share a prefix, and a paged engine rounds each request up to whole blocks.
- Evidence: https://arxiv.org/html/2309.06180 section 3: "the KV cache of a single token demands 800 KB of space, calculated as 2 (key and value vectors) x 5120 (hidden state size) x 40 (number of layers) x 2 (bytes per FP16)".
- Proposed replacement: "$H_{kv}$ key-value heads, each of dimension $d$" and "holds $M_{\text{token}} \sum_{i=1}^{B} n_i$ bytes when no tokens are shared between requests".

### F13. Paged KV memory still reserves the unfilled part of the last block (`minor`)

- Lines 210 to 212: "so memory is not reserved for tokens that are never generated"
- What is wrong: true up to one block per sequence.
- Evidence: https://arxiv.org/html/2309.06180 section 4.2: "The last KV block's unfilled positions are reserved for future generations."
- Proposed replacement: "so at most one partly filled block per request is reserved for tokens that are not yet generated".

## LaTeX and style

- No undefined labels. Every `\ref` in the section has a `\label` in `main.tex`: `tab:budget` (172), `eq:floor` (152), `sec:spec` (496), `sec:gpu` (708), `sec:kv` (289). `eq:kvsize` and `eq:budget` are defined and never referenced, which is harmless.
- All five cite keys in the section exist in `refs.bib`.
- The table is well formed: 3 columns in every row, `booktabs` is loaded.
- The only LaTeX problem is the TODO footnote (F3).
- No em dashes or en dashes in the section.
- I could not compile: no `pdflatex`, `latexmk` or `tectonic` is installed here, and there is no `main.log`.

## Claims checked and found correct: 38

Worked example (22):

1. Model is Qwen3-4B, 4-bit (`mlx-community/Qwen3-4B-4bit`).
2. $W$ = 2.26 GB (2262.5 MB, decimal).
3. 253 weight matrices (36 layers x 7, plus 1).
4. Engine is vLLM (0.31.0, with vllm-metal).
5. Kernels are MLX (0.32.1).
6. Machine is an Apple MacBook Air with unified memory.
7. Bandwidth 133.4 GB/s (best reading, see F4).
8. Floor 17.0 ms (16.96; 2262.5 MB / 133.4 GB/s).
9. Weights matmul 17.6 ms, both columns (17.64).
10. Attention 1.5 ms at 1k (1.45).
11. Attention 11.6 ms at 8k (11.62).
12. Small kernels 5.1 ms, both columns (5.07).
13. Idle 0.03 ms, both columns.
14. Sum 24.2 ms at 1k (24.19).
15. Sum 34.4 ms at 8k (34.36).
16. Measured step time 24.2 ms at 1k (24.22).
17. Measured step time 33.2 ms at 8k (33.22).
18. Batch 1.
19. 1k and 8k prompts (1024 and 8192 tokens of context).
20. "96%" (16.96 / 17.64 = 96.1%; README: "96% of the best bandwidth").
21. "about 1.4 ms per 1k tokens" (1.419).
22. "one model on one machine".

Formulas and reasoning (6):

23. Equation 1, KV cache bytes per token.
24. Equation 2, the step budget sum, matches how E00 builds it.
25. Equation 3, the floor, reproduces 17.0 ms.
26. "At small batch size ... the cost is mostly reading the matrices from memory": supported for this machine by the 96%, and in general by the vLLM paper's "memory-bound" description.
27. "at batch 1 there is little left to gain inside it": at most 0.7 ms of 17.6 ms.
28. "each weight matrix is read once per step whatever the batch size, so in principle ...": sound, and the hedge is needed. In E00 the batch 8 step took 87 to 120 ms against 23 ms at batch 1 (README verdict), so the gain per token on this machine is far less than 8 times.

Cited claims (7):

29. KV cache size limits batch size (vLLM section 3: "the number of requests that can be batched together is still constrained by GPU memory capacity, particularly the space allocated to store the KV cache").
30. The cache competes with the weights for GPU memory (vLLM figure 1).
31. vLLM and SGLang are serving engines (vLLM: "a high-throughput distributed LLM serving engine"; SGLang: "a frontend language and a runtime").
32. Continuous batching mechanism, credited to Orca (see F11 for the name).
33. Paged KV memory: fixed-size blocks, allocated on demand (vLLM sections 1 and 4.2).
34. Chunked prefill (Sarathi-Serve abstract: "splits a prefill request into near equal sized chunks and creates stall-free schedules that adds new requests in a batch without pausing ongoing decodes").
35. Preemption when memory runs out, with the KV cache "recomputed later or swapped out and back" (vLLM section 4.5: "vLLM can run out of the GPU's physical blocks", then "Swapping ... we copy evicted blocks to the CPU memory" and "Recomputation ... we simply recompute the KV cache when the preempted sequences are rescheduled").

Metrics (3):

36. TTFT definition, including queueing (Sarathi-Serve section 2.4: "from the moment a request arrives in the system").
37. Prefill produces the first output token (Sarathi-Serve abstract; DistServe section 1).
38. Goodput is tied to TTFT and TPOT targets and a share of requests (DistServe; see F8 for the two missing words).

## Could not verify

- The Orca paper itself. It has no arXiv version and I did not fetch the USENIX PDF. The Orca claim was checked only against how the vLLM and Sarathi-Serve papers describe it. I did not check the page range 521 to 538 in `refs.bib`.
- Lines 229 to 232: that the comparison tables in the later sections state hardware, batch size or request rate, context length and baseline for each method. Those tables are outside this section.
- Lines 195 and 197 to 200: that the later sections return to the batch size question and cover the three topics as described.
- Whether the PDF builds without warnings (no LaTeX installed).
- Whether SGLang as published in 2023 is best called a serving engine. The paper describes a language plus a runtime. Today's project is a serving engine, which I know from general knowledge and did not check.
- The vLLM paper was read in arXiv v1, not the SOSP camera-ready text.
