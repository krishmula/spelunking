# What the evidence can decide

Start with [three measured reversals and the oracle analysis](frontier/interactions.md). The following synthesis separates six kinds of opportunity. An unfilled experiment by itself establishes none of them.

|Kind|Observed tension|Decision that filling it could change|
|---|---|---|
|Published evidence|Length-aware prioritization [L101] and deadline rescue [L107] use different endpoints and traffic. [L9] combines arrival times and lengths from distinct traces.|Choose which policy to deploy by measuring both on one joint distribution. Reorder bursts while preserving marginals as a negative control.|
|Understanding|The work-conserving result [L132] and selective mixing [L103] price different batches. [L10] finds a lower p99 TTFT alongside slightly worse p99 TPOT on one setting.|Estimate whether a cost model changes the next feasible action. An accurate average with the wrong decision near the deadline is inadequate.|
|Capability|A request invisible at dispatch cannot be rescued through priority alone [L5]. Non-interruptible work and stale routing both constrain what a scheduler can undo [L24] [L412].|Choose earlier admission visibility, a guard or a different execution boundary before training a ranker.|
|Mechanism|A long-outcome job may lose repeatedly upon readmission. Stint [L11] already bundles storage, aging and forward progress.|Test whether a simple residency period and capped admission suffice. The general protection mechanism is occupied.|
|Measurement|XPerf [L39] compares policies on paired runs. MAServeBench [L40] changes legal release. Neither result estimates the decision error of an analyst losing specific fields.|Decide when a public trace supports policy selection and when to abstain. C1 is conditional on a credible reference.|
|Hardware/software design|Expert interruption [L471] and prefill interruption [L114] reduce blocking at different costs. [L335] links queue shaping and power control.|Price retained partial activations, memory bandwidth, communication, fairness and energy against a tuned chunk control. A hardware project needs a regime software controls cannot reach.|

## Thirteen independent checks

|Question|Evidence and consequence|
|---|---|
|A. Explicit openings|[Limitations catalog](limitations.tsv) pairs author statements with subsequent or competing work. [L303] discusses recovery. [L324] changes failure recovery by restoring capacity, which narrows any generic migration claim. [L104] distributed fairness is challenged by [L105], with a different reference speed.|
|B. Scale|A one-device chunk optimum [L103] need not survive rank skew. Synchronized groups may choose to wait [L407]. Compare identical work on one group and competing groups, with per-rank wait and interconnect demand.|
|C. Hidden assumptions|A reconstructed trace can preserve lengths while destroying shared prefixes [L9] or turning linked prompts into independent calls [L114]. Random-token replay is a useful control for compute demand, a poor control for locality.|
|D. Composition|Prefix matching changes the effective prefill used for aging [L405]. Holding a head for a sibling [L409] competes with deadline rescue [L410]. Cross both switches and measure the interaction beyond either marginal effect.|
|E. Contradictions|DistServe [L303] and [L310] compare different baselines and SLO regimes. Phase splitting can raise strict goodput while tuned mixing wins a throughput comparison. Use the same device count, queue, input mix and threshold sweep.|
|F. Generalization|A dense-model pause rule need not transfer to expert queues [L471]. Client-visible TPOT may average away a single long stall. Include individual gaps, maximum pause and complete-task progress.|
|G. Production|UniBoost is visible in SGLang [L404]. A blanket missing-adoption claim fails. Issue [L416] reports pressure-sensitive losses. Distinguish release, configuration, cache mode and ranker before judging the paper.|
|H. Method|[L473] puts the load generator in scope. Count planned, sent, received, accepted, completed and successful requests. Use fixed offered cohorts and charge drain time. Compare with closed-loop clients [L37].|
|I. Technology|Long outputs make swap amortization plausible [L11]. Short appends make local execution attractive [L314]. Do not extrapolate from long independent prompts to repeated context.|
|J. Transfer|Storage isolation [L130], flow-size uncertainty [L452], centralized placement [L454], query interactions [L464] and tracing [L457] supply controls. [Transfer details](frontier/adjacent.md) identify broken assumptions.|
|K. Limits|The restricted perfect-length policy in [L101] loses on p99. This cannot establish negative value of information to an optimal controller, which can ignore it. Fix the objective and admissible actions before calling anything a bound.|
|L. Negative regimes|A single SLO weakens FlowPrefill's advantage [L114]. TAO's oracle tool timing changes makespan little in the reported single runs [L204]. Simple queue control may capture most of the opportunity.|
|M. Reconsidered approaches|Historical swapping [L11], collocation [L310] and power caps [L340] warrant matched retests only when transfer speed, phase mix or model class changes. No verified abandonment history emerged.|

## Quantifying the unknown

For an offered cohort fix hardware, outputs, root arrivals, quality, fairness, cancellation rules and target. Define loss as missed root deadlines divided by offered roots, with rejections counted as misses. Let production loss be P, a feasible offline replay loss F, and a relaxed minimum R. If the offline feasible set includes production and the relaxation contains all legal schedules, potential improvement lies between **max(0, P minus F)** and **P minus R**. This is a proposed calculation, not an estimate. Record the relaxation gap. A clairvoyant policy from another engine is neither endpoint without that containment proof.

Run nested information comparisons in both directions. First reveal length bins, exact lengths, tool readiness, then root arrivals. Reverse the reveal order and hold the solver fixed. Measure changes of rank at actual admission boundaries, work saved, tail losses, tenant deficit and prediction cost. Correlate errors within tenants and vary burst duration. Capacity under an assumed stochastic law [L103], idealized SJF under adapter constraints [L317] and perfect tool return times [L204] answer different questions. There is no defensible single percentage for production headroom in this record.
