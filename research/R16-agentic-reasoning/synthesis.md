# What changes when the task is the unit?

## Comparisons that affect decisions

|Question|Evidence on each side|Distinguishing observation|
|---|---|---|
|Does a cache hit matter?|Penelope [L2034] Fig 4 reports 30–32% lower mean TTFT but about 2% lower task time in FreeInference, versus 27–37% lower task time in Claude Code. ToolKV [L2040] Fig 6 reports 34–48% lower serving time and 2.84–10.54% lower task time.|Measure whether the saved wait was exposed, overlapped or absorbed by a join. Separately count deadline crossings [L2008].|
|Does parallelism exist?|[L4] Table 3 reports 0.225% sibling overlap in service. [L10] Fig 4b reports 40–54% higher root latency under restricted release.|Observed overlap depends on the existing scheduler. A controlled release intervention measures potential parallelism. Neither estimates a general loss from independent scheduling.|
|Is more search useful?|[L1011] raises SWE-bench Lite coverage from 15.9% to 56% with 250 attempts. In [L1047] Fig 5 a log-probability selector falls from 75.56% to 65.83% as the bank grows.|Measure oracle pass, selected pass and verified pass on the same bank. Coverage can improve while ranking deteriorates.|
|How much reasoning is redundant?|[L1016] reduces MATH500 mean tokens from 2407.9 to 1330.7 with accuracy 93.0 to 92.8. AIME24 falls from 46.7 to 43.3. [L1035] reports 42–63% fewer tokens at matched accuracy in its settings.|An intervention estimates removable work under its quality constraint. Losing paths may still change a vote. No pooled waste percentage is justified.|
|Does higher load help?|[L7] Fig 12 reports a 38% throughput drop for miniSWE and a 35% increase for DeerFlow over different load ranges. [L7018] identifies KV capacity as a source of instability.|Sweep both rising and falling load. Hold arrivals, model, cache state, tool capacity and root count constant across policies.|
|Does cheap replay suffice?|[L6] Fig 3 reduces SymPy cumulative-time variation from 114.93% to 1.30%. [L7008] finds no positive excess decision loss for dependency replay. [L9] shows fewer usable completions can be hidden by scoring only evaluated jobs.|Repeatability, decision fidelity and success over all submissions answer different questions. Compare them separately.|
|Do token and energy savings agree?|[L1053] finds the energy and latency choices differ at 54% of matched-accuracy levels with one request and 29% with eight. [L6001] Table 5 includes a model with 60 completions and zero correct.|Include unused capacity and retries. Joules per success is undefined with zero successes. Report numerator, denominator and measurement boundary.|

## Thirteen independent ways to challenge a gap

|Lens from the brief|Result and consequence|
|---|---|
|A · Explicit|SART [L7001] p9 requests preemption support. [L7002] p6 also recognizes the ordering hazard. Neither statement alone motivates a new scheduler.|
|B · Scale|A single shared decode step can preserve sample order. Separate replicas add dispatch skew. Extra tool hosts can remove queue feedback. Measure both transitions.|
|C · Assumptions|Append-only history, interchangeable branches, independent arrivals and fixed tool observations each fail under a different intervention [L3] [L1027] [L7107] [L7011].|
|D · Composition|Admission changes both which samples count and how many tool jobs arrive together. Separate these pathways with fixed ballots in C1 and deterministic tools in C2.|
|E · Contradiction|Short answers may be reliable on one family while early agreement locks in an error on another [L1028] [L6006]. Stratify by difficulty and parse failures before pooling.|
|F · Generalization|Prefix blocks, recurrent state versions and semantic memories have different equivalence tests [L2038] [L2025]. Compare restored output and task state before timing.|
|G · Production|Hint proposals, merged admission, released cache APIs and experimental routers are different evidence levels [L2052] [L7101] [L4002] [L4014]. No adoption inference from an open issue.|
|H · Measurement|Observed successful tasks per hour must count failures and include the arrival window. Reusing recorded post-timeout outputs assumes the disputed result.|
|I · Change|Speculative progress and dynamic width weaken lockstep assumptions. Atomic admission pushes the other way [L1049] [L1043] [L7101].|
|J · Transfer|Coflows require all constituent flows. First-m can discard stragglers. Sagas compensate effects but cannot guarantee a remote action is reversible [L5007] [L5001].|
|K · Limits|Compare oracle action spread before fitting a predictor. A large time prediction error is harmless if all actions tie.|
|L · Failure|Backoff, a larger tool pool or a live canary might erase C2. Vote locking can protect full plurality but changes a first-m algorithm [L1099].|
|M · Revisit|Repeated approaches have documented weak regimes. Evidence for historical abandonment or a technology reversal is insufficient. Keep a conditional comparison only.|

## Evidence categories

**Published evidence.** Paired arrival, service, effect and correctness logs are scarce in the reviewed public releases. That is a limitation on inference. **Understanding.** The unanswered quantity is the signed change in selected correctness or decision regret under a controlled perturbation. **Capability.** A runtime can cancel a stream without proving a tool stopped. Track backend acknowledgments and the last reference to shared state before claiming release.

**Mechanism.** Try a progress barrier or a bounded tool queue only if the corresponding outcome is sensitive. **Measurement.** Preserve application and engine clocks, branch membership and late work. **Co-design.** Hardware that reports transfer progress or supports cheaper state restoration helps only when exposed stalls dominate. No hardware proposal cleared review on that premise.

The [limitations table](limitations.tsv) retains scope statements and follow-ups. Some source matrices combine author limits with scope notes. These cannot support a frequency count of author admissions. Common unresolved comparisons in this sample include end-to-end outcomes versus TTFT, retries after abandonment, actual versus synthetic arrivals and accelerator-only versus host-inclusive energy. A blank field means unestablished here.
