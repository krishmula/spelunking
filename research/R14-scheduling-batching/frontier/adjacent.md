# What transfers from neighboring systems?

25 sources in [adjacent.tsv](adjacent.tsv). One targeted full-text review below. The other 24 were screened using the original abstract or repository description. Each source ID links to the quote in the ledger. Proposed controls and failure conditions are our interpretations. No validation run.

## Scheduling when the next action is uncertain

| Precedent | Useful control | Assumption to break |
|---|---|---|
| Network flow sizing [L456] [L452] | Estimate conservative size intervals, test lower-bound ordering and retain age as a fallback. | A transfer can have a known size at the sender. A generated answer can stop conditionally and a tool can trigger fresh work. Calibrate intervals separately after a workload shift. |
| Estimated service [L460] [L461] | Compare ranking once by estimated size with repeatedly subtracting service. An underestimated long job can remain at estimated zero and block later arrivals. | The arbitrarily bad ratio is for estimated SRPT with multiplicative error in an M/G/1, a worst case. Shared forward passes break the fixed-service model. |
| Age and stage [L462] [L463] | Baseline with attained service and stage identity, then reveal the future one field at a time. | A serial multistage job has one known current stage. An application can have simultaneous branches, waits outside the GPU and joins. Minimizing mean completion need not protect streaming tails. |
| DRF [L455] | Compare tenant shares of compute, KV byte-seconds and transfer service using the largest normalized share. | Reusing a block changes its marginal cost for every sharer. Report both full and divided charging and tenant slowdown against running alone. |
| Databases [L464] [L465] | Estimate marginal runtime of a query mix and use external admission, placement and provisioning jointly. | An external queue observes only part of the engine state. Two equal backlogs can have different uninterruptible work. Test the incremental value of internal state over QUARTZ cost quantiles [L468]. |

**Implication for the prediction question.** Holding the predictor fixed while varying how errors are consumed is essential. Compare expected total size, expected remaining size conditional on survival, uncertainty intervals and a service-only baseline. Measure pairwise inversions weighted by the blocking they cause, with separate underprediction tails. Even perfect size information inside one rule gives only a bound on the value of that signal for an optimized policy class allowed to ignore it. A fixed rule can perform worse with better information.

## Where decisions become irreversible

| Precedent | What carries over | What changes |
|---|---|---|
| ARQ [L451], Hawk [L458], Firmament [L454] | Relax resource preferences near deadlines, reserve a small short-job pool, steal queued work, solve placement incrementally. | Stealing admitted work moves state. A subsecond placement result does not imply suitability for a decode step. Compare stealing only unstarted work and report decision time and state age. |
| Shinjuku [L453], LLMStation [L459], QLLM [L471] | Make scheduling points more frequent and suspend low priority work. | CPU interrupt support, a suspendable tuning pipeline and an expert boundary save different states. Count bytes held and work already submitted to the GPU. |
| Masa [L472], serverless initialization [L467], DiSCo [L470] | Stagger memory peaks, prepare reusable resources early or migrate streaming generation. | Persistent KV grows over decode. Network setup is reusable across different inputs, unlike prompt state. A saved queue delay can reappear in the network or as a stream gap. |

## Direct tests against R14

**C1.** Mystery Machine [L457] already rejects causal hypotheses contradicted by observations. Box of Pain [L466] reconstructs communication partial orders. NetCheck [L475] uses network semantics to check a proposed order. Compare against these principles before claiming new reconstruction. Enforce send-before-receive, known parent outputs and tool joins. Repeated observations can eliminate candidate edges only with a stable execution template. Distinguish observed serialization imposed by resource pressure from application dependencies. If every admissible graph gives the same policy ordering, extra disclosure buys nothing for this decision. LAS [L469] changes the workflow as a function of quality signals. Freeze that choice or explicitly measure accuracy as well as completion.

**C2.** Timestamp planned client dispatch, actual send, server receipt, visibility, GPU submission and completion separately. A saturated load generator [L473] can mimic queue delay. Use retroactive tracing [L476] to retain expensive details around a miss and a random control sample for the denominator. A second control is a priority-aware dispatcher that checks for urgent arrivals at expert boundaries [L471]. If only the reference priority-oblivious engine suffers, a cross-engine claim fails.

## Evidence card for L471

Mohammad Siavashi, Faezeh Keshmiri Dindarloo, Dejan Kostić and Marco Chiesa. [Priority-Aware Preemptive Scheduling for Mixed-Priority Workloads in MoE Inference](https://doi.org/10.1145/3721146.3721956), EuroMLSys 2025 workshop, pp. 132–138. The KTH repository copy identifies the workshop dates as March 30 to April 3.

- **Mechanism.** Figure 1 and Algorithm 1 describe expert queues that can defer best-effort work and admit urgent prompts before the current forward pass finishes. This requires retaining partially processed state.
- **Evaluation.** One A100 80 GB, dual-socket Xeon Gold 6336Y, 256 GB host RAM, PCIe 4.0. Mixtral 8×7B with 4-bit quantization and FP16. HF TGI comparison, maximum batch 32. ShareGPT prompts, synthetic Poisson arrivals and 20% randomly marked latency-sensitive. Context distribution not extracted.
- **Author results.** Evaluation Q1 and Figure 2 report meeting a 3 s TTFT objective through 7 jobs/s. The mean improvement factor is inconsistent between abstract (65.5) and Q1 (65.2), so avoid using it as a target. Figures 3–4 and Q2–3 report comparable job throughput, up to 12.8× better urgent turnaround and 1.38× worse best-effort turnaround, peaking at 2.04×. Do not infer a bound on starvation.
- **Author limits and future work.** Discussion flags extra routing and hidden state, memory optimization, starvation and overlap. Conclusion proposes releasing code. No current release or runnable recipe verified here. ShareGPT is named.
- **Independent assessment.** Priority policy and interruption granularity change together. Require identical priority rules across boundaries, fixed arrival samples, per-class p99, held bytes and energy before extrapolating. Compare FlowPrefill [L114]. The large ratio against TGI does not isolate launch commitment or establish dense model performance.

## Discovery and limits

Searched USENIX for coflow partial knowledge, Shinjuku, Hawk, Firmament, DRF, admission control, Mystery Machine, black-box tracing and HotCloud. Searched arXiv for job size errors, multistage queues, database query interactions and reproduction bias. Searched ACL for routing and workflow scheduling and KTH and Delft repositories for theses. KTH returned a workshop paper. Delft provided thesis metadata and an abstract. A final trace reconstruction and reproducibility search found client bias and retroactive sampling plus XPerf already in the main ledger. No independent failed replication of QLLM was established. No abandonment claim follows from a stale artifact or lack of a replication.
