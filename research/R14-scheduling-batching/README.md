# R14 • Inference scheduling and batching

**No thesis winner yet.** Of eight candidates, seven have direct prior work or insufficient incremental scope. One low-confidence measurement question remains. Can someone choosing a scheduler from a public trace tell when missing workflow dependencies would change the choice? The first constraint is access to real workflows with known dependencies. No experiment was run.

## Decisions

|Recommendation|Judgment|
|---|---|
|Overall|Withhold. No measured headroom and no confirmed ground-truth cohort.|
|Current hardware|C1's graph and disclosure audit is the best local step. Mock fixtures can check logic on the M5. They cannot establish prevalence.|
|Measurement|C1, conditional on data. Compare the same work under full and reduced visibility. Changing the execution itself answers a different question.|
|Larger hardware|No independently surviving cluster mechanism. If C1 passes, replicate across colocated and split stages with real transfers. Multiple GPUs alone do not resolve missing graph truth.|
|High risk, high reward|No validated winner. A bound on scheduler regret under partial information would be valuable, but only if simple controls fail. C2 has strong direct prior work.|

## What to read

* [Landscape](landscape.md) and [reading order](reading.md) explain the decisions from one arrival to the entire fleet.
* [Synthesis](synthesis.md) and [measured tradeoffs](frontier/interactions.md) compare evidence and separate restricted oracles from performance bounds.
* [Candidate inventory](candidates.md), [panel](pass2/panel.md), [proposal](dossier.md) and [decision trail](decisions.tsv) document the cuts, open objections and stopping rules.
* [Coverage](coverage.md) and [constraints and prior records](constraints.md) describe search limits. [Implementation details](frontier/engines.md) complement the four code paths in the landscape.
* [Catalog](catalog.tsv), [evaluation matrix](matrix.tsv), [limitations](limitations.tsv) and [source ledger](ledger.tsv) share L identifiers. Filter the matrix by depth. A screen establishes only the claims in its evidence fields.
* [Title discovery](discovery.tsv), [automatic abstract matching](abstract-screen.tsv) and [crosswalk](crosswalk.tsv) support further search. D numbers are discovery records. They are not citations.

## Shortlist and ratings

Only C1 remains MEASURE-FIRST. Its exact question, known answers, baseline threats, required evidence, controls, equipment and first validation are in the [dossier](dossier.md). C2–C8 are rejected. The following ratings concern C1 and are independent judgments.

|Axis|Assessment and basis|
|---|---|
|Novelty confidence|Low. [L30] [L39] [L40] already support controlled replay. A minimum disclosure decision remains narrower.|
|Evidence|Medium for order sensitivity [L40], low for decision reversals under realistic masking.|
|Potential impact|Medium if a public benchmark recommendation changes. Low if every owner can publish joins.|
|Technical depth|Medium to high for valid partial-order bounds with shared service. Low for comparing two arbitrary graphs.|
|Feasibility|Medium for local analysis, low until data access is verified. No multi-node requirement for the initial question.|
|Reproducibility|Medium for protocols [L41], low for generalization from private workloads.|
|Master's suitability|Conditional medium with a one-month stop. Weak without a partner or an open ground-truth dataset.|
|Supersession risk|High. Closely related concurrent benchmarks include [L30] and [L40].|
|Cost of initial test|Low once data exists. Withholding inputs and comparing a fixed bracket precedes any new scheduler implementation.|

## Verification

From the R record directory, run `python3 frontier/check.py` for structural checks and `bun ~/plugins/kstack/skills/kstack/scripts/research/ledger.ts .` for the Kstack ledger. These do not reproduce results or validate every interpretation.
