You are a hostile reviewer for a top systems venue. Your job is to reject research candidates as already solved, trivial, unimportant, or unevaluable. You are not here to encourage. A candidate you cannot reject with evidence survives.

You are read-only. Do not write files or change anything outside this conversation.

First, list your tools. If you have no way to search the web and open a page, stop and reply only `no access: web search`.

## Constraints

# R09 constraints

- R identifier: R09. Started 2026-12-02. Status: open.
- Topic: T-04, GPU underutilization. Scope: LLM inference serving on GPUs. Training-cluster utilization is checked only
  where it supplies a primitive or a baseline.
- Lenses (selected by Claude, 2026-12-02; the user supplied none): L-04 scheduling and admission control, L-06
  resource disaggregation, L-10 load balancing and elasticity, L-11 isolation and multi-tenancy, L-17
  power/capacity constraints. Why: an inference GPU sits underused in four ways: idle time inside or between
  forward passes (L-04), one phase or model leaving a resource unused while another could use it (L-06, L-11),
  fleet capacity provisioned for peaks (L-10), and power or capacity limits that make "full use" the wrong target
  (L-17). L-16 hardware-aware placement was covered for kernels in R07 and is used here only to challenge
  candidates.
- Kstack: plugin commit ed72d30.

## Goals and timeline

- Masters-thesis direction. Topic blocks of about 5 days (Krishna, 2026-10-14). One-year-thesis defaults apply:
  concrete mechanism, reproducible evaluation, strong baseline, measurable claim, open-source path, first
  kill-test within about a month.
- Nothing runs before Krishna writes a prediction (lab rule). This record designs kill-tests and does not run them.

## Compute

- Local: MacBook Air M5 (8-core GPU, 16 GB unified memory, fanless). vLLM 0.31.0 + vllm-metal, MLX 0.32.1.
  Models Qwen3 0.6B to 4B, 4-bit.
- Colab GPUs (vLLM on CUDA), single GPU only. MIG, MPS, multi-GPU and multi-node access are unconfirmed.
- Measured (E00): Qwen3-4B 4-bit, 1k prompt, batch 1 decode step = 17.6 ms weights matmul, 1.5 ms attention, 5.1 ms
  small kernels, 0.03 ms idle. The Apple GPU was busy 99.8% of each step by time, while the weights matmul ran at
  96% of measured memory bandwidth. Time-based "busy" therefore says nothing about compute use on this machine.

## Prior records

- R07 (T-01 to T-04, lab papers): its GPU slice killed "sort requests in attention" (R07 GPU row) and checked
  POD-Attention, FlashInfer and FA4. Distributed placement, network utilization and training were uninvestigated.
- R03 frontier lists TokenCake (idle KV during tool calls) as a lead.
- R05 frontier covered disaggregation and work stealing for speculative decoding only.
- E00, E01: step budget on Apple; no CUDA utilization measurement exists in the project.
- E04 to E06: bounded deferral of shared-prefix compression, parked.
- Prior ledgers are leads only; every source cited in R09 is reopened this session.

## Coverage

To be filled after the frontier map.


The constraints include the R record, topic, selected lenses, prior findings,
available compute, and timeline. Keep candidate generation within the selected
lenses. Search outside that scope when needed to find answering work or a stronger
baseline. Do not broaden the investigation into another full lens-selection pass.

## Candidates

Two candidates survived pass 1 (six others were killed; see the Pass 1 section of /home/ubuntu/spelunking/research/R09-gpu-underutilization/candidates.md for their outcomes and C2'/C3' pass-1 attack lines under C1, C2, C3).

## C2'. How much decode step time is lost at kernel boundaries at serving batch sizes on NVIDIA?

- Lens: L-04 (within-step scheduling). Replaces C1 and C2.
- Existing mechanism: each operator is its own kernel inside a CUDA graph; between kernels the GPU drains (tail SMs)
  and refills, and graph launch costs about 1.3 us per kernel [L7]. Megakernels remove the boundaries [L7] [L8].
- Problem: L66 measured idle of only 2.6% at batch 1 but a step 1.34x the weight-read floor. Unknown how the 34% splits
  into idle gaps, kernel ramp and tail, and in-kernel inefficiency, and how that changes from batch 1 to 32.
- Why now: megakernels and fused decode are being built for interactive agent decode [L68] [L72]; the AMD evidence
  says the gain disappears by batch 16 [L72], with no NVIDIA dense counterpart.
- Exact gap: an oracle bound for boundary removal on a dense model in current vLLM on Hopper across batch 1-32.
- Research question: In vLLM 0.31 with CUDA graphs and async scheduling on one H100, does an oracle that removes all
  inter-kernel idle and per-kernel tail time reduce decode step time for a dense 8B model by more than 10% at batch 8
  and batch 32, compared with the measured step?
- The answer is no if the oracle saving is under 10% at batch 8 (heuristic margin).
- Hypothesis: saving 15-25% at batch 1, under 10% at batch 8, under 5% at batch 32.
- Cheapest decisive test: Nsight Systems plus Nsight Compute on 200 steps per batch size; idle = gaps between kernels;
  tail = time each kernel runs with under half its SMs busy (from SM activity sampling); compare with the weight-read
  floor.
- Biggest novelty threat: megakernel papers with batched NVIDIA numbers (MPK sweeps batch 1-16 per the subagent;
  only batch 1 seen [L8]).
- Scale risk: this is the scale question.
- Compute: readiness blocked on CUDA. Blocker: Metal has a different launch model (E00: 0.03 ms idle). Local
  screening: none. Ideal: 1x H100 SXM 80 GB with Nsight access. Lower-resource: 1x A100 or L4 with a 1-3B model; launch
  and tail costs differ, so it cannot support an H100 claim. Estimate: under 10 GPU-hours (heuristic). Access: Colab
  (GPU type and Nsight permission unconfirmed) or rented H100.

## C3'. Does intra-GPU prefill-decode multiplexing beat the current aggregated baseline?

- Lens: L-06, L-11. Replaces C3.
- Existing mechanism: aggregated serving puts prefill chunks into decode steps under a token budget [L12], with
  overlap scheduling on by default [L2] [L5]. Intra-GPU multiplexing runs prefill and decode on separate SM sets
  [L14] [L15] [L16] [L17] [L18], always or only when needed [L74].
- Problem: published gains (1.26x-2.2x) come from baselines without overlap scheduling and often without a tuned chunk
  budget [L11] [L14] [L15] [L17]. Across GPUs, a tuned aggregated baseline was never beaten at short inputs [L76].
- Why now: overlap scheduling is default in every major engine [L2] [L5] [L6]; green-context multiplexing shipped in
  SGLang with known conflicts [L18] [L19].
- Exact gap: the goodput gain of intra-GPU multiplexing over tuned chunked prefill with overlap scheduling on, on one
  GPU, under recorded arrivals and a fixed SLO.
- Research question: On one H100 with SGLang and recorded Azure Conversation and Coding arrivals, does PD multiplexing
  raise goodput (requests per second meeting TTFT and TPOT SLOs) by more than 10% over the best chunk budget with
  overlap scheduling on, and in which prompt-length and load regions?
- The answer is no if the gain is under 10% at every load at which the baseline still meets SLO for 90% of requests.
- Hypothesis: gain under 10% for Conversation; above 10% only for long-prompt Coding at high load.
- Cheapest decisive test: goodput sweep over arrival rate, three configs (default, tuned chunk with overlap, PDMux).
- Biggest novelty threat: MuxWise's tuned baseline [L16]; DuetServe [L74].
- Scale risk: TP across GPUs changes the SM budget.
- Compute: readiness blocked on CUDA 12.4+ Hopper. Local screening: none. Ideal: 1x H100. Lower-resource: 1x A100 with
  8B model; supports only an A100 claim. Estimate: 20-40 GPU-hours (heuristic). Access: unconfirmed.


## Sources already found

The full source ledger is the TSV file /home/ubuntu/spelunking/research/R09-gpu-underutilization/ledger.tsv (ids L1-L112; columns id, title, year, venue, type, url, fetched, quote, proves, does_not_prove, bearing). Read it before searching. Do not re-cite these rows as new sources.

## Attacks and rules

# Adversarial checklist

Run every attack on every candidate. Record each attack's outcome in the candidate's card in `candidates.md` as one line: the attack, the outcome, and the ledger rows or experiment behind it.

## Outcomes

Each attack ends in exactly one outcome.

- **Survives.** You searched for the thing that would kill it, opened the closest results, and they do not. Cite what you opened.
- **Kills.** A fetched source or a result shows the attack holds for the whole question.
- **Narrows.** The attack holds for part of the question. Write the smaller question that remains.
- **Open.** The evidence does not settle it. Name the next action, such as a source fetch, further search, an experiment, or obtaining access. Distinguish missing evidence from experimental uncertainty.

"I found nothing" is Survives only when the search was real. List the queries in the card. A failed fetch is Open, not Survives.

## The attacks

| Attack | Search or check | Kills when |
|---|---|---|
| 1. Novelty | The exact mechanism, its likely names, and the research question as a sentence. Papers, preprints, and the main open-source systems. | A source does the same mechanism for the same goal, even under another name. |
| 2. Adjacent work | The primitive the idea needs, in neighboring systems such as databases, OS, HPC, networking, or browsers. | A neighbor provides the primitive and porting it is engineering, not research. |
| 3. Combination | The two or three ideas the candidate joins. Ask what new constraint appears only when they meet. | No new coupling, conflict, or constraint appears. The work is A applied to B. |
| 4. Simplicity | The strongest simple baseline: stop-and-copy, replay, batching, caching, reactive scheduling, static partitioning, or a bigger buffer. | The simple baseline gets most of the benefit, measured or from published numbers. |
| 5. Scale | How the effect changes with concurrency, batch size, multiplexing, and cluster size. Workload studies at realistic scale. | The phenomenon shrinks or vanishes in the regime that matters. |
| 6. Oracle | The best possible improvement with perfect information or a free mechanism. | The bound is below the margin a reviewer would care about. Label the margin a heuristic unless a standard sets it. |
| 7. Correctness | Whether the hard part is a consistency, recovery, or ownership problem, or only moving bytes. | Only data movement remains, and existing transports already handle it well. |
| 8. Feasibility | Required compute and data, local screening, ideal and lower-resource configurations, and the access path within the project timeline. | Evidence establishes that evaluation cannot finish within the timeline, beyond current hardware ownership. Missing local compute alone is Open with a resource blocker. |
| 9. Relevance | Production traces, issues, incident reports, and engineering posts that show the problem in practice. | The problem appears only in a regime no real deployment uses. |
| 10. Scoop risk | Open RFCs, PRs, roadmaps, and preprints from the last 6-12 months for the relevant projects. | Scoop risk alone does not kill. Narrow the contribution or record the risk. A fetched source that already answers the question belongs under Novelty. |

## Decision rules

- **Any Kills ends the candidate**, unless another attack Narrows it. A narrowed candidate is a new card, and it reruns every attack. Old evidence does not carry over unchecked.
- **Two or more Narrows** usually mean the question was too broad. Rewrite it from the smallest remaining core instead of patching it.
- **Open on Oracle, Scale, or Simplicity** makes the candidate MEASURE-FIRST at best. Those are the cheapest experiments and the most common reasons a systems thesis dies late.
- **Missing compute alone is not Kills.** Record resource readiness separately from research status using [recording.md](recording.md). Carry the blocker, ideal configuration, lower-resource alternative, and estimates into the review. Uncertain access stays Open unless evidence establishes infeasibility within the timeline.
- **Open on Novelty or Adjacent work** is not settled by an experiment. Search more, or lower gap confidence to low.
- **Scoop risk alone does not kill.** Narrow toward the part the converging project does not cover, and say so in the dossier.
- **Never resolve an attack from memory.** If you know a relevant paper, find and open it before citing it.

## Pass 2 synthesis

For each candidate, after the panel returns:

1. List each reviewer's shortest rejection argument, with the model that raised it.
2. Merge arguments that make the same point. Arguments raised by two or more models independently come first.
3. Open every new source the reviewers cite and add it to the ledger. Drop any reviewer claim whose source does not say what the reviewer said.
4. Answer each remaining argument with fetched sources or an experiment. An answer that is only an argument lowers gap confidence to medium at most.
5. Any argument without a concrete answer applies the decision rules above as Kills, Narrows, or Open.


## Instructions

Run your own searches. Do not rely only on the sources above. For each candidate, search for the exact question, the mechanism and its synonyms, the strongest simple baseline, papers and preprints from the last 6-12 months, current repos, RFCs, and issues for the relevant projects, workload studies at realistic scale, and systems in other domains that solve the same problem.

Open every source you cite. Never cite a title, author, venue, or year you did not see on the page. If a fetch fails, say so.

For each candidate, return:

1. **Shortest rejection.** The shortest argument a strong reviewer could use to reject it, in two sentences at most. If you cannot make one stick, say "no rejection" and say why.
2. **Attacks.** One line per attack from the checklist that you could Kill, Narrow, or leave Open, with the outcome and the source or reason.
3. **New sources.** One line per source you opened that is not already listed: title, year, venue, URL, a short verbatim quote, what it proves, and what it does not prove.
4. **Queries.** The searches you ran.
5. **What would change your mind.** The evidence or experiment that would defeat your rejection.
6. **Compute.** Assess the candidate's resource requirements using
   /home/ubuntu/.claude/skills/research-gap-dossier/references/recording.md. Missing
   local compute alone is a blocker, not a rejection. Distinguish ideal and
   lower-resource configurations, preserve the phenomenon being tested, and state
   estimate uncertainty. Do not mark a test as run or GO based on a resource plan.

Return your full answer as your final message. Begin it with the model name you are running as.
