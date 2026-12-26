# When new requests hide useful feedback

25 December 2026 · R12 · T-02 · MEASURE-FIRST · Low confidence in a distinct public gap

**No thesis winner yet.** C1 is the best first measurement. A real serving engine deliberately discards a batch's progress observation when even one request has no previous draft. The omission is verified. How often it changes a decision, and whether those decisions hurt anyone, remain unknown.

## Record and scope

Speculative decoding optimization, all 17 catalog lenses plus distributional fidelity, selective observation, experimental comparability, task completion and economic accounting. [Constraints and history](constraints.md) records lens names, prior R and E findings and hardware. One year is a planning assumption. No experiments ran.

|Use this record for|Start here|
|---|---|
|Understanding the field|[Landscape and reading order](landscape.md), [cross-paper synthesis](synthesis.md)|
|Finding a paper|[Catalog](catalog.tsv), [source ledger](ledger.tsv), [coverage and counting](coverage.md)|
|Checking a result|[Evaluation matrix](matrix.tsv), [limitations and future work](limitations.tsv), [evidence aliases](frontier/aliases.tsv)|
|Choosing a direction|[All 20 cards and exclusions](candidates.md), [independent review](pass2/review.md), [decisions](decisions.tsv)|
|Planning validation|[Three proposals](proposals.md), [learning notes](learning.md)|

The discovery index contains 958 works, including adjacent and unscreened material. Of 140 screened works, 27 received targeted substantive reviews. The ledger has 198 source pages. Unscreened titles carry no novelty weight.

## Summary

When new requests arrive, they have no past draft to evaluate. Treating their mandatory token as a failed guess would unfairly penalize speculation. LightSpec instead skips feedback for the whole mixed batch [L14][L228]. This also removes real evidence about continuing requests. If arrivals are staggered, a busy service might keep using figures from an earlier workload. First determine whether different feedback would actually change a decision. Then measure useful completions, including those of unrelated requests.

The distinction matters outside C1. At batch 32 on Llama 3.3 70B, two methods with the same mean acceptance length of 2.44 produced 1.60× and 1.90× speedups [L7] Table 1. In a different study, a 21-node tree that won at batch 1 fell below ordinary generation at batch 64 [L210] Fig 2. Yet a compressed long-context draft reached 2.51× for decode at 100k prompt, batch 41 [L202] Table 2. The competing use of the same device time changes with context, kernel path, load and the admission policy. None of these ratios establishes deadline goodput.

## Research question

Can the age and selection of progress observations predict when a joint draft and verification controller will lose at least 5% of useful goodput under changing arrivals, compared with incumbent-only updates, key expiry and per-request calibration, while preserving the target distribution and class tails?

The mechanism answer is no if simple corrections exhaust the opportunity. The measurement answer can still be useful if a reproducible boundary predicts when the simpler policy is sufficient on held-out data.

## Background

For every step, the planner chooses how much existing draft to verify and how far to draft next. It profiles execution costs separately from progress. Progress is indexed by active requests, verified positions and the depth that produced the proposals. An observed key takes precedence over a shared survival estimate. That estimate learns only when every proposed depth was exposed. A mixed batch skips both updates. With no observations at all the planner initially retains the available pool and maximum draft depth [L14] Appendix B, [L228] lines 102–117, 177–190, 253–277 and 323–325. The [regression test](https://github.com/ModelTC/LightLLM/blob/defeccc729d5870bdfaaec45c236e053714cee5e/unit_tests/server/router/model_infer/mtp_speculative/test_planner.py#L897-L919) [L229] checks the behavior. The branch matters [L230]. Other implementations need not use this rule.

## What prior work already answers

|Work|Established|Residual question|
|---|---|---|
|LightSpec [L14]|§4.3 changes load and prompt mix over 200 seconds. Appendix B documents skipped feedback|Does grouping admissions matter independently of the mean load and mix?|
|TableTune [L18]|Exploration and prior decay recover much of a stale table's loss in selected cases|Does a previously observed exact key hide changed evidence despite a good fallback?|
|APEX [L410]|Learns rejection hazards for right-censored blocks|What if observed outcomes never reach the learner?|
|vLLM [L52][L59][L60], SGLang [L3]|Per-position calibration, pooled confidence and batch-conditioned adaptation are available alternatives|Does the simpler substitute remove the problem at matched execution cost?|
|Cadence [L38]|An extra verification can slow a bystander. The deterministic and default paths differ|Which admission-driven errors persist after shared-step costs are held fixed?|

## The gap

I did not find a public comparison that isolates admission-dependent loss of otherwise observed outcomes, holds action costs and exposure fixed, and then tests whether the decision error survives closed-loop service against per-position alternatives. This is a bounded search result. A patch to one planner or a new moving average is insufficient.

## Why now

A documented rule, an implementation and a regression test make the causal comparison practical. The alternative mask is also visible in production code [L59]. This changes the question from R05-C9′, which concerned one tenant steering a shared controller. The proposed effect can happen with one tenant and unchanged marginal demand.

## Hypotheses

1. Holding occupied slots and total admissions constant, staggered arrivals prolong use of a stale key more than grouped arrivals.
2. Load alone will not predict loss. The stale estimate must cross a decision boundary. Regions where every legal action has similar cost should show little effect.
3. Incumbent-only updates should fix easy cases. Any residual must survive exact-key expiry, per-position feedback, cost refresh and a kernel-path control.

## Evidence against

All four reviewers found strong substitutes. APEX addresses censored prefixes. vLLM already excludes non-observations at individual positions. The original rule protects an aggregate with specific semantics. New requests may already arrive in groups, and active keys may recur frequently enough. Real incidence and meaningful upside remain open. See the [review rulings](pass2/review.md).

## Experiments already run

None for R12. E07's apparent winner depended on the Metal attention path. E04's scripted cache result weakened on the E06 trace. Both motivate controls, neither measures C1. No earlier E result is being promoted.

## Validation plan

Audit [L231] for action support and [L31] for timing. Test two slots and two actions before a broad sweep. If full information cannot change actions, stop. If unsupported counterfactuals dominate, obtain paired traces. GO requires a lower paired bound above 5% useful goodput improvement in two held-out families, exactness, at most 2% class p99 regression and independent transfer. PIVOT if a simple correction accounts for at least 90% of the recoverable loss. KILL with a defensible under-5% ceiling or a cost-only explanation. These are heuristics. [Full protocol](proposals.md) distinguishes replay ceilings from service results.

## Compute requirements

Local M5 with 16 GiB can inspect profiles. R09 records variable Colab access. A live claim needs a compatible GPU. Request one H200 141 GB [L42] on a 256 GiB host, no network requirement, roughly 30 GPU-hours for the initial paired grid before extra controls. A smaller model on a compatible single GPU can test causality but cannot establish the high-load boundary. Access unconfirmed.

## Learning before implementation

Follow [the reading route](landscape.md#reading-route) and [work through one mixed batch](learning.md). Keep verified progress, actual emitted tokens and completed tasks separate.

## Evaluation plan

Start with Qwen3-8B EAGLE-3 on pinned LightLLM, then Qwen3-14B DFlash. Hold cost and kernel paths fixed for causal comparisons and report native best configurations separately. Evaluate code, math and chat with natural stopping, arrival replay and matched stress controls. Report class-specific TTFT, TPOT, queueing, completion, cancellations, exactness, memory and cost per successful request. See [proposals](proposals.md) for the access plan and stopping rules.

## Plan

Month 1, screen support and realistic incidence. Months 2–3, reproduce the controller and strongest simple correction. Stop at equivalence. Months 4–6, separate cost, feedback and queue effects. Months 7–9, transfer to a second implementation or restrict the claim. Months 10–12, release permitted traces, replay code and a paper only if the decision boundary generalizes.

## Risks and threats

A live planner change could remove the rule. Pin the old commit and verify the current one before investing. Unsupported counterfactuals require new traces. A synthetic-only result is insufficient. If access fails, preserve the measurement protocol and leave the service question open.

## Candidates considered

|Recommendation|Judgment|
|---|---|
|Best overall|No defensible winner. C1 is the first question to falsify|
|Current hardware|C1 profile audit and bounded replay only|
|Measurement|C1, if the effect survives simple masking|
|Larger hardware|C3, only after confirming a shared path and a real placement choice [L15][L40]|
|High risk, high reward|No independent winner. C3 has the largest potential reach. C2 requires a quality-preserving win and evidence of mixed use [L16][L37]|

C2 tests relaxed output length against bystander deadlines. C3 tests joint transfer readiness against affinity and stage-aware queues. Neither should displace C1 without the stated prerequisites. [C4–C20](candidates.md#screened-out-before-the-panel) failed prior-art or premise checks, including generic adaptive depth, pooled drafts, state rollback, agent retrieval and energy accounting.

## References

[Primary sources cited above](references.md) gives authors where available, dates, titles and direct links. [Ledger](ledger.tsv) records the passage, scope and counterclaim for every ID. [Catalog](catalog.tsv) connects versions and independent screens.
