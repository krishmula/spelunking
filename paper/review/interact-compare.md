# Fact check: "Where the Topics Interact" and "Comparative Analysis and Deployment Scenarios"

Scope: `main.tex` lines 877 to 1065. Checked against the fetched arXiv HTML of the cited papers
(`https://arxiv.org/html/<eprint>`), the extraction notes, the R03/R04/R05 ledgers, vLLM `main` sources,
and SGLang docs. The paper was not edited. A scratch copy was compiled to check LaTeX.

Severity counts: 6 `wrong`, 6 `unsupported`, 14 `minor`.

---

## Wrong

### W1. Line 945 to 946: MagicDec and TriForce as "the one setting where speculation gains at large batch size"
> "This is \emph{measured}, and it is the one setting where speculation gains at large batch size."

- What is wrong: the paper's own cited numbers show gains at large batch size in other settings. What is
  special about the compressed-cache draft is that its speedup grows with batch size.
- Evidence:
  - Same section, line 910 to 911: EAGLE is still 1.21 times at batch 128.
  - https://arxiv.org/html/2503.01840 (EAGLE-3), Table 3, SGLang on H100: EAGLE-3 "1.38x" at batch 64.
  - `main.tex` line 669: DFlash 2.8 times at batch 32.
  - https://arxiv.org/html/2408.11049 (MagicDec): "when the sequence length exceeds 4000, speculative decoding
    achieves speedup, which increases with batch size."
  - TriForce does not test large batch size at all (note: "main results are single-request; Table 4 reports batch 6").
- Proposed replacement: "This is \emph{measured}. MagicDec is the one reviewed setting where the speedup
  grows with batch size instead of shrinking; TriForce was measured at batch 1 and batch 6 only."

### W2. Line 996: Lookup row, "Beyond batch 1" = "0 of 4"
> "Lookup & target passes per token & store memory & yes & 0 of 4 & yes"

- What is wrong: SuffixDecoding has one test with 8 tasks running at once, so by the caption's definition
  ("measure more than a single request") the count is 1 of 4.
- Evidence: https://arxiv.org/html/2411.04975, Figure 6 caption: "The benchmarks are run with a concurrency of
  8 tasks running simultaneously. vLLM is deployed on 4 H100 GPUs configured with 4-way tensor parallelism and
  prefix caching enabled." REST, Token Recycling and Lookahead are batch 1 only (confirmed in each paper).
- This also fixes an internal mismatch. Line 698 says 17 of 37 papers are batch 1 only or state no batch size.
  The table as printed implies 18 (37 minus 1 foundation paper, 3, 3, 0, 2, 10). With 1 of 4 it is 17.
- Proposed replacement: "1 of 4". Optionally add in line 596: "all main results are at batch 1; SuffixDecoding
  adds one end-to-end test with 8 tasks at once."

### W3. Line 988: KV quantization row, "In engines" = "8-bit only"
> "KV quantization & memory, attention read & output quality, dequantization & no & few, in engine & 8-bit only"

- What is wrong: 4-bit KV formats are in engines.
- Evidence:
  - SGLang docs, https://docs.sglang.io/advanced_features/quantized_kv_cache.html : "nvfp4: NVIDIA FP4 with
    16-value blocks, E4M3 block scales, and a per-tensor global scale" (ledger R03:L120 records it as experimental).
  - Ledger R03:L122: TensorRT-LLM "ships KV dtype fp8 / fp8_ds_mla / nvfp4".
  - Ledger R03:L124: mlx-lm `QuantizedKVCache(group_size=64, bits=8)`; the bit width is a parameter, and
    R03:L166 records `--kv-bits` in the server.
  - Note `kv/lin2024qserve.md`: "Production 4-bit KV exists separately as NVFP4 in TensorRT-LLM and experimentally in SGLang".
- Proposed replacement: "8-bit; 4-bit experimental". Line 393 to 394 in the KV section should mention NVFP4 too.

### W4. Line 1016 to 1019: "engines ship the simple version" and "remain research code"
> "Third, what the engines ship is usually the simple version of what the papers propose: least-recently-used
> eviction, a fixed token budget for chunked prefill, a static table for draft length. The adaptive versions
> report gains of tens of percent over these and remain research code."

- What is wrong, part 1 ("remain research code"): three adaptive methods in the core set are merged.
  - T-LRU: the paper's own Table `tab:kv`, line 479, gives engine support "SGLang". Note `kv/zhang2025tail.md`:
    "merged in SGLang as --radix-eviction-policy tlru". SGLang docs
    (https://docs.sglang.io/docs/advanced_features/radix_eviction_policy) list `lru`, `lfu`, `slru`, `priority`, `tlru`.
  - Draft length: SGLang ships a run-time controller, not a static table. Ledger R04:L46 and
    https://docs.sglang.io/advanced_features/adaptive_speculative_decoding.html : "The controller maintains
    independent EMA trackers for each batch size range". Only vLLM's form is a static table.
  - MuxWise: line 796 to 797 of the paper says "MuxWise is merged in SGLang".
- What is wrong, part 2 ("gains of tens of percent"): the paper reports much smaller or no gains for several
  adaptive versions. Line 420 to 423: a workload-aware policy improved hit rate "by only 1.5 to 3.9 points" and
  least-recently-used was "within 0.4 points of the best online policy". Line 609: SpecDec++ and DISCO "gain
  about 10\%". Line 754 to 758: the elastic scheme "did not beat simply choosing a smaller chunk".
- Supporting cases that do hold: vLLM draft-length table versus TurboSpec, AdaSpec, AdaServe, FASER, Nightjar
  (all research code); fixed token budget versus SLOWeave and SLOs-Serve (research code); first come, first
  served and priority versus FastServe, Learning to Rank, VTC (research code).
- Proposed replacement: "Third, what the engines ship is usually the simple version of what the papers
  propose: least-recently-used eviction by default, a fixed token budget for chunked prefill, and in vLLM a
  static table for draft length. Most adaptive versions remain research code. The exceptions are in SGLang,
  which has merged T-LRU, an acceptance-based draft length controller, and MuxWise. Reported gains over the
  simple versions range from none (eviction order at large capacity, elastic prefill memory) to tens of
  percent (T-LRU on tail TTFT, the draft length controllers under load)."
- Related cells: line 990 "simple forms" should read "LRU default; T-LRU in SGLang". Line 998 "simple form" is
  acceptable but should not imply a static table everywhere. Line 701 to 705 (Speculative Decoding summary,
  outside this scope) has the same problem.

### W5. Line 987 and 988: "few, in engine" for token eviction and KV quantization
> "Token eviction & ... & no & few, in engine & window only"
> "KV quantization & ... & no & few, in engine & 8-bit only"

- What is wrong: the caption defines the column as how many papers "measure more than a single request".
  By that definition the cells are wrong. Most token eviction papers measure more than one request. What is
  rare is a measurement inside a serving engine. The phrase "few, in engine" is also unclear.
- Evidence, token eviction (8 papers), more than a single request in 5:
  - H2O, https://arxiv.org/html/2306.14048 : "With the same batch size, H2O achieves up to 1.9x lower latency
    compare to FlexGen"; Table 3 reports the "effective batch size".
  - SnapKV, https://arxiv.org/html/2404.14469 : Figure 7, "Decoding latency comparison ... on various batch sizes".
  - InfiniGen: batch 4 to 20 (paper Table `tab:kv`, line 470).
  - Rethinking KV compression: batch size sweeps in FlashAttention and LMDeploy (note).
  - ThinKV, https://arxiv.org/html/2510.01290 : maximum batch 13 to 290; Appendix E.12 "All methods have been
    implemented in vLLM".
  - Single request or no timing: Scissorhands, StreamingLLM, KVzap. In an engine: ThinKV and the Rethinking study.
- Evidence, KV quantization (4 papers), more than a single request in 2:
  - KIVI, https://arxiv.org/html/2402.02750 : "enables up to 4x larger batch size and brings 2.35x~3.47x
    throughput" (own stack).
  - QServe: "maximum achievable throughput" on its own serving library, compared with TensorRT-LLM.
  - KVQuant is kernel timing only. The M1 study states no batch size above 1.
- Proposed replacement: token eviction "most; 2 in an engine"; KV quantization "half; own stacks".
  If the intended meaning was "in an engine", change the caption to say so and count on that basis for every row.

### W6. Line 1010 to 1012: "Every group marked as fully in the engines keeps the output unchanged"
> "First, exactness predicts adoption. Every group marked as fully in the engines keeps the output unchanged,
> and the two groups that change it have reached engines only in their mildest forms."

- What is wrong: the sentence contradicts the table above it. Three groups have "In engines = yes" and
  "Exact = mostly": Prefix reuse (line 986), Offload and transfer (line 989), Self-drafting (line 995).
- Counterexamples in the core set (lossy methods that reached an engine):
  - Medusa: Table `tab:spec` line 673, "2.2 to 2.8x (not exact)", engine support "TGI".
  - 4-bit KV (NVFP4) in TensorRT-LLM and, experimentally, SGLang (see W3). This is not the "mildest form".
  - StreamingLLM-style window plus sink in mlx-lm (line 468, "MLX").
- Supporting cases: paged memory, exact prefix reuse, offload (LMCache), draft models, EAGLE family, lookup,
  continuous batching, chunked prefill, phase splitting are all exact as shipped. H2O, SnapKV, Scissorhands,
  KVzap, KIVI, KVQuant, CacheBlend, KVShare and CacheGen's lossy codec are research code. Note
  `kv/zhang2023heavy.md`: "vLLM RFC #5751 for a sparse KV framework is open and unmerged; RFC #12254 naming H2O is closed".
- Proposed replacement: "First, exactness predicts adoption. In every group that is fully in the engines, the
  form the engines ship keeps the output unchanged: exact prefixes, lossless offload, verified drafts. Methods
  that change the output have reached engines mostly in mild forms (a fixed window, 8-bit caches), with 4-bit
  caches still experimental and Medusa's relaxed acceptance in TGI as the exceptions."

---

## Unsupported

### U1. Line 912 to 914: the link to the Hopper study, "which is consistent"
> "The hardware study in Section~\ref{sec:gpu} places the end of the bandwidth-limited regime at batch 25 to
> 49 on one H100~\cite{siavashi2026dissecting}, which is consistent."

- What is wrong: the link is weaker than "consistent" suggests.
  1. The 25 to 49 range is a linear extrapolation from batch 8 or less, per matmul role, not a measured end point.
     https://arxiv.org/html/2609.12923 : "Within the swept range (B<=8), no decode dense-GEMM crosses for any
     model ... Linear extrapolation puts B* at ~31, ~25, ~49, ~45, and ~8 respectively." and "The crossover
     batches in §5.9 are linear extrapolations beyond the swept B<=8 range".
  2. For the model used in the EAGLE tests, the one validation run did not cross: "Llama-3-8B approaches but
     does not cross" at batch 32.
  3. The speedup curves do not bend at that range. On the same GPU model (H100) and the same model family,
     EAGLE-3 in SGLang goes 1.81x (batch 2), 1.62x (8), 1.48x (16), 1.32x (32), 1.38x (64)
     (https://arxiv.org/html/2503.01840, Table 3): most of the fall is below batch 25 and nothing is lost
     between 32 and 64. EAGLE in vLLM on H100 is still 1.21x at batch 128.
  4. The 1.01x at batch 56 figure is not from an H100. The EAGLE-3 text says "RTX3090" and the Table 5 caption
     says "A100". A weaker GPU reaches its compute limit at a smaller batch size.
- The mechanism claim itself is correct: batch size gives the weights matmul B rows and speculation gives k
  times B rows (Hopper study: "Rows can only come from speculative, tree, or multi-token decoding, which give
  M=kB"), and the EAGLE-3 authors say "As batch sizes increase, this redundancy decreases". Speculation also
  loses for a second reason the paragraph omits: rejected tokens are wasted work at any batch size.
- Proposed replacement: "The hardware study in Section~\ref{sec:gpu} estimates, by extrapolation from batch 8
  and below, that the weights matmul stops being bandwidth-limited at batch 25 to 49 on one
  H100~\cite{siavashi2026dissecting}. The speedup curves agree in direction but not in detail: they fall
  from batch 2 onward, and on an H100 EAGLE-3 in SGLang still gains 1.38 times at batch 64~\cite{li2025eagle}.
  The models, engines and GPUs differ between these studies."

### U2. Line 917 to 918: "An engine with few requests should speculate, and an engine with many should batch."
- What is wrong: too strong, and it poses a choice the engines do not face. An engine batches whatever
  requests it has. The open choice is how much to speculate on top.
- Evidence against the strong form: https://arxiv.org/html/2601.11580 : every variant beats plain decoding up
  to batch 128 except wide trees ("the speedup of EAGLE over the non-SD baseline decreases from 1.73x to 1.21x
  as the batch size increases from 1 to 128"). MagicDec gains more with a larger batch at long context.
  The vLLM table example in ledger R05:L145 keeps K=1 at batch 65 to 128 and only sets K=0 above 128.
- Evidence for a weaker form: EAGLE 0.71x at batch 56 in vLLM (EAGLE-3 paper, Table 5); a 21-token tree below 1
  at batch 64; Nightjar note: standard speculation "loses up to 30.25% throughput against no speculation at high load".
- Proposed replacement: "An engine with few requests has the most to gain from speculation. As batch size
  grows it should draft fewer tokens per request, and for weak drafts or wide trees it should stop."

### U3. Line 933 to 935: draft cache memory labeled "measured"
> "This is \emph{measured} in one study, where per-token cache memory grew from 144 to 256~KiB for an 8B
> target with a 0.6B draft~\cite{liu2025speculative}"

- What is wrong: the numbers are right, but the study calculated them from model configurations. It did not
  measure memory, and it did not measure the effect on the target (for example maximum batch size).
- Evidence: https://arxiv.org/html/2601.11580 §5.2: "report the static memory overhead from the model weights
  and per-token KV cache calculated using model specs. We do not report intermediate memory overheads".
  Note `spec/liu2025speculative.md`: "no measurement of maximum batch size with and without speculation".
  The same study calls the overhead small for head drafts: "each EAGLE layer requires the same KV cache as a
  single attention layer (4 KiB per token)".
- Proposed replacement: "One study quantifies this from model configurations: per-token cache memory grows
  from 144 to 256~KiB for an 8B target with a 0.6B draft, but only by 4~KiB for an EAGLE
  head~\cite{liu2025speculative}. No reviewed paper measures what this does to the maximum batch size, so the
  effect on the target is \emph{argued}."

### U4. Line 1012 to 1016: "the evidence for speculative decoding mostly comes from single requests"
- What is wrong: by the paper's own count (line 698), 20 of 37 speculative decoding papers measure more than
  a single request. The statement holds only outside the under-load group (8 of 24, or 9 of 24 with W2), and
  for headline numbers. The KV half is also overstated: the KV summary (line 491 to 493) says "many results
  come from a single request or from the authors' own stack".
- Supporting cases: lookup 1 of 4; self-drafting 3 of 9; trees 2 of 5; both founding papers at batch 1.
- Counterexamples: all 10 under-load papers; PARD (batch 1 to 16), DFlash (1 to 32), EAGLE-3 (to 64), SMART (to 32),
  SpecInfer, BASS.
- Proposed replacement: "Second, the evidence for the GPU topic comes from loaded systems, and so does most
  of the evidence for exact KV cache techniques. For speculative decoding, the headline speedups of the
  drafting methods are from single requests: outside the under-load group, 9 of 24 papers measure more than
  one request. Those speedups say least about a busy server."

### U5. Line 1047 to 1049: token eviction in multi-turn chat
> "Token eviction is a poor fit, because selection tuned to one query fails on later queries over the same context."

- What is wrong: no citation, and the source of the claim is not in `refs.bib`. The claim is true, but it comes
  from SCBench (arXiv 2412.10319), recorded in ledger R03:L99: "eviction methods collapse: Llama-3.1-8B
  multi-request avg StreamingLLM 14.5, SnapKV 15.2, PyramidKV 15.3 vs full 37.2 ... Query-dependent methods do
  well on first query, then lose accuracy." The SnapKV note attributes the "15.2 versus 37.2" to "SCBench, R03:L105".
- The SnapKV paper itself supports only the premise, not the failure: https://arxiv.org/html/2404.14469 :
  "the important attention features change with different instructions."
- The stated reason does not cover all token eviction. StreamingLLM is not tuned to a query and still falls to
  14.5 in SCBench.
- Proposed replacement: add SCBench to `refs.bib` and write "Token eviction is a poor fit. SnapKV selects
  positions for one instruction, and its authors show the selection changes with the
  instruction~\cite{li2024snapkv}; on a benchmark that reuses one context across requests, eviction methods
  score less than half of the full cache~\cite{<scbench>}."

### U6. Line 959: "with results that depend on the link"
> "\emph{Measured}, with results that depend on the link. DistServe reports transfer at under 0.1\% of latency
> on a fast intra-node link~\cite{zhong2024distserve}."

- What is wrong: one result cannot show a dependence. The DistServe figure is confirmed
  (https://arxiv.org/html/2401.09670 §6.3: "even for OPT-175B, the KV Cache transmission only accounts for less
  than 0.1% of the total latency ... enabling the use of intra-node NVLINK"). The dependence is supported by core
  papers that the paragraph does not cite.
- Evidence to add:
  - Splitwise, https://arxiv.org/html/2311.18677 : "Splitwise only incurs 0.8% of E2E ... Splitwise adds a 16.5%
    latency to the second token, as compared to the 64% overhead from a serialized transfer"; "transfers in the
    H100 setup happening about twice as fast as those in the A100 setup" (400 versus 200 Gbps).
  - TaiChi, https://arxiv.org/html/2508.01989 : transfer overhead "0.20%" of request latency.
  - semi-PD, https://arxiv.org/html/2504.19867 §3.2: "the KV cache transfer overhead is comparable to the latency
    of a single token generation".
- Proposed replacement: "\emph{Measured}. Transfer is a small share of total latency on fast links: under
  0.1\% over intra-node NVLink in DistServe~\cite{zhong2024distserve} and 0.8\% in
  Splitwise~\cite{patel2023splitwise}. It is visible in the second token, which Splitwise delays by 16.5\%,
  and it scales with link bandwidth."

---

## Minor

- **M1, line 942 to 943.** "TriForce and MagicDec use the target with an evicted cache as the draft". TriForce
  does not evict. https://arxiv.org/html/2404.11912 : "retrieval-based drafting ... is characterized as
  lossless, particularly in comparison to eviction-based methods such as StreamingLLM and H2O." Line 548 of the
  paper already says "a small retrieved part of its cache". Replace "an evicted cache" with "a partial cache
  (retrieved in TriForce, evicted in MagicDec)".
- **M2, line 937 to 938.** "The controllers that choose draft length budget compute only." Nightjar, named one
  clause earlier, is such a controller and budgets memory (line 635). Write "The other controllers".
  Also: Nightjar moves draft weights only, not draft cache (note, R04:L202).
- **M3, line 954 to 956.** Preemption statement is correct but has no citation. vLLM `main`,
  `vllm/v1/core/sched/scheduler.py`, `_preempt_request`: `self._free_request_blocks(request)` then
  `request.num_computed_tokens = 0`. `block_pool.py`, `free_blocks`: "Identify blocks with hash (LRU cache)".
  Ledger R03:L73: "freed blocks go to the prefix-cache free queue, so the recompute can hit its own cached
  blocks if not yet evicted." More exact wording: "its blocks go back to the free pool but stay findable by
  the prefix cache until another request takes them". Add a footnote to the source. Since preemption fires
  when memory is short, the blocks are at high risk of reuse; "may" is the right hedge.
- **M4, line 898 to 900, Table `tab:interact`.** Row 4 says the scheduler "must favor cache hits"; the prose says
  it "can order requests to hit them". Row 5 gives "support" for an effect the prose calls unmeasured. Row 6
  gives "conflict", but every measurement puts transfer under 1% of latency (see U6); "cost" fits better. The
  table has no measured or argued column although the text introduces those labels just above it.
- **M5, line 985.** Paged memory, Exact = "yes". Zipage is in this group and evicts tokens (line 316 to 319,
  "about 95\% of full-cache task performance"). Use "mostly", or note Zipage as the exception.
- **M6, line 990.** Eviction policy, Beyond batch 1 = "simulation". Two of three are simulation. KVCache in the
  Wild used "Policy evaluation on 1 server with 8 NVIDIA A800 80GB by trace replay" (note). Use "mostly simulation".
- **M7, line 1001.** Continuous batching, cost = "none". The next section opens with its cost (line 739 to 740:
  "every decode step in that batch waits for it"). Use "prefill stalls decode".
- **M8, line 1002.** Chunked prefill, cost = "slightly slower prefill". https://arxiv.org/html/2403.02310 §5.4.1:
  "even with the smallest chunk size of 512, we observe a moderate overhead of at most ~25% ... with the larger
  token budget of 2048, chunked prefills have almost negligible overhead." Use "prefill up to 25\% slower at small chunks".
- **M9, line 994 and line 272.** The denominators exclude the three foundation papers, but the taxonomy
  (line 272) lists Leviathan et al. under "Separate draft models". With them the row would be 4 of 9 (Xia et al.
  report several batch sizes). Say in the caption that the founding papers are not counted.
- **M10, line 998.** Under load, Exact = "yes". One paper in the group reports fixes that match plain decoding in
  "90.8 to 97.3\% of cases" (line 644). "mostly" is safer.
- **M11, line 910 to 912.** The sentence gives the vLLM result for EAGLE-3 (1.01x at batch 56) and omits the
  SGLang result in the same paper (1.38x at batch 64 on H100). Line 622 to 623 has the same omission. See U1.
- **M12, line 1033 to 1038.** "Many users, short prompts": chunked prefill is cited as the base, but a prompt
  shorter than the token budget is never chunked, and Sarathi-Serve's case is long prompts stalling decode.
  Say "continuous batching, with chunked prefill for the occasional long prompt". In the same paragraph,
  `liu2025speculative` supports "reduced", not "turned off" (all chain variants stay above 1 to batch 128);
  "turned off" is supported by TurboSpec (draft length zero) and Nightjar.
- **M13, line 1028.** KVQuant is cited for "Compressing the cache helps" in the single-user case. Its speed
  evidence is kernel timing only (line 391 to 392). Fine as a memory claim; say so.
- **M14, LaTeX.** The scratch build has no errors and no undefined references or citations; all 32 cite keys in
  these sections resolve. Table `tab:compare` (lines 980 to 1007) gives six "Underfull \hbox" warnings, three
  at badness 10000, from justified text in narrow `X` columns. Use
  `>{\raggedright\arraybackslash}X` for both `X` columns. No em dashes in these sections.

---

## Checks that passed

**Cited numbers (item 1).** All confirmed in the papers:
EAGLE 1.73x to 1.21x, batch 1 to 128, vLLM, Llama3.1-8B on GSM8K. EAGLE-3 1.01x at batch 56 in vLLM.
Per-token cache 144 to 256 KiB, Qwen3-8B with a 0.6B draft ("corresponding to a 1.77x increase"). KIVI "up to 4x
larger batch size". ThinKV maximum batch 13 to 290 (A100-80GB, 32K-token generation, 2048-token budget).
DistServe transfer "less than 0.1% of the total latency". SGLang: "While greedy cache-aware scheduling can
achieve high throughput, it can lead to starvation." VTC: its appendix names the conflict itself ("Cache-aware
scheduling introduced in [54] is an example in which requests with shared prefixes will always be prioritized"),
which supports line 951 to 952. Hopper study: range 25 to 49 on one H100 and "Rows can only come from
speculative, tree, or multi-token decoding". PagedAttention: KV management "is critical in determining the
maximum batch size". Nightjar is the only reviewed system that frees draft memory. The Meta production report
covers padding in paged blocks. semi-PD and DuetServe name transfer and duplicated weights as the costs they avoid.

**Labels (item 2).** Nothing is labeled argued that a core paper measures. Fairness together with cache hits:
no core paper measures it (KVShare, Mooncake and Strata schedule by cache state but report no fairness metric).
Preemption with the prefix cache: no core paper measures it. One label is too strong (U3).

**Speculation and batch size reasoning (item 3).** The mechanism is correct. The link to the Hopper figure and
the closing rule are overstated (U1, U2).

**Preemption (item 4).** Correct against vLLM sources (M3).

**Beyond batch 1 recount (item 6).**
- Separate draft, 3 of 6: correct. Yes: TriForce (batch 6), PARD (1 to 16), DFlash (1 to 32). No: DistillSpec,
  Online SD (batch 1), Cascade (none stated).
- Self-drafting, 3 of 9: correct. Yes: EAGLE (up to batch 8 on one RTX 3090), EAGLE-3 (to 64), the Meta
  production report. No: Draft & Verify, LayerSkip, Kangaroo, Medusa, EAGLE-2, DeepSeek-V3.
- Lookup, 0 of 4: wrong, 1 of 4 (W2).
- Trees and adaptive length, 2 of 5: correct. Yes: SpecInfer, SMART. No: Sequoia, SpecDec++, DISCO.
- Under load, all (10 of 10): correct.
- Words: paged "all" fair (Zipage is batched offline). Prefix reuse "most" fair (Prompt Cache is single
  request). Offload "most" fair (CacheGen mostly single request, with one test of concurrent requests). Risks
  "some" fair. Eviction policy "simulation" slightly off (M6). Token eviction and quantization "few, in engine"
  wrong by the caption (W5). All five GPU rows "all" fair, except that Orca and Aegaeon could not be read.
- "Exact" cells: correct except M5 and M10. "In engines" cells: correct except W3 and the eviction policy cell (W4).

**Deployment scenarios (item 8).** No cited paper contradicts a recommendation. Supported as written: SnapKV
and TriForce for one user with long context; Learning to Rank for varied lengths; SGLang, CachedAttention,
LMCache, Continuum (cache time-to-live) and SuffixDecoding for chat and agents; Early Bird, the API audit,
SafeKV and CacheSolidarity for shared prompts; Prism, S-LoRA and ServerlessLLM for several models; DistServe's
own limit for the last sentence ("environments with only a few or even a single GPU, the design space for
DistServe is significantly limited"). Weak points: U5, M12, M13.

**Consistency with earlier sections (item 9).** Numbers match lines 379, 619 to 623, 729, 785 to 789. The
taxonomy has 17 groups (7, 5, 5) and Table `tab:compare` has 17 rows with the same names, apart from the short
forms "Separate draft", "Lookup", "Under load" and "Splitting phases". Mismatches: 17 of 37 versus the table
counts (W2); T-LRU "SGLang" in `tab:kv` versus "remain research code" (W4); Leviathan et al. in the taxonomy
versus the denominator of 6 (M9).

## Counts

Checked about 134 claims: 22 cited or reasoned statements in the interaction prose, 6 rows of `tab:interact`,
85 cells of `tab:compare`, 3 patterns, 18 statements in the scenarios.
Found correct: about 108 (15 of 22, 3 of 6, 76 of 85, 0 of 3 without change, 14 of 18).

## Could not verify

- Aegaeon (`xiang2025aegaeon`) and Orca (`yu2022orca`) have no `eprint` in `refs.bib`. Their table cells and the
  Aegaeon recommendation at line 1062 rest on the notes alone. `tab:gpu` itself marks both "not available to us".
- Engine support cells rest on the ledgers. Only three were confirmed against live docs (SGLang T-LRU, SGLang
  adaptive speculative decoding, SGLang NVFP4). TensorRT-LLM NVFP4, mlx-lm `--kv-bits`, Medusa in TGI and the
  vLLM draft-length table were taken from the ledgers and notes.
- The hardware of the EAGLE-3 vLLM test is ambiguous in the source (text "RTX3090", caption "A100").
- Batch size statements for Cascade, Draft & Verify, LayerSkip, EAGLE-2, SpecDec++ and DISCO are absences: a
  text search of each paper found no batch size above 1, but figures were not inspected.
- SCBench (U5) was not fetched. Its numbers are from ledger R03:L99.
- Whether "tens of percent" holds for each adaptive controller's gain over vLLM's static table: the papers
  compare against fixed draft lengths, not against that table.
