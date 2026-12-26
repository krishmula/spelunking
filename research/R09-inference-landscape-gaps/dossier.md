# Many routers, one cache: what herding costs in prefix-aware LLM routing

2026-12-02 · Status: MEASURE-FIRST · Gap confidence: medium · Thesis fit: medium · Resource readiness: runnable now (simulation)

## Record and scope

- R09, topic T-05 (inference engineering, whole landscape, new this run). Lenses chosen by us: L-03, L-04, L-05, L-06, L-08, L-10, L-11, L-14, L-16, L-17. Krishna supplied the topic and the method: mine papers for stated future work, stated limitations, and evaluations too small for the claim.
- Prior records R01, R03 to R07 were context only. R08 (same method, T-04) is open in parallel and is not cited.
- Coverage: 14 area sweeps (400 sources, about 65 seeds), 13 candidate cards, a pass 1 attack round by four subagents (129 sources), a pass 2 panel of three models (42 more sources, each reopened). 571 ledger rows. Details and limits in `constraints.md`.
- Panel: Claude Fable 5.1, GPT-6.1 Sol, Claude Opus 5.5 (medium). Grok 4.7 failed on a usage limit, so the panel spans two vendors.

## Summary

Plain: Large LLM deployments put a router in front of many copies of the model. A good router sends a request to the copy that already has that request's opening text (its prefix) in memory, so that copy can skip recomputing it. For reliability, operators run several routers at once. Each router sees only its own in-flight requests and a delayed view of the others'. They can all pick the same "warm, idle" copy at the same moment and pile onto it. This is called herding. One engine measured herding in a stage that ignores the cache and fixed it by picking randomly between two candidates. Its authors warn that the fix breaks cache affinity [L1717]. Another project simply refuses to run more than one router [L1921]. Nobody has measured how much herding costs in the cache-aware stage, or which of the competing designs avoids it. The first experiment is a simulator on the Mac.

Precise: measure the p99 TTFT and served prefix-hit-rate loss of prefix-aware routing as router replicas grow from 1 to 16. Compare event-synced routing, select-and-reserve broadcast, and hash-based candidate sets on real shared-prefix traces. Then test whether any one design recovers at least 80% of the single-router result.

Honest expectation: a credible outcome is that the router does not matter on real traces. That already happened once, on the Mooncake agent trace in a simulated 8-replica test [L1936], and it would kill this candidate within the first week.

## Research question

With R = 1-16 router replicas over N = 8-32 backends, does prefix-aware routing lose at least 10% p99 TTFT or 5 points of served prefix-hit rate relative to one router, on at least one real shared-prefix trace, under the strongest multi-replica designs? Those designs are event-based routing with replica sync and tuned temperature, select-and-reserve broadcast, and two-hash and bounded-load hashing. Does any one design recover at least 80% of the single-router result across sync delay and eviction churn? The thresholds are heuristics.

The answer is "no" if at R = 8 the best tuned multi-replica design is within 5% of one router on p99 TTFT and within 2 points of hit rate on every trace. It is also "no" if the loss appears only on synthetic Zipf prefixes.

## Background

How a prefix-aware router works today:

- **State.** Each backend's engine publishes KV-block events (stored, evicted) to an index. The router uses that index to see which backend holds which prefix [L723] [L1715]. Separately, each router tracks the requests it has sent and not yet finished. That count is its load estimate per backend [L1715].
- **Decision.** For each request, the router scores every backend by cached-prefix overlap (prefill it can skip) and by load. It picks the best score, sometimes softened with a temperature [L1717].
- **Several routers.** Prefix events reach all replicas. Load does not, unless replica sync is on. Sync is fire-and-forget, and its bounded queue drops the newest event when full, so replicas can disagree [L1715] [L1914]. Dynamo plans replicated session pins and in-flight counts between global frontends on 100 ms frames [L1718]. Ray Serve merged atomic select-and-reserve plus best-effort broadcast to peer ingress replicas, an eventually consistent design [L1923].
- **Avoiding the problem.** llm-d runs its precise router as a single replica, because "two active-active replicas would each see only half the per-endpoint load and mis-gate the affinity filter" [L1921]. Gateway API's endpoint picker degraded at 3 and 5 replicas and chose active-passive [L1719] [L1720]. A CRDT shared-state proposal was closed [L1721]. SGLang's gateway leaves radix trees unsynced [L1722].
- **Hash-based alternatives.** DualMap hashes each prefix to two candidate backends and picks the less loaded one [L726]. Bounded-load consistent hashing caps each server's share of a hash ring [L1913]. Every router replica computes the same candidate set from the hash alone, so stale load can only mis-pick inside that set (Opus, pass 2). The cost is that a hash ignores where the prefix actually lives after evictions.

The unresolved question: when cache affinity narrows a request's useful choices to the few backends holding its prefix, the classical cure for stale-information herding works against affinity. That cure is randomizing among a few choices [L1713] [L1716]. It is not known how large the resulting loss is on real traffic, or which design trades it off best.

## What prior work already answers

| Work | What it solves | What it leaves open | Source |
|---|---|---|---|
| Mitzenmacher; multi-dispatcher load balancing | Herding with stale load and the power of a few random choices | Servers are interchangeable; no cache affinity | [L1713] [L1716] |
| Dynamo PR 19491 | Measures herding with 19 frontends in the load-only decode stage (42.7 vs 20.9 ms ITL); fixes with power-of-two or temperature | Says power-of-two is wrong where cache overlap sets cost; prefix stage unmeasured | [L1717] |
| Ray PR 65010 | Atomic select-and-reserve plus broadcast across KV-aware ingress replicas | Shows a more even spread and lower p50 TTFT only; no hit rate or p99 | [L1923] |
| DualMap, bounded-load hashing | Affinity and balance from deterministic candidate sets | Not tested with several routers, or against eviction-driven holder churn | [L726] [L1913] |
| Preble, CacheRoute | Prefix-aware routing at 2-4 and 60 GPUs | One central scheduler | [L707] [L710] |
| P2P inference paper | Stale peer views create hotspots (65-76% on one node) | Toy 4-partition setup, P2P not stateless routers | [L725] [L1723] |
| Serving Stack test | Prefix affinity alone herds under Zipf prefixes on 8 simulated replicas | On the Mooncake agent trace the router did not matter; one router only | [L1936] |

## The gap

I did not find public work that measures p99 TTFT or served prefix-hit rate against router replica count in the prefix-aware stage. I also did not find work comparing event-synced, reservation-based, and hash-based designs under eviction churn. The closest threats are Ray's merged fix [L1923], which reports only p50 and spread, and Dynamo's open work [L1717] [L1718]. Either team could publish the measurement.

## Why now

KV-aware routing became the default in production stacks in 2026 [L723] [L1715]. High availability forces more than one router, and the stacks disagree on how to do it: single replica [L1921], active-passive [L1720], best-effort sync [L1715], or reservation broadcast [L1923]. Dynamo removed its power-of-two mode in v1.7.0 [L1918]. Agent traffic serves about 96% of prompt tokens from prefix cache [L813], so affinity is worth more than it was.

## Hypotheses

1. Loss grows with R and with hot-prefix skew, and appears in p99 TTFT before hit rate. Herding onto a warm backend keeps hits but queues prefill.
2. Hash-based candidate sets herd least but lose hit rate when evictions move prefix holders. Event-based routing does the reverse.
3. Power-of-d restricted to current prefix holders recovers most of the loss. Temperature alone trades hit rate for balance.
4. On real agent traces with session-level reuse and low cross-session overlap [L814], the loss is small. This is the hypothesis that would kill the candidate.

## Evidence against

- **Fix exists (all three reviewers).** Ray's broadcast fix is merged [L1923], and hashing avoids the disagreement by construction [L726] [L1913]. Answer: neither reports hit rate or p99 with several routers, and hashing's eviction cost is unmeasured. This is an argument, not a measurement, so gap confidence stays medium.
- **Router may not matter (Fable, verified).** In the Mooncake agent trace test, routing policy made no difference [L1936]. This stands. It is why the kill condition requires a loss on a real trace.
- **Scoop risk.** Dynamo, Ray and llm-d are all working on this [L1717] [L1718] [L1922]. A contribution survives only as a measured comparison plus a design rule, not as a new sync protocol.
- **Correctness (Sol).** Cache-event identity and visibility can be wrong before the policy acts [L1916]. The simulator must model dropped and late events explicitly.

## Experiments already run

None for this candidate. No E record is allocated yet. Earlier lab experiments (E00 to E07) concern single-engine decode on the Mac and do not bear on routing.

## Validation plan

**E-C5''a, simulator kill-test (planned, not implemented, not run).** Thresholds logged in `decisions.tsv` at 2026-12-02T19:45 before any run. They are heuristics.

- **Simulator:** a discrete-event model of N = 8-32 backends. Each backend is a continuous-batching engine with a prefix cache (block LRU), and its prefill and decode step times come from a calibrated step model. R = 1, 2, 4, 8, 16 router processes, each with its own in-flight view. Event delivery delay is 0, 10, 100 or 500 ms, plus a drop rate.
- **Policies:** single router (reference), event-based score with replica sync and tuned temperature, select-and-reserve with broadcast, DualMap two-hash, bounded-load consistent hashing, and power-of-d among current prefix holders.
- **Traces:** Mooncake's public trace with hash ids [L1007]; a shared-system-prompt synthetic Zipf trace; one agent trace if a public one with prefix hashes is available (TraceLab [L813] if released). The Mooncake trace is the negative control from [L1936].
- **Metrics:** served cached prefill tokens, p50 and p99 TTFT, goodput at a TTFT SLO, per-backend share. Report hit rate and TTFT separately.
- **KILL:** at R = 8 the best tuned multi-replica design is within 5% p99 TTFT and 2 points hit rate of R = 1 on every trace.
- **PIVOT:** loss only on the synthetic trace. Write a short workload note instead.
- **ADVANCE to live calibration** (not GO): at least 10% p99 TTFT or 5 points hit-rate loss on at least one real trace that no tested design recovers to 80% of R = 1.

What it cannot support: absolute TTFT numbers on real GPUs, and network effects between routers beyond modeled delay. A simulator result on its own is a screening claim.

**Live check (after ADVANCE):** 4-8 single-GPU vLLM replicas with a 0.6-1.7B model behind 2-4 real router processes (Dynamo or Ray), replaying the trace that showed the loss. It confirms the direction and calibrates the simulator.

## Compute requirements

- **Readiness:** runnable now for the kill-test (simulator on the MacBook Air). Live check blocked on 4-8 GPUs, access unconfirmed.
- **Blocker:** the Mac cannot run several CUDA engines. The decisive screening claim is a simulation, so this does not block it.
- **Local screening:** the whole simulator, plus step-model calibration of one replica on one Colab GPU.
- **Ideal:** one 8-GPU node (8 replicas of a small model) plus 4 router processes on CPU, optionally 2 nodes to get real inter-router delay. Estimate 20-80 GPU-hours with high uncertainty (Sol).
- **Lower-resource:** 4 single-GPU replicas, or 2 engines on one Colab GPU with 2 routers to check direction (about 6 GPU-hours, Fable). This preserves the affinity-versus-load coupling but not large-model prefill cost.
- **Access path:** ask for lab or cloud credits for one 8-GPU node before week 4. Nothing booked.

## Learning before implementation

- Read Dynamo's router operations page [L1715] and PR 19491 [L1717] to see exactly what each replica knows and what temperature does.
- Read Ray PR 65010 [L1923] for the select-and-reserve design, and DualMap [L726] for the hash alternative.
- Read Mitzenmacher [L1713] for why stale information herds and why a few random choices help.
- Doubt to settle first: does the Mooncake trace contain enough cross-request prefix sharing for routing to matter at all [L1936]? If not, the real-trace condition needs another trace, and finding one is the first blocker.

## Evaluation plan

- **Baselines:** single router (reference), Dynamo-style event routing with sync and tuned temperature, Ray select-and-reserve, DualMap, bounded-load hashing, active-passive.
- **Workloads:** Mooncake trace [L1007], synthetic Zipf system prompts, an agent trace if available [L813].
- **Metrics:** p99 TTFT, served hit rate, goodput at a TTFT SLO, router throughput ceiling for one process.
- **Scale for the final claim:** a simulated R up to 16 and N up to 32, confirmed live at R = 2-4 and N = 4-8.

## Plan

- Weeks 1-2: build the simulator and calibrate one replica on Colab. Write Krishna's prediction. Run E-C5''a. Decision: KILL, PIVOT or ADVANCE.
- Weeks 3-6 (if ADVANCE): run the live check on 4-8 GPUs. Decision: does the direction hold live?
- Months 2-4: derive a design rule (when hashing beats event-based routing, as a function of eviction churn and skew), propose a policy that recovers the gap, and evaluate it.
- Months 5-12: build an upstream-quality implementation in one stack (Dynamo, Ray or llm-d) and write the thesis.

## Risks and threats

- **Scoop:** Dynamo or Ray publishes hit-rate numbers. Response: narrow to the hashing-versus-events crossover under churn, which neither stack studies.
- **Relevance:** the router does not matter on real traces [L1936]. Response: KILL as designed.
- **Feasibility:** no multi-GPU access. Response: the thesis rests on a calibrated simulation plus a 2-engine Colab check, which weakens the claim.

## Other survivors

- **C3', thinking-budget throughput when KV binds.** MEASURE-FIRST, low thesis fit, runnable on Colab now. The mechanism is already measured through KV compression [L1904] [L1906]. It is worth running only to find where reality departs from the residency model. Thresholds logged 2026-12-02T19:45.
- **C12', speculation break-even under expert parallelism.** MEASURE-FIRST, blocked on one 8-GPU node, characterization with high scoop risk [L1811] [L1924].

## Candidates considered

| Card | Question | Ended by |
|---|---|---|
| C1 | Keep in-flight KV through a P/D instance failure | Simplicity, Oracle: default lease plus prefix cache; gain negligible at measured failure rates [L1510] [L1516] |
| C2 | Retain parent agent KV while subagents run | Novelty: CacheScout, TokenCake, TOPAS [L1609] [L1611] [L1610] |
| C4' | Decompose the structured-output TPOT gap | Novelty: upstream decomposition and fixes [L1925] [L1930] [L1920] |
| C6 | Load or recompute from a shared KV tier | Novelty: Cake, KVStream, LMCache deadline PR [L1520] [L1522] [L1524] |
| C7' | Batch-invariance cost under EP | Novelty: vLLM DP8/EP8 decomposition, 3.2% faster [L1938] |
| C8 | Recurrent-state preemption for hybrid models | Simplicity: swap is obviously cheaper; Stint; engines offload [L1618] [L1620] |
| C9 | Megakernel gain decomposition at TP>1 | Deprioritized: dense answered [L1729]; MoE residue needs 4-8 GPUs [L1733] |
| C10 | DVFS savings after consolidation | Novelty: DualScale ablation [L1802] |
| C11 | Length-prediction SJF at large batch | Scale, Adjacent: cμ-rule gain at large KV capacity [L1630] |
| C13' | Online encoder offload control | Novelty, Oracle: Dynamo encode planner closed, about 10% ceiling [L1917] [L1817] |

About 50 further seeds were not made into cards. Their reasons are in the seed table in `candidates.md`. Several need 16+ GPUs or 2+ nodes and are uninvestigated rather than rejected (wide-EP MoE balance, multi-node overlap, DiT serving).

## References

- [L707] Preble: Efficient Distributed Prompt Scheduling for LLM Serving. arXiv 2407.00023, 2024.
- [L710] CacheRoute: Planned Prefix-Affinity Routing for Large-Scale LLM Serving. arXiv 2608.19677, 2026.
- [L723] llm-d precise prefix-cache routing guide. GitHub, 2026.
- [L725] [L1723] Towards Distributed Inference of LLMs on a P2P Network. arXiv 2606.17059, 2026.
- [L726] DualMap: Enabling Both Cache Affinity and Load Balancing for Distributed LLM Serving.
- [L813] TraceLab: Characterizing Coding Agent Workloads for LLM Serving. 2026.
- [L814] Semantics, Workflows, and Infrastructure: Understanding Agent Serving at Production Scale. 2026.
- [L1007] Mooncake: A KVCache-centric Disaggregated Architecture for LLM Serving (trace release). 2024.
- [L1713] How Useful is Old Information? Mitzenmacher, author preprint.
- [L1715] [L1914] NVIDIA Dynamo Router Operations docs.
- [L1716] Load Balancing in Large-Scale Systems with Multiple Dispatchers. arXiv 1706.01059, 2017.
- [L1717] Dynamo PR 19491, power-of-two cost-function worker selection. GitHub, 2026.
- [L1718] Dynamo DEP 17639, Global Router replica sync. GitHub, 2026.
- [L1719] [L1720] Gateway API Inference Extension issues 1406 and 2102. GitHub, 2025-2026.
- [L1721] Gateway API Inference Extension PR 1851. GitHub.
- [L1722] SGLang Model Gateway docs.
- [L1913] Consistent hashing with bounded loads, AAAI-21.
- [L1916] LMCache issue 5932. GitHub, 2026.
- [L1918] Dynamo v1.7.0 release notes. GitHub, 2026.
- [L1921] llm-d precise-prefix-cache-routing README. GitHub.
- [L1922] llm-d-router release notes. GitHub.
- [L1923] Ray PR 65010. GitHub, 2026.
- [L1936] The Serving Stack, prefix-aware routing across replicas. Blog, 2026 (secondary evidence; simulated replicas).
- Other survivors and kills: [L1904] ThinKV, [L1906] AbridgeKV, [L1811] arXiv 2610.38981, [L1924] Kimi-K3 recipe, [L1510] [L1516] [L1609] [L1610] [L1611] [L1925] [L1930] [L1920] [L1520] [L1522] [L1524] [L1938] [L1618] [L1620] [L1729] [L1733] [L1802] [L1630] [L1917] [L1817]. Full rows in `ledger.tsv`.
