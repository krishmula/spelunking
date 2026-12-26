# Pass-2 source verification

Checked 2026-12-02. Ledger rows are in `verified.tsv` (L1901 to L1942). Reviewers: O = opus-5-5, G = gpt-6-1-sol, F = fable-5-1.

## Per URL

- L1901 (F) PreemptBench, decode caps change the workload on one H200. CONFIRMED.
- L1902 (O) LLM-42 SOSP PDF, SGLang deterministic MoE not deterministic, Qwen3-30B-A3B TP-4. CONFIRMED.
- L1903 (G) Edge offloading 2021, feedback-based offloading is old. CONFIRMED.
- L1904 (F) ThinKV: batch 13 / 297.5 vs 290 / 4688.4, 15.8x, quote on larger batches. CONFIRMED. The numbers are in the v2 HTML full text, not on the abstract page.
- L1905 (O, F) ReasonAlloc: max batch 4 at 8K to 2 at 16K, 39.66 tok/s, on a 24 GB GPU. CONFIRMED. The GPU is an RTX 4090, and the numbers are in the HTML full text.
- L1906 (O) AbridgeKV: 3.5x smaller cache, saturated H100 3.2x faster. CONFIRMED. (F) 1.05x, 1.38x and 2.43x at batch 1, 8 and 32, 3.54x smaller. CONFIRMED (full text).
- L1907 (F) One-sided NVLink MoE comm is 1.2-3.0x faster than DeepEP, Sentinel pushes partials when ready, "so invariance costs something". PARTLY. The real title is "One-Sided Expert-Parallel All-to-All for Mixture-of-Experts Inference over NVLink". The numbers and the Sentinel quote are confirmed. The paper never discusses ordering or determinism, so the cost to invariance is the reviewer's inference.
- L1908 (F) HyperFlexis says it does not decide colocated vs disaggregated or handle switching. PARTLY. The claim is confirmed, but the v3 page title is "HFX: Joint Design of Algorithms and Systems for Multi-SLO Serving and Fast Scaling".
- L1909 (F) Dual-pool routing: 8192 short pool, no OOM or preemption, 47.3‰ to 8.7‰. CONFIRMED (90% aggregate load).
- L1910 (O) Grammar-as-a-Drafter: plain requests pay +7-42% TPOT in shared batches. CONFIRMED. The paper names the cause: any batch with a structured request runs synchronously.
- L1911 (F) The AWS Neuron root URL shows the per-stage bitmask budget. NOT SUPPORTED at this URL. The root is the docs landing page. The table is on the v2.34.0 page (L1912).
- L1912 (G, F) AWS Neuron SO page: "virtually no per-token overhead", 0.12 / 0.24 / ~0 / ~0.4 ms. CONFIRMED. The step is about 750 ms/token (Llama-3-8B TP8), which matches G's caveat.
- L1913 (G) Consistent hashing with bounded loads, AAAI-21. CONFIRMED.
- L1914 (O) Dynamo Router Operations: the bounded publisher queue drops the newest event, so replicas can disagree. CONFIRMED.
- L1915 (G) ModServe DOI failed. CONFIRMED that the ACM page returns 403. Exa metadata identifies it as ModServe, SoCC 2025. G cited no claim from it.
- L1916 (G) LMCache #5932: "Dynamo/llm-d SGLang host-tier routing cannot see LMCache at all". CONFIRMED. The issue is open and was re-checked on 2026-11-23.
- L1917 (F) Dynamo DEP #8261, the r = T_e(1-hit)/T_p signal, a comment by Spycsh, PR #8437 implements the encode planner. PARTLY. The formula is in a 2026-06-09 comment by sihancx, not Spycsh. The issue is closed as completed (2026-10-13), not open. PR #8437 is not mentioned on the page.
- L1918 (F) Dynamo v1.7.0 removes power-of-two (#17899), and 1.8 defaults to dynamo-two-tier-cost-fn. PARTLY. Both facts are confirmed. "Load tier first, then cache tier; ported from SGLang cache_aware_zmq" is not in the release notes.
- L1919 (G) DeepInfer ships batch-invariant inference and deterministic sampling. CONFIRMED.
- L1920 (G) llgtrt: overhead "comes mostly from apply masking kernels", typically 1-3%. CONFIRMED.
- L1921 (O, F) llm-d precise-prefix guide: the router is a single replica, and active-active replicas would see half the load. CONFIRMED. The quote is in guides/precise-prefix-cache-routing/README.md. (G) cited this URL only alongside L1922.
- L1922 (G) llm-d-router release notes: llm-d.ai/v1, cross-replica config, predicted vs delivered prefix metrics. CONFIRMED.
- L1923 (O) Ray PR #65010: herding across KV-aware ingress replicas, quote on TTFT, merged fix. CONFIRMED. Merged 2026-08-01. The fix is atomic select_and_reserve plus best-effort broadcast to peer ingress replicas, which is eventually consistent. The only shown evidence is a more even spread over 8 replicas and lower p50 TTFT, with no hit-rate or p99 numbers. That matches O's "does not prove".
- L1924 (G) Kimi-K3 recipe: "Acceptance thins at large batch", spec x EP x DP validated only at EP8 x DP2. CONFIRMED.
- L1925 (O) vLLM #49013: the OMP_NUM_THREADS workaround, and stock v0.28.0 at 987 s vs 495 s with the patch on 2026-09-11. CONFIRMED. O's note that L1707 (#62442) has the wrong URL: NOT SUPPORTED. #62442 is a separate open follow-up titled "... not fixed by #49919", so L1707 is a different issue, not a misfiled #49013. (F) closed 2026-07-18, the 12.6 MB tensor, concurrency-gated, OMP=12 gives 1.07 s / 738 tok/s. PARTLY. The quotes and numbers are confirmed, but 2026-07-18 is the creation date. The issue closed on 2026-08-04.
- L1926 (F) PR #21862: parallel fill above 128 requests, 92 to 148 req/s. CONFIRMED (merged 2025-08-06).
- L1927 (F) PR #24300: overlap grammar_bitmask in gpu_runner, +31.5% req/s, closed and needs rebase. CONFIRMED. Closed unmerged after a merge-conflict notice.
- L1928 (F) PR #49780: closed and superseded, parity 1.07 s vs 1.11 s, 115 to 740 tok/s on B300, so "staging alone accounted for the whole gap". PARTLY. The numbers are confirmed. The parity was measured on a 12-CPU cgroup-quota host, and the PR was closed in favor of #49919 (thread contention). The whole gap therefore cannot be attributed to staging alone.
- L1929 (G) PR #49919 is a merged host-thread fix that identifies OpenMP contention as the cause. PARTLY. The PR was merged 2026-08-04 and says "Fixes #49013". The #49013 reporter said on 2026-09-11 that the fix did not help ("the thread oversubscription was a much smaller problem"), and the open issue #62442 says "not fixed by #49919". (F) The root cause was fixed upstream before the thesis would start. NOT SUPPORTED, for the same reason.
- L1930 (O) PR #61456: fill is about 25% of the step at batch 64 with guidance, and parallel fill cuts it 62%. Merge status not shown. CONFIRMED. The PR is open with merge conflicts. (F) 15.2% faster at batch 64, 24.9% to 11.2%, batch 1-4 unchanged. CONFIRMED.
- L1931 (F) LMSYS DeepSeek-V4-Pro on H20: DP16-EP16 is 3.6-20% higher per GPU than DP32-EP32 at 16/32 requests per rank "with MTP", with no no-MTP table. PARTLY. The index rendered empty. The post (lmsys.org/blog/2026-08-19-deepseek-v4-pro-engine-optimization-h20/) confirms 3.6-20%, but that comparison (Fig. 18, C.4 vs C.5) uses DSpark drafting, not MTP. The MTP tables C.1 and C.2 are DP32-EP32 only.
- L1932 (G) Delethink OpenReview PDF failed with a verification challenge. FETCH FAILED (also failed through Exa). G cited it only as a failure.
- L1933 (O) POFE: the simulator predicts goodput 21 to 14 to 7 req/s as output length doubles. CONFIRMED (simulated).
- L1934 (O) ElasticMM NeurIPS PDF: "reactive scaling mechanism". CONFIRMED.
- L1935 (O) ROCm MTP blog: speedup falls with concurrency, 2.11x to 1.25x on 8 MI300X. CONFIRMED (TP8, no EP).
- L1936 (F) The Serving Stack: Zipf hot prefixes on 8 replicas, llm-d 0.94 cached but 3.18/2.99 vs 3.35 req/s, 31-32.5% on one replica, Mooncake trace "router did not matter". CONFIRMED through the post at theservingstack.com/prefix-aware-routing. The root URL does not show it. The 8 replicas are simulated (llm-d-inference-sim).
- L1937 (O, F) vllm.ai/blog. F cites it for the bitwise-RL post: CONFIRMED (see L1938). F cites it for the GB300 R1 MTP post ("<=256", sign flip, ISL=2k/OSL=64 worse at both ends): CONFIRMED through vllm.ai/blog/2026-02-13-gb300-deepseek. The index itself does not carry the quote.
- L1938 (O, F) vLLM consistency blog: DP8/EP8 consistent decode started 33% slower, about 83% from non-overlappable LL comm, then 3.2% faster (16834 vs 16313), 91.3% rollout throughput, EP merge local in FP32 slot order, 86 serial all-to-alls, TP>1 not supported yet. CONFIRMED. The blog says "LL communication". The DeepEP attribution is the reviewers' reading. The 3.2% result came after matching transport to the baseline's MNNVL on GB200, so O's caveat about H100 transport stands.
- L1939 (F) V4.1-Flash wide-EP blog: "KV capacity rarely limits batch size", draft comm offsets wide-EP gains at DEP32. CONFIRMED. Figure 2's "fixed 3.25 accepted tokens per step" was not found, so that detail is NOT SUPPORTED. The page has no no-draft comparison, as F says.
- L1940 (O) LMSYS H20 R1: "EP16 pulls ahead of EP32" at batch 16 and above, 675 to 554 tok/s at BS=32. PARTLY. Both quotes are on the page. The page lists the same MTP settings for both numbers, so the config behind 554 tok/s is unclear.
- L1941 (G) H100 page: 80GB SXM, 900GB/s NVLink. CONFIRMED.
- L1942 (G) Berkeley TR 2015-229: "independent of the order of summation", 6-word accumulator. CONFIRMED (7n additions).

## Claims without a URL in the list (checked, no ledger row)

- Resonator (F, C13'): CONFIRMED. The ISCA 2026 paper "Symbiotic MLLM Serving" (eprints.whiterose.ac.uk/id/eprint/247428) has the runtime DP/TP plan quote and zero-overhead switching. Its authors are at ICT CAS and other institutions. The figures "TTFT up to 5.1x, throughput up to 3.4x" were not seen.
- TriInfer (F, C13'): PARTLY. Both quotes are in the MLSys 2026 PDF (proceedings.mlsys.org .../f068c655...-Paper-Conference.pdf). The abstract says "up to 3.7x", not 2.4x. F also says it gives no online drift handling, but the paper reruns its search when it detects a workload shift. O's reading ("reruns its planner on detected workload shift") is right.
- CoEncode (F, C13'): PARTLY. The SC26 poster confirms "monitors each tenant's visual-token arrival rate" and the smallest-share rule. "Runtime adaptation to workload demand" is listed as ongoing work, so online re-sharing is not shown.
- Cohere TP sweep (F, C12', ledger L1811, arxiv.org/html/2610.38981): CONFIRMED. The quote on TP and precision raising target efficiency is there, with Qwen3-30B TE 0.630 / 0.697 / 0.818 / 0.860, L2 reuse, and a KV-limited batch of 24 in the 32k test.
