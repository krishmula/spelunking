# R16 economics and energy

## Decision

Accounting for unsuccessful attempts, choosing models by task length, and pricing incremental retries already have direct precedents (L6001–L6003). An open question within this sample is whether a live service can decide between another reasoning step, a fresh attempt, repair and stopping under shared load when verification is fallible. No priority claim follows from this search.

For a one-year thesis, narrow this to a publicly checkable, reversible workload with a fixed arrival mix and deadline. Compare fixed caps, difficulty-aware allocation and a policy that uses only information available at the decision. Include a single-attempt baseline. Require a minimum verified success rate in each difficulty group. A policy that drops hard requests can lower pooled cost while helping fewer people (L6003, L6006, L6011). A broader program would need field evidence on human review, repeated external actions and recovery costs (L6004, L6007, L6009, L6013).

## What to account for

- Count every submitted task once. Report admitted, rejected, finished, verified correct and on-time correct separately. Divide all attributable joules by on-time verified successes, with the same calculation separately for money. Mark zero-success ratios undefined. Keep total spend, coverage and success per submission visible. L6001 pp9–10 shows why termination and correctness need separate counters.
- For two policies on the same demand, price added wins as the difference in total cost divided by the difference in verified wins, only for positive gains. L6003 pp4–7 gives $1.32 pooled vs $10.14 marginal at cap four. Static retries select harder remaining tasks. Repair changes the state and may invalidate replay. L6012 screens repeated reliability, a different question from succeeding at least once.
- Specify board, chip or host boundaries, idle handling and time window. Record routing, probes, verification, tool work, waiting and cancellation separately where observable. Count shared work once at service level. Keep unmetered remote work explicit. GPU-board samples in L6002 and idle-corrected measurements in L6001 and L6008 cannot be pooled. L6010 p2 shows why a fixed joules-per-token conversion can fail.
- Separate fixed setup from marginal usage at the expected volume (L6005). Distinguish model prices, energy, elapsed time and active human minutes. L6009 measures adoption of evaluation methods. L6004 measures time under randomized access. L6013 explains why parallel work and selection complicate extrapolation.
- Use independent final-state checks and audit false positives (L6007, L6012). Preserve failures, partial progress and external effects even when a retry wins. Stable answers can still be wrong (L6006). Offline routing tables cannot identify runtime queue interactions or unseen continuations (L6008).

## Search log, 2026-12-26

Independent web discovery and direct PDF retrieval. No earlier R records consulted. Selected studies with explicit denominators, controls, negative outcomes or deployment evidence. Search results served only as leads. Page numbers in the matrix count PDF pages from one. Dates refer to the arXiv version stamp. Artifact descriptions come from the papers, with no reproduction or independent artifact validation.

| Search terms and follow-up | Opened evidence |
|---|---|
| agentic energy joules per successful task inference, energy per correct answer reasoning, reasoning joules overthinking | L6001, L6002, L6008, L6010. The last two exact-phrase searches added no usable direct matches. |
| agent failures benchmark economics reliability retries cost, agent benchmarks cost Pareto AI agents that matter | L6003, L6005, L6007, L6012 |
| reasoning adaptive budget inference cost quality diminishing returns, test-time allocation follow-up | L6006, L6011 |
| real world negative developer productivity METR RCT, agents production failures cost survey | L6004, L6009, L6013 |

L6001–L6010 received targeted methods, results and limitations review. L6011 (Snell et al.) and L6012 (Yao et al.) are p1 abstract screens only. L6013 is the original METR web update, opening paragraphs on recruitment and estimates. Quote locations in ID order are p9 §7.3, p32 H2, p7 conclusion, p8 §3, p23 Table A3, p6 Limitations, p8 Insight 3, p2 tournament description, p8 evaluation methods, p2 case study, p1 abstract, p1 abstract and the METR opening summary.

## Limits

This targeted sample favors public English-language preprints and checkable tasks. It cannot establish current deployment savings, production incident rates, facility energy, or willingness to pay for added wins. The strongest field counterexample concerns experienced developers with early-2025 tools. The later estimates span zero and recruitment changed (L6004, L6013). Synthetic prefix fits (L6002), forced timeouts (L6001), recorded retry orderings (L6003) and offline routing (L6008) answer different questions. None by itself estimates the causal effect of changing a shared serving policy. No experiments were run.
