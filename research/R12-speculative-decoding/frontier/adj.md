# Which adjacent techniques could eliminate the question?

Independent late pass, 25 December 2026. [Ledger](adj.tsv), [targeted PDF evaluations](adj-matrix.tsv). Measurements below are the authors'. Transfer arguments and tests are our interpretation.

## C1. Separate three kinds of missing data

1. A new request has no prior draft. Its mandatory token contributes actual throughput but tells us nothing about draft quality. Oracle Database already excludes estimates affected by variable bindings while using the rest [L406]. Apply that discipline before proposing a learned solution. Count mandatory progress explicitly, estimate each incumbent's eligible progress under its actual allocation, and sum. Simply rescaling the old mean to all requests would reintroduce bias.
2. A surviving prefix of length k reveals no rejection position past k. APEX [L410] §4.3 equations 12–13 already models this with a censored likelihood. Repeating that insight fails novelty. Its closing proposal to update online increases scoop risk. OnlineSPEC [L411] uses verification feedback to adapt drafters themselves. Hold model weights constant to isolate control.
3. The update for a whole mixed batch can disappear despite informative incumbent outcomes [L14]. The remaining samples can overrepresent long-running requests and quiet periods. The DB2 LEO feedback loop repairs estimates where execution observations exist [L401]. Censored semi-bandits [L402] formalize allocation-dependent feedback, but an unknown threshold suppressing observed loss differs from selection by both arrivals and policy. Delayed feedback [L33] is an inadequate model if observations never enter the estimator.

Hold admissions fixed while varying feedback eligibility in replay. Then hold eligibility policy fixed and let completions alter admissions in service. Compare (1) alone, (1)+(2), and randomized bounded exploration to recover support at unseen depths. If (1) suffices, the research-level control problem collapses. Compare with a domain-specific fixed policy too. APEX p16 reports losing to fixed n-gram on code.

## C2. Ordinary isolation is a serious competing explanation

Heracles [L404] regulates best-effort tasks against latency headroom across multiple resources. Throttle relaxed requests when strict deadlines lose slack. This assumes an enforceable boundary, difficult within a shared forward pass. FairInference [L409] §5.5 and §5.6 offers a much stronger comparator than fair token counts. Its isolated reference uses a lower bound on decode cost that can underprotect light users. Compare against measured isolation as well. JITServe [L412] refines uncertain length estimates as generation proceeds. A controller that already sees length growth could absorb any externality.

Match per-request length trajectories and arrival times before attributing a residual to speculation. If strict delays persist, compare verified positions and peak KV at fixed output counts. This separates extra residence, temporary workspace and shared computation. An answer-quality failure is a veto even when deadlines improve.

## C3. Do transfers really have a shared deadline?

Varys [L403] groups flows with a collective completion objective. Its p3 explicitly bypasses small bottlenecks below 25 MB, a system-specific warning about coordination cost. Sincronia [L405] orders coflows and relies on priorities. Compare a simple order by earliest uncovered deadline on top of the observed queues. Group only state required at the same barrier. A transfer that can overlap a later independent stage does not belong to that group.

Loom [L408] §4.5 already deprioritizes disposable speculative traffic and uses critical-path information. Handoff [L407] already allocates migration work across sender, network and receiver. A verified prefix needed to resume is mandatory, even if the next draft is optional. C3 needs both a shared physical path and evidence that joint deadline misses change the affinity choice after accounting for both controls. If blocking waits are additive with identical marginals, correlation alone does not change their mean. For parallel waits, E[max(X,Y)] = E[X] + E[Y] − E[min(X,Y)]. Positive dependence can reduce the expected maximum. A sign reversal is plausible only through the actual dependency structure, tails or feedback. Instrument barriers before proposing a coupling penalty.

## Search record and stopping limits

- Database query feedback sampling LEO execution incomplete statistics, censored semi-bandits allocation partial feedback, OS datacenter colocation tail isolation, coflow dependencies Varys Sincronia. First pass found established controls [L401] through [L406].
- KV migration coflow deadlines network contention, mixed SLO tenant latency isolation, speculative decoding censored stale acceptance partial observability. This pass added Handoff, Loom, FairInference, APEX, OnlineSPEC and JITServe. The Tempo search result resolves to JITServe v3, counted once.
- Bandit censored acceptance exploration delayed exit pruning optimal stopping returned previously encountered LightSpec, Not-a-Bandit and Nightjar. Diminishing returns in this narrow query only. The preceding search still added mechanisms. No claim of overall saturation. The references inside FairInference suggest further comparison against Kairos and FairBatching. Neither counted here.
- Eleven papers and one engineering post. Three targeted PDF evaluations [L408] [L409] [L410] including concluding sections through references. All other papers in this slice screened only. PDF authors respectively Mingyu Kang and Seoyun Yun (Dec 9), Dev Bali, Soujanya Ponnapalli, Yichuan Wang, Natacha Crooks, Scott Shenker and Matei Zaharia (Sep 16), Manvi Jha, Zach Zhang, Zhichao Xu, Linbo Liu, Sai Muralidhar Jayanthi and Vinayak Arannil (Oct 6), all 2026. Claims about artifact availability require independent confirmation.
