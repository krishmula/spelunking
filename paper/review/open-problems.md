# Fact check: Open Problems (main.tex lines 1066 to 1187)

Checked on 2026-12-13 against: arXiv abstracts and HTML (fetched with curl), the notes in `extraction/{kv,spec,gpu}/`, `pool.tsv` (title search), and the ledgers and dossiers of R01 to R09 under `/home/ubuntu/spelunking/research/` (read only). Line numbers refer to `paper/main.tex`.

Totals: 5 `wrong`, 13 `unsupported`, 9 `minor`.

Main result: 4 of the 14 open questions hold as written. 9 are partly answered and 1 is already answered, in most cases by papers that are in `pool.tsv` but not among the 100 reviewed. The section's claims of absence are mostly true of the reviewed set and false of the literature. The cheapest fix is to scope each claim ("no reviewed paper") or cite the pool paper and narrow the question.

## Verdict table

| # | Line | Open question | Claim of absence | Verdict | Counterexample or closest work | What remains |
|---|---|---|---|---|---|---|
| K1 | 1076 | Does token eviction shorten a decode step inside an engine? | Only one study measured eviction inside a serving stack, and none reports TTFT, TPOT and output length together in a paged engine under continuous batching. | partly answered | KV-Compress (2410.00161, vLLM, up to 5.18x throughput); Zipage (2603.08743, cited at line 316); ThinKV (cited at line 377); RoCoKV (2611.25433, vLLM plugin); benchmark 2607.05399 (throughput, TTFT, quality) | One method under online arrivals with TTFT, TPOT, output length and quality together |
| K2 | 1084 | Can a prefix cache get stuck in a slow state? | Nobody has tested whether a cold server stays in a low-hit state at a load a warm server handles. | holds | Closest: Ao et al. (2606.15555), CONCUR (2601.22705), XPerf (2608.20370). None runs warm against cold at one load. | The whole question |
| K3 | 1093 | How much of a preempted request does the prefix cache save? | The share of a preempted request recovered from its own cached blocks is unpublished. | holds | Closest: vLLM PR #53723 says the recompute cost is "largely invariant" to prefix caching, with no numbers. Echo, TOPAS, CacheOPT choose victims but do not measure this. | The whole question |
| K4 | 1100 | Does eviction order matter at small capacity? | Eviction order is untested below 24 GiB. | partly answered | The cited study itself: LRU leads on no trace at 24 GiB and catches up only at 60 to 462 GiB on some. KVFlow (cited at line 345) beats LRU on one 24 GB A10G. CoRE/APP (2612.16206): 6.4 points over LRU. | Capacities below 24 GiB and on-device traces |
| S1 | 1109 | At what batch size does speculation stop paying? | No paper gives the crossover as a function of model, hardware and acceptance rate. | partly answered | SpecSearch (2611.22296): cost model gives a "critical batch size" per GPU, validated on RTX 5090, H100, L40, MI300X. Adaptive DHiSparse (2610.13708) derives when speculation stops paying. | More than one target and drafter; acceptance rate as a variable |
| S2 | 1117 | How should draft memory be traded against batch size? | No measurement of the largest batch size with and without a draft at equal memory; only Nightjar moves draft memory. | partly answered (the stated measurement exists) | Adaptive DHiSparse: 140 sessions with a draft against 208 without, on the same GPUs. SpecSearch: KV capacity with a drafter against plain decoding. H-Spec (2609.24197), Windowed-MTP (2607.21535), HiDraft (2612.14420) remove or shrink the draft cache. | A controller that uses the trade; dense mid-size targets on one GPU |
| S3 | 1124 | Do self-drafting and lookup drafts work in a batch? | Layer-skip, early-exit and lookup drafts are untested above batch 1; shared lookup stores are untested for eviction and isolation. | partly answered | Self-drafting with a sparse or compressed cache: MagicDec, TriForce, SparseSpec, ASPIRE (all cited). Lookup: n-gram in vLLM to batch 128 (liu2025speculative, cited), SSSD in SGLang (2411.05894), AgSpec at batch 16 (2610.01108). Isolation: Wei et al. (2411.01076), SpecMem (2610.31840). Eviction: OmniDraft (2507.02659), SpecMem. | Layer-skip and early-exit drafts in a batch; timing leak and scoping cost for an engine's global suffix tree |
| S4 | 1132 | Can a trained head draft on top of sparse self-speculation? | Acceptance of a head trained on full-attention states, run on sparse-attention states, is unmeasured. | holds | Closest: Windowed-MTP (sparse cache for the head only), Adaptive DHiSparse and DFly2 (targets trained sparse), SGLang PR #23239 (closed). | The whole question |
| S5 | 1140 | Does a reduced draft vocabulary fail on tool calls? | Share of first rejections caused by a missing token under a tool schema, and the time a repair would save, are unmeasured. | holds (narrowly) | Shoham et al. test function calling with a 4,380-token draft vocabulary and report a net gain. SpecVocab names the out-of-vocabulary failure in general. FactorSpec and Grammar-as-a-Drafter cover forced tokens. | First-rejection attribution under a schema |
| G1 | 1153 | Does splitting within one GPU beat tuned chunked prefill? | No comparison of one-GPU splitting with a tuned or adaptive chunk budget. | partly answered | MuxWise tuned its baseline per workload, on 8-GPU servers. Vendor test on one B200 (TensorRT-LLM PR #9020, not a paper). | One GPU, no tensor parallelism, tuned or adaptive budget |
| G2 | 1161 | How do fairness, learned ordering and preemption combine? | The three have not been combined. | partly answered | Pairs exist: TRAIL (2410.01035, learned length with limited preemption), FastSwitch (2411.18424, fairness with preemption), Equinox (2508.16646, fairness with prediction). | All three together, with chunked prefill or phase splitting |
| G3 | 1168 | What interferes when models share a GPU? | Compute interference between co-located models is not separated or measured. | already answered | JigSLO (2509.06261): 13,000 co-location samples on H100, median slowdown 1.57x, cause is memory bandwidth contention, compared with MuxServe and Prism. Elvinger et al. (2501.16909, SoCC '25). | Little. Possibly non-NVIDIA hardware. |
| U1 | 1182 | Which conclusions hold on unified memory? | One reviewed paper covers this hardware class. | partly answered | Yemets et al. (2610.31479): eviction, speculation, kernels and quantization on four Apple machines. Chordiya (2607.17283) and Fonal (2604.16368) on speculation. | Batch sizes above 1; prefix reuse and scheduling |
| U2 | 1184 | How does step time grow with batch size on unified memory? | No account outside one data-center GPU. | partly answered | vllm-mlx (2601.19139): 4.3x aggregate throughput at 16 concurrent requests on M4 Max. SiliconBench (2609.19169): nine engines, 1 to 16 concurrent requests. | A step budget by batch size |

Notes on "what measurement would settle it" (task item 5):

- K1: sensible. Add output quality and equal memory, or a faster step can hide a worse answer.
- K2: sensible. Add that both runs use the same open-loop arrivals with no client retries, and run long enough to rule out ordinary backlog drain. The R01 dossier lists backlog drain as the main confound.
- S2: the measurement is sensible but exists (see W3). The useful version reports throughput at each largest batch size, not only the batch size.
- S4 and S5: sensible.
- K3, K4, S1, S3, G1, G2, G3, U1, U2: no measurement is stated, although line 1071 promises one for every item (see U13).

## Wrong

### W1. More than one study measured eviction inside an engine
- **Line 1077 to 1079:** "The one study that measured inside serving stacks found slowdowns and longer outputs~\cite{gao2025rethinking}"
- **Problem:** The review itself describes two more: Zipage (line 316 to 320, "combines paged blocks with token eviction ... more than twice the speed") and ThinKV (line 377 to 379, "ThinKV is an exception: it extends the paged kernel"). KV-Compress, in the pool as `rehg2024compress`, measured eviction in vLLM and found a gain. RoCoKV did the same in 2026. "Slowdowns" also drops the study's own decode gain of up to 1.34x (`extraction/kv/gao2025rethinking.md`).
- **Evidence:** https://arxiv.org/abs/2410.00161: "We benchmark an integration of our method with vLLM that increases total throughput by up to 5.18x by enabling larger decoding batches." https://arxiv.org/abs/2611.25433: "integrate them into vLLM as a drop-in plugin that preserves its paged KV layout and CUDA graph capture". `extraction/kv/liao2026zipage.md`: "Offline inference only ... Metrics: TPOT, tokens per second".
- **Proposed replacement:** "Most eviction papers report memory and accuracy from their own code. A study of several methods inside serving stacks found mixed speed and longer outputs~\cite{gao2025rethinking}. The few methods built into a paged engine report throughput only, offline, with no TTFT~\cite{liao2026zipage,ramachandran2025thinkv}, and a recent method states that speed and memory were not measured~\cite{jegou2026kvzap}. The open step is one eviction method in a paged engine under continuous batching with arriving requests, with TTFT, TPOT, output length and answer quality reported together." Add KV-Compress to refs.bib if a vLLM example is wanted.
- **Severity:** wrong

### W2. Interference between co-located LLMs has been measured and modeled
- **Line 1168 to 1171:** "What interferes when models share a GPU? The sharing systems report memory and latency-target gains and do not separate compute interference between co-located models~\cite{duan2024muxserve,yu2025prism}."
- **Problem:** The sentence is true of MuxServe and Prism. The open question is not open. JigSLO (pool: `bin2025jigslo`) measures and models it and uses MuxServe and Prism as baselines. Elvinger et al. (pool: `elvinger2025understanding`, SoCC '25) quantify each interference type on an H100 with LLM decode as the main workload. The R09 dossier lists this as answered: "Which co-runner should share a GPU with a decoder? A compute-bound one. JigSLO already places complementary instances on this basis."
- **Evidence:** https://arxiv.org/html/2509.06261 section 3: "The sweep yields over 13,000 contended-latency samples ... The median slowdown is 1.57x, while the tail reaches nearly 6x in the worst case." Abstract: "Prior systems partition compute and coordinate shared memory capacity, but do not model bandwidth contention among co-located instances of heterogeneous LLMs." https://arxiv.org/abs/2501.16909: "We study the key types of GPU resource interference and develop a methodology to quantify the sensitivity of a workload to each type."
- **Proposed replacement:** Delete the paragraph, or move it to Section 6 as a finding: "MuxServe and Prism report memory and latency-target gains without separating interference~\cite{duan2024muxserve,yu2025prism}. Later work measures it: co-located LLM instances on one H100 slow each other by 1.57 times at the median, and the cause is contention for memory bandwidth, not compute~\cite{bin2025jigslo,elvinger2025understanding}." If a question is kept: "Does the same model of interference hold off NVIDIA hardware?"
- **Severity:** wrong

### W3. The largest batch size with and without a draft has been measured
- **Line 1119 to 1122:** "Only one system moves draft memory, and it moves weights, not per-request draft cache~\cite{li2025nightjar}. A measurement of the largest batch size with and without a draft, at equal memory, is missing."
- **Problem:** Both sentences are false outside the reviewed set. Line 936 has the correct scoped wording ("the only reviewed system"). Three 2026 systems remove or shrink the per-request draft cache, and two papers report capacity with and without a draft.
- **Evidence:** https://arxiv.org/html/2610.13708: "We configure 35, which gives 140 sessions on four GPUs against 208." and "Speculation pays while it keeps a larger share of the sessions than its TPOT ratio ... At C256 the speculative configuration admits 140 sessions against 208." https://arxiv.org/html/2611.22296: the cost model "estimates the maximum concurrency that the KV cache can support without request preemption", and Fig. 2(d): "The drafter use reduces KV cache capacity to [a fraction] that of AR at equal KV precision." https://arxiv.org/html/2609.24197: "the drafter increases per-token KV memory to 1.1-1.8x compared with serving the target model alone", and H-Spec works "while eliminating the drafter-side KV cache entirely". https://arxiv.org/abs/2607.21535: the window "reclaims the otherwise dead draft pool, a measured 7.7-11.1% of total KV at 1M, making room for one additional concurrent 1M request".
- **Proposed replacement:** "The controllers we reviewed budget compute per step, and Nightjar is the only reviewed system that returns draft memory, as weights, to the pool~\cite{li2025nightjar}. Outside the reviewed set, recent drafters drop or window the per-request draft cache, and two studies report how many requests fit with and without a draft (140 against 208 in one case). What is missing is a controller that uses this: one that turns speculation off when the requests it displaces are worth more than the tokens it adds." Cite Adaptive DHiSparse, SpecSearch and H-Spec.
- **Severity:** wrong

### W4. Eviction and tenant isolation of shared lookup drafts have been tested
- **Line 1128 to 1130:** "For lookup drafts shared between requests, eviction and isolation between tenants are also untested~\cite{oliaro2024suffixdecoding}"
- **Problem:** True of the SuffixDecoding paper, false of lookup drafts in general. SpecMem measures leakage between users through a shared draft store, and the cost of per-user scoping. Wei et al. leak a retrieval datastore through accepted-token counts. OmniDraft and SpecMem compare eviction for draft caches. R08 logs that SpecMem "weakens R05's survivor C5''".
- **Evidence:** https://arxiv.org/html/2610.31840: "local scoping adds almost nothing to acceptance but closes a measured leakage channel: under a global store, [a share] of a user's drafts came from other users' histories", with "bounded per-user stores with LRU eviction". https://arxiv.org/abs/2411.01076: "We also show the capability of the attacker to leak confidential datastore contents used for prediction at rates exceeding 25 tokens/sec." R04 ledger L238 (OmniDraft, App. D.5): "LFU plateaus at an earlier stage, with performance matching the full cache even with a quarter of the size."
- **Proposed replacement:** "For a suffix tree that all requests on a server fill, the SuffixDecoding paper evaluates neither eviction nor isolation~\cite{oliaro2024suffixdecoding}. Leaks through accepted-token counts are shown for a fixed retrieval store, and one tool-call system measured leakage between users in a shared draft store and removed it with per-user stores at almost no cost in acceptance. Whether the same holds for an engine's shared suffix tree under batch load is untested. The analogous leak for prefix caches is established~\cite{song2024early}." Cite `wei2024when` and `song2026specmem` from the pool.
- **Severity:** wrong

### W5. Single-GPU prefix stores are not smaller than 24 GiB
- **Line 1103 to 1104:** "Single-GPU and on-device stores are smaller than that"
- **Problem:** False for single GPUs in general. The cited study's own engine test ran a 48 GiB cache on one H200. An 80 GB GPU with an 8B to 30B model leaves more than 24 GiB.
- **Evidence:** `extraction/kv/liu2026when.md`: "End-to-end check: 10,000 FreeInference requests replayed on vLLM with Qwen3-Coder-30B on 1 NVIDIA H200 at a 48 GiB cache."
- **Proposed replacement:** "On-device stores, and stores on 24~GB GPUs, are smaller than that"
- **Severity:** wrong

## Unsupported

### U1. "Eviction studies assume a steady load"
- **Line 1087 to 1088:** "Eviction studies assume a steady load~\cite{liu2026when,wang2025kvcache}."
- **Problem:** Both replay production traces with their recorded timing. Only one corpus in the first study is replayed at a steady rate, because it has no timestamps. What they lack is feedback: a miss does not slow the simulated server.
- **Evidence:** https://arxiv.org/html/2609.28870 section 4.6: "Because the corpus lacks absolute timestamps, we artificially schedule sessions to maintain a steady concurrency of 16" (AgentX only). `extraction/kv/liu2026when.md`: "simulation with no feedback between misses and load; no bursts or mix shift over time".
- **Proposed replacement:** "Eviction studies replay traces in which a miss does not slow the server, so they cannot show this loop~\cite{liu2026when,wang2025kvcache}."
- **Severity:** unsupported

### U2. The feedback loop is stated as fact
- **Line 1086 to 1087:** "When the cache is cold, more requests miss, prefill takes longer, more requests are in memory at once, and less room is left for the cache."
- **Problem:** This is the hypothesis, not an observation. The R01 dossier says so: "Read-through self-healing ... Every miss refills the cache. This is still the main risk: the argument that refills get evicted before reuse is mine, not measured." The paragraph also cites none of the nearby work, which a referee will know.
- **Evidence:** https://arxiv.org/abs/2606.15555: "the eviction-free equilibrium is unstable ... the system converges to a unique worst-case limit cycle ... with throughput losses as large as 50%" (no prefix reuse in the model). https://arxiv.org/abs/2601.22705: "middle-phase thrashing, a previously under-characterized pathology in which cache efficiency collapses" (offline batch). All three are in the pool (`ao2026service`, `chen2026concur`, `wang2026benchmarking`).
- **Proposed replacement:** "In vLLM, cached prefixes and running requests share one block pool. A cold cache could then feed itself: more requests miss, prefill takes longer, more requests hold memory at once, and less room is left for the cache. Against this, every miss also refills the cache. Thrashing at steady load is measured for agent batches, and a model of memory-limited serving without prefix reuse shows a stable bad cycle. It is not known whether..." Cite the three papers.
- **Severity:** unsupported

### U3. Preempted blocks returning to the cache has no source
- **Line 1094 to 1097:** "vLLM recomputes a preempted request ... The request's blocks return to the cache and may survive until it resumes."
- **Problem:** This is a reading of vLLM V1 source (R03 ledger L131, L132, L134, v0.31.0). No citation is given, and it is not general: SGLang releases a retracted request's cache without entering the radix tree (R03 L227). The same uncited claim is at line 954 to 956. The one public statement on the size of the effect is not mentioned.
- **Evidence:** R03 dossier: "Checked in the local v0.31.0 code." R03 ledger L218 (vLLM PR #53723): "the tax is largely invariant, so it is preemption-driven rather than a config artifact", with no prefix-caching numbers.
- **Proposed replacement:** "vLLM (version 1 engine, checked at v0.31.0) recomputes a preempted request ... Its freed blocks keep their hashes and may still be in the prefix cache when it resumes.\footnote{From the vLLM source; other engines differ.} ... The share recovered this way has not been published. One engine pull request states, without numbers, that prefix caching does not change the recompute cost. A log of re-hit and recomputed tokens at each resume would settle it."
- **Severity:** unsupported

### U4. The crossover claim, and "several authors defer" draft length by batch size
- **Line 1110 to 1115:** "no paper reports the crossover as a function of model, hardware and acceptance rate~\cite{liu2025speculative,li2025eagle} ... Several authors defer draft length that follows batch size~\cite{chen2026dflash,huang2024specdec}."
- **Problem:** (a) SpecSearch (pool: `yildirim2026specsearch`) predicts a critical batch size from hardware and validates it on four GPUs. R08 dropped this candidate for that reason ("C7 crossover prediction across GPUs: SpecSearch"). The claim survives only because SpecSearch has one target, one drafter and no acceptance term. (b) Draft length that follows batch size is not deferred in general. The review describes TurboSpec, AdaSpec, FASER and SMART doing it at lines 611 and 629 to 634, and vLLM, SGLang and TensorRT-LLM ship it (R04 ledger L45, L46, L284). SpecDec++ defers "large-batchsize, long-context settings", which is broader than draft length.
- **Evidence:** https://arxiv.org/html/2611.22296: the cost model "identifies the critical batch size, beyond which compute contention diminishes the throughput benefits of speculation"; Limitations: "This study focuses on a single target model and a single diffusion-based drafter." `extraction/spec/chen2026dflash.md`: "We leave adaptive block-size scheduling to future work."
- **Proposed replacement:** "The decline with batch size is measured~\cite{liu2025speculative,li2025eagle}. One recent cost model predicts the batch size at which the gain ends from a GPU's compute and memory bandwidth, for one target and one drafter on four GPUs. No paper gives it across models, drafters and acceptance rates, and the closest latency model excludes the saturated regime~\cite{kong2026interpretable}. A sweep of batch size for several drafters and targets on two GPUs, with acceptance rate recorded, would settle it." Drop the "several authors defer" sentence, or write "DFlash leaves a block size that follows load to future work~\cite{chen2026dflash}".
- **Severity:** unsupported

### U5. "Do self-drafting and lookup drafts work in a batch?" contradicts the review
- **Line 1124 to 1127:** title and "the lookup methods report batch 1~\cite{he2023rest,luo2024turning,fu2024break}"
- **Problem:** The per-paper statements are right. The title is too broad. Line 941 to 946 says self-drafting with an evicted cache is "the one setting where speculation gains at large batch size", and the next paragraph (line 1133) cites two batched self-drafting systems. For lookup, the review's own measurement study covers n-gram drafts in vLLM across batch sizes, and SuffixDecoding has an 8-task engine test.
- **Evidence:** `extraction/spec/liu2025speculative.md`: "A measurement study in vLLM of n-gram, EAGLE, EAGLE-3, draft model and MTP speculation across workloads, model sizes and batch sizes." https://arxiv.org/abs/2610.01108: "up to 4.37x at batch size 1 and 4.76x at batch size 16". https://arxiv.org/html/2411.05894: "We evaluate and compare the end-to-end latency-throughput trade-off in SGLang". No batched layer-skip or early-exit result was found in the ledgers (R04 L13, L14; R08 L106, L107) or on arXiv.
- **Proposed replacement:** Title: "Do layer-skipping drafts work in a batch?" Body: "Layer-skipping and early-exit methods report batch 1 or no batch size~\cite{...}. Lookup drafts have engine results at larger batch sizes for n-gram matching~\cite{liu2025speculative}, but REST, Token Recycling and lookahead decoding report batch 1~\cite{...}." Then the isolation sentence from W4.
- **Severity:** unsupported

### U6. SpecVocab is not vocabulary trimming, and Shoham et al. tested function calling
- **Line 1141 to 1142:** "Trimming the draft's output vocabulary makes drafting cheaper~\cite{williams2026speculative,shoham2026balancing}."
- **Problem:** Shoham et al. fit the description. Williams et al. argue against a fixed reduced vocabulary and pick a subset at every step. The paragraph's failure case (the needed token is absent) applies to fixed trimming. It also omits that Shoham et al. evaluated function calling and found a net gain, which bears directly on the question.
- **Evidence:** https://arxiv.org/abs/2602.13836: "While this can improve throughput, it compromises speculation effectiveness when the target token is out-of-vocabulary. In this paper, we argue for vocabulary speculation as an alternative to a reduced vocabulary. We propose SpecVocab ... that selects a vocabulary subset per decoding step." https://arxiv.org/html/2603.05210 section 3.2: "Our approach yields vocabularies of just 6,521 tokens for NER and 4,380 tokens for Function Calling, representing 95% and 97% reductions". Abstract: "On domain-specific tasks, we achieve up to 16% latency reduction and 20% throughput improvement".
- **Proposed replacement:** "A draft with a fixed, trimmed output vocabulary is cheaper~\cite{shoham2026balancing}, and it fails when the target's token is outside it, which motivates choosing the subset at each step~\cite{williams2026speculative}. One study reports a net gain on function calling with a draft vocabulary of 4,380 tokens~\cite{shoham2026balancing}. When output is constrained by a tool schema, ..." (rest unchanged).
- **Severity:** unsupported

### U7. "The common causes of idle time already have published and shipped fixes"
- **Line 1149 to 1151:** "Our search found fewer open questions here than in the other topics, and we state that plainly: the common causes of idle time already have published and shipped fixes. The remaining questions are comparisons that were not run."
- **Problem:** Fair as a summary of the R09 headline ("the easy kinds of GPU underuse in LLM serving are already measured, fixed, or shipping"). Too strong for a paper, for four reasons. (1) It is the outcome of an internal search with five lenses, with "Gap confidence: medium for the kills" and no reviewer "from another model family". (2) Part of the evidence is not papers: a blog (Decode Decoded), a vendor post and pull requests. (3) R09 records what the search did not cover or left as leads: "kernel excess, about 13-14% of the step", "Memory capacity as the root cause of compute idle", and "Training-cluster and multi-node utilization. Not covered here." Those are not "comparisons that were not run". (4) R09's own headline number, "6% median SM utilization for online inference with GPU memory 94% full", shows that published fixes have not removed idle time in fleets. A fix that exists is not the same as a cause that is gone.
- **Evidence:** `/home/ubuntu/spelunking/research/R09-gpu-underutilization/dossier.md`, sections "Record and scope", "Evidence against the obvious framing" and "Leads outside this run's lenses".
- **Proposed replacement:** "We found fewer open questions here than in the other topics. For the causes of idle time that this review covers (waiting on the host between steps, prefill blocking decode, and unused capacity between models), the reviewed papers offer fixes, and several are in the engines. The questions that remain in the reviewed work are comparisons that were not run. We did not examine loss inside kernels or utilization across a fleet."
- **Severity:** unsupported

### U8. Sarathi-Serve deferred a comparison with splitting across GPUs
- **Line 1157 to 1159:** "Sarathi-Serve's authors left the comparison with splitting to future work~\cite{agrawal2024taming}."
- **Problem:** The paragraph is about splitting within one GPU. The authors deferred a comparison with disaggregation across GPUs.
- **Evidence:** `extraction/gpu/agrawal2024taming.md`: "We leave a quantitative comparison between Sarathi-Serve and disaggregation-based solutions for future work." and "No measured comparison with splitting prefill and decode across GPUs."
- **Proposed replacement:** "Sarathi-Serve's authors left a comparison with splitting across GPUs to future work~\cite{agrawal2024taming}, and the within-GPU systems came later."
- **Severity:** unsupported

### U9. MuxWise tuned its chunked-prefill baseline
- **Line 1154 to 1156:** "The single-GPU splitting methods compare against chunked prefill with a default or fixed budget, or on multi-GPU servers~\cite{gao2025duetserve,chen2025towards}"
- **Problem:** The wording hides that the question in the title has been answered for multi-GPU servers: MuxWise's baseline budget was tuned per workload. It also calls a system that runs with 8-way tensor parallelism a single-GPU method, and omits two within-GPU splitters: semi-PD (reviewed, `hong2025semi`) and Nexus (pool, `shi2025nexus`).
- **Evidence:** R09 ledger L118, https://arxiv.org/html/2504.14489v3: "We follow SARATHI-Serve's methodology to calculate the token budget for each workload prior to experiments. It is offline tuned under specific TBT targets for each model." `extraction/gpu/gao2025duetserve.md`: "The 8192 token budget of the baselines is not tuned". R09 ledger L123: one B200, "up to 8.9% improvement on GPU throughput over chunked prefill" (pull request, closed).
- **Proposed replacement:** "DuetServe, on one GPU, compares against chunked prefill with a fixed budget of 8192 tokens~\cite{gao2025duetserve}. MuxWise tunes the baseline's budget per workload but runs on servers of 8 GPUs with tensor parallelism~\cite{chen2025towards}. The adaptive chunking work has no multiplexing comparison~\cite{song2026deadline}. The missing run is one GPU, no tensor parallelism, splitting against a tuned and an adaptive budget, with goodput under a TTFT and TPOT target."
- **Severity:** unsupported

### U10. Pairs of fairness, learned ordering and preemption have been combined
- **Line 1161 to 1166:** the whole paragraph.
- **Problem:** Each cited limit is accurate (`sheng2023fairness`: "we leave an investigation on preemption as an orthogonal future work"; `fu2024efficient`: chunked prefill and splitting "not integrated"; `zhong2024distserve`: "convoy effect"). Later work the paragraph does not mention combines pairs, so the open part is the three together. No measurement is stated.
- **Evidence:** https://arxiv.org/abs/2410.01035 (TRAIL): "a prediction-based SRPT variant with limited preemption designed to account for memory overhead in LLM systems". https://arxiv.org/abs/2411.18424 (FastSwitch, pool `shen2024fastswitch`): "the preemption-based scheduling policy dynamically adjusts the priority of each request to maintain balance". R01 ledger L79 (Equinox, pool `wei2025equinox`): "Fair scheduling with user and operator counters using predicted tokens and latency."
- **Proposed replacement:** Keep the three sentences, then add: "Later systems combine two at a time: predicted length with limited preemption, and fairness with preemption. No system we found has all three with chunked prefill. A test would run one trace under each pair and under all three, and report per-client service, TTFT and TPOT."
- **Severity:** unsupported

### U11. The three differences of unified-memory machines carry no source
- **Line 1175 to 1178:** "memory bandwidth is lower, there is no transfer between host and GPU memory to hide or avoid, and the cache competes with the operating system for the same memory"
- **Problem:** Each is accurate. None is supported by a citation, and `bergach2026when` supports none of them directly.
  - Lower bandwidth: true. The paper's own machine measures 133.4 GB/s (line 163) against a few TB/s for an H100 (my figure from memory, not checked against a source). Supported in the pool by Fonal et al. ("high-bandwidth GPUs" against "consumer-grade unified memory").
  - No host-to-GPU transfer: true for host memory. A transfer to disk remains. Supported by mzCache.
  - Competes with the operating system: true, and with other applications. Supported by mzCache and SiliconBench.
- **Evidence:** https://arxiv.org/abs/2609.01338: "memory pressure, forcing LLM memory (model weights and KV cache) to be evicted by the operating system", and it "leverages the unified memory of mobile SoCs to enable zero-wait inference on the GPU with concurrent CPU-side restoration". https://arxiv.org/abs/2609.19169: "two stacks complete every request while memory use approaches physical capacity and throughput declines". https://arxiv.org/abs/2604.16368: "both models are memory-bandwidth bound".
- **Proposed replacement:** "memory bandwidth is lower (133~GB/s on our machine, against several TB/s on a data-center GPU), there is no transfer between host and GPU memory to hide or avoid, and the cache competes with the operating system and other applications for the same memory", with citations to `yu2026mzcache` and `zhang2026siliconbench` from the pool.
- **Severity:** unsupported

### U12. One reviewed paper, but the two questions have published partial answers
- **Line 1178 to 1186:** "The reviewed set has one paper on this class ... Two questions follow."
- **Problem:** The count is right. `bergach2026when` is the only unified-memory entry in `extraction/*-core.tsv`, and other notes mention unified memory only as a limit. The description of that paper is accurate (abstract: "We show it is inverted on Apple Silicon's unified memory"; faster than fp16 by 3 to 8% for Gemma-3 1B and by 0.7 to 2.6% for Qwen2.5-1.5B up to 1K, on an M1). But the pool holds at least eight more papers on this class, and two address the questions directly. Presenting the questions as following from one paper overstates the gap.
- **Evidence:** https://arxiv.org/abs/2610.31479 (pool `yemets2026evaluating`): "We evaluate four optimization families: KV-cache pruning, speculative decoding, ported GPU kernels, and post-training quantization. Experiments span four Apple machines under a common single-request decode workload ... KV-cache pruning can reach up to 1.75 times end-to-end throughput on Apple ... all evaluated speculative decoding methods reduce throughput on Apple". https://arxiv.org/abs/2601.19139 (pool `barrios2026native`): "continuous batching that scales to 4.3x aggregate throughput at 16 concurrent requests". https://arxiv.org/abs/2609.19169 (pool `zhang2026siliconbench`): "vllm-metal alone more than doubles throughput on both workloads from concurrency 1 to 16". Also `chordiya2026lossless`, `fonal2026cross`, `yu2026mzcache`, `mohite2026fusionml`.
- **Proposed replacement:** "The reviewed set has one paper on this class ...~\cite{bergach2026when}. Outside it, one study ported four kinds of optimization to Apple machines at batch 1 and found that eviction helped and every speculative method it tried lost, and two benchmarks report throughput for 1 to 16 concurrent requests. Two questions remain. Which of this review's conclusions about batch size, prefix reuse and scheduling hold there above batch 1? And how does the step budget change with batch size on such a machine?"
- **Severity:** unsupported

### U13. Premise of the first unified-memory question
- **Line 1182 to 1184:** "when the weights matmul runs at the memory's limit from batch 1"
- **Problem:** This does not set unified memory apart. Line 726 to 729 says an H100 also "stays limited by memory bandwidth" at small batch, up to batch 25 to 49. What Table 1 shows is different: the step is already close to the weight-read floor at batch 1 (17.6 ms against a 17.0 ms floor, per the R03 dossier), on one model and one machine.
- **Evidence:** main.tex line 728: "Dense decode stays limited by memory bandwidth only up to a batch size of 25 to 49". R03 dossier: "1k decode step: 17.6 ms weights matmul".
- **Proposed replacement:** "when a step is already close to the weight-read floor at batch 1 and memory bandwidth is more than ten times lower"
- **Severity:** unsupported

## Minor

### M1. The introduction promises a measurement for every item
- **Line 1071 to 1072:** "For each we say what is known and what measurement would settle it."
- **Problem:** Only K1, K2, S2, S4 and S5 state one.
- **Proposed replacement:** Add one sentence to each remaining item (drafts are in W and U above), or write "For each we say what is known and, where we can, what measurement would settle it."
- **Severity:** minor

### M2. LRU gap at small capacity is understated
- **Line 1101 to 1103:** "least-recently-used order is within a point of the best policy, but the differences grow at the smallest capacity tested, 24~GiB"
- **Problem:** The gap is not limited to 24 GiB. Same issue as W2 in `review/kv.md`.
- **Evidence:** https://arxiv.org/html/2609.28870: "At 24 GiB, LRU does not lead on any trace ... LRU catches up only at 60-462 GiB, compared with 37 GiB on FreeInference Trace."
- **Proposed replacement:** "At 1~TiB, least-recently-used order is within half a point of the best online policy. At 24~GiB, the smallest capacity tested, it leads on no trace, and on some traces it catches up only at 60 to 462~GiB~\cite{liu2026when}. On-device stores, and stores on 24~GB GPUs, are smaller than that. A replay of the same traces at 4 to 16~GiB would show whether the gap keeps growing."
- **Severity:** minor

### M3. The tail-aware sentence does not bear on capacity
- **Line 1104 to 1105:** "tail-aware eviction has been tested on one storage layer only~\cite{zhang2025tail}"
- **Problem:** Accurate ("single storage layer only" is a stated limit), but the question is about capacity, not tiers. KVFlow, which the review cites, is the relevant result: a workflow-aware order beats LRU on one 24 GB GPU.
- **Proposed replacement:** Move it to a sentence of its own or drop it. Add: "On one 24~GB GPU, an order that follows the agent workflow already beats least-recently-used~\cite{pan2025kvflow}."
- **Severity:** minor

### M4. "The controllers ... ignore the memory"
- **Line 1118 to 1119:** "The controllers budget compute per step and ignore the memory the draft and its cache take from the pool."
- **Problem:** A finding stated without scope. SpecSearch's search does count draft memory.
- **Proposed replacement:** "The controllers we reviewed budget compute per step and do not count ..."
- **Severity:** minor

### M5. The three-level design is the SparseSpec authors' own proposal
- **Line 1133 to 1137:** "For long reasoning outputs, recent systems let the model draft with sparse attention and verify with full attention~\cite{zhao2025accelerating,ziashahabi2026aspire}. A multi-token prediction head could draft several tokens per sparse pass, giving three levels."
- **Problem:** Both descriptions are confirmed. SparseSpec: "a speculative decoding framework that reuses the same model as the draft and target models (i.e., self-speculation) ... a novel sparse attention mechanism, PillarAttn, as the draft model". ASPIRE: "drafting tokens with sparse attention and verifying them with full attention". Two details: ASPIRE targets long context as well as reasoning, and the three-level idea should be credited.
- **Evidence:** https://arxiv.org/html/2512.01278, discussion: "SparseSpec can be combined with other lightweight drafting methods, including EAGLE3 and MTP, into a hierarchical speculation approach as proposed in TriForce ... MTP is used to draft [k1] tokens at once, which are verified by PillarAttn into a buffer".
- **Proposed replacement:** "For long outputs and long contexts, recent systems ... The SparseSpec authors propose adding a multi-token prediction head that drafts several tokens per sparse pass, giving three levels~\cite{zhao2025accelerating}."
- **Severity:** minor

### M6. "the published account"
- **Line 1184 to 1186:** "given that the published account of the bandwidth-limited regime is for one data-center GPU~\cite{siavashi2026dissecting}"
- **Problem:** The paper is on one H100 NVL, as stated. It is not the only account: SpecSearch fits a bandwidth and compute model on four GPUs, including a desktop RTX 5090.
- **Proposed replacement:** "given that the account we reviewed of the bandwidth-limited regime is for one data-center GPU"
- **Severity:** minor

### M7. Sentences that read as findings (task item 8)
- Line 1086 to 1087 (see U2), 1096 to 1097 (see U3), 1118 to 1119 (see M4), 1150 to 1151 (see U7), 1176 to 1178 (see U11), 1183 (see U13).
- Line 1150: "and we state that plainly" is filler. Delete.
- Paragraphs K4, G2 and G3 list facts about papers and never state the question beyond the title. Each needs one sentence that says what is not known.
- **Severity:** minor

### M8. Conclusion repeats two claims this report disputes
- **Line 1205 to 1209 (outside the section):** "what happens when eviction runs inside a paged engine, when a draft's memory is counted against batch size ... Each can be settled by measurement on a single GPU."
- **Problem:** Follows from W1 and W3. Both now have published measurements.
- **Severity:** minor

### M9. LaTeX and style
- No em dashes, en dashes or non-ASCII characters in lines 1066 to 1187.
- All 35 cite keys in the section resolve in `refs.bib`. `\ref{tab:budget}` and `\label{sec:open}` resolve.
- Line 1181 relies on Table 1, whose footnote at line 162 still reads "TODO: confirm chip and memory size (the skeleton says M5)". Line 395 says "Apple M1" for the cited paper and line 1175 says "recent laptops". An M1 is from 2020.
- Line 1175: "Machines with unified memory, such as recent laptops" is loose. Suggest "such as Apple Silicon laptops".
- **Severity:** minor

## Citation check summary (task item 4)

Confirmed as written: `gao2025rethinking` (with the caveat in W1), `jegou2026kvzap` ("was not explored here"), `kwon2023efficient`, `liu2025speculative`, `li2025eagle`, `kong2026interpretable` ("is not intended to describe the saturation boundary"), `chen2026dflash`, `li2025nightjar`, `zhang2023draft`, `elhoushi2024layerskip`, `liu2024kangaroo`, `he2023rest`, `luo2024turning`, `fu2024break`, `oliaro2024suffixdecoding` (for that paper), `song2024early`, `zhao2025accelerating`, `ziashahabi2026aspire`, `shoham2026balancing`, `gao2025duetserve`, `song2026deadline`, `sheng2023fairness`, `fu2024efficient`, `zhong2024distserve`, `duan2024muxserve`, `yu2025prism`, `bergach2026when`, `siavashi2026dissecting`.

Not as written: `liu2026when` and `wang2025kvcache` at line 1088 (U1), `liu2026when` at line 1101 to 1103 (W5, M2), `huang2024specdec` at line 1115 (U4), `williams2026speculative` (U6), `chen2025towards` (U9), `agrawal2024taming` (U8), `zhang2025tail` (accurate but off topic, M3).

The four papers cited only here, fetched from arXiv:
- `zhao2025accelerating` (2512.01278): sparse-attention self-drafting with full-attention verification. Confirmed.
- `ziashahabi2026aspire` (2609.17943): same, with a per-request schedule in a batch. Confirmed.
- `shoham2026balancing` (2603.05210): fixed draft vocabulary trimming. Confirmed. It also tests function calling.
- `williams2026speculative` (2602.13836): per-step vocabulary selection, presented as an alternative to trimming. The description does not fit (U6).

## Could not verify

- No LaTeX compiler is installed, so the section was not compiled. LaTeX checks are by text search only.
- `yemets2026evaluating` (2610.31479): the arXiv HTML page was not available. Checked from the abstract only.
- Read from the abstract only, not the full text: KV-Compress, RoCoKV, 2607.05399, TRAIL, FastSwitch, Equinox, Elvinger et al., vllm-mlx, Windowed-MTP, HiDraft, DFly2, mzCache, Ao et al., CONCUR. Which engine ThinKV's throughput numbers come from was taken from line 377 and the note, not rechecked.
- Whether DuetServe's and Nexus's baselines used a tuned budget was taken from the R09 ledger and the notes. Nexus's HTML says only "The maximum batch size and chunk size for prefill of Nexus are same as those of vLLM."
- K3: the vLLM block behavior rests on the R03 code reading of v0.31.0. I did not reread the source. GitHub pull requests and issues named in the ledgers (vLLM #53723, SGLang #23239, TensorRT-LLM #9020) were not refetched.
- "No batched layer-skip or early-exit result exists" (S3) and the three `holds` verdicts rest on the ledgers plus about 15 arXiv API queries. A negative search is not proof.
- SpecMem's leakage percentage and the SpecSearch capacity ratio did not survive HTML-to-text conversion. The R08 ledger gives the ratio as 0.73x on an RTX 5090.
- arXiv searches were by abstract keywords for 2025 and 2026. Non-arXiv venues were not searched.
