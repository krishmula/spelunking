# Pass 1, group p1b: C2, C3, C8, C11

Ledger rows L1601 to L1631 in `p1b.tsv`. All sources fetched 2026-12-02. Ids L805, L815, L901, L1104 and others from `ledger.tsv` are cited only where reopened this session as a new row (L1605, L1612, L1622, L1623, L1628, L1629).

## C2. Retaining a parent agent's KV while its subagents run

**Attacks:**
1. Novelty: Kills - CacheScout already keeps a waiting parent live, learns each agent's return time from its request type (including spawn), runs a SWE-bench orchestrator-worker workload, and beats Continuum's TTL [L1609]; TokenCake raises a lagging branch's priority as it falls behind at a join, which is "order children to release the parent sooner" [L1611]; TOPAS orders fork/join DAG requests by remaining path under a shared KV budget [L1610]; KVFlow covers declared graphs [L1614].
2. Adjacent work: Narrows - API-level "retention-on-spawn" (1h TTL written before child dispatch) is the same primitive at the prompt-cache layer [L1615]; single-agent residency by predicted return exists [L1613].
3. Combination: Kills - the join of TTL retention and DAG-aware ordering is already made in L1609 and L1611; no new constraint appears beyond what they model.
4. Simplicity: Narrows - pinning on spawn is a one-line rule and gave a 6.0% subagent prompt-cost cut in one user's Claude Code transcripts [L1615]; CacheScout's simple "waiting parent stays live" is already the policy [L1609]. What a child-progress signal adds beyond this is unmeasured.
5. Scale: Open - card's own risk (ample HBM or host tier makes retention free) not tested; CacheScout halves GPU KV to create contention [L1609].
6. Oracle: Open - no GPU-side oracle found; API-side estimate is 6.0% subagent prompt cost from retention-on-spawn [L1615].
7. Correctness: Survives as a non-issue - no consistency or recovery problem; the hard part is prediction and policy, not bytes. Not a reason to keep it.
8. Feasibility: Survives - trace oracle is CPU-only; L1615 shows a public way to extract fan-out timing from Claude Code transcripts.
9. Relevance: Survives - parent caches die while blocked on children: 96% true cache deaths at a ~9-minute median idle gap [L1615] [L1616]; Basin names parent-child workflows as its open limitation [L1612].
10. Scoop risk: High - vLLM plans "agent hints" for session lifecycle and eviction [L1617]; three 2026 papers cover parts [L1609] [L1610] [L1611].

**Queries:**
- subagent fan-out KV cache retention parent agent serving multi-agent LLM 2026 arXiv
- multi-agent workflow aware KV cache eviction dependency DAG LLM serving parent child agents
- agentic serving KV cache pinning tool call wait time-to-live hierarchical agents orchestrator worker scheduling 2026
- Claude Code subagent trace KV cache parent context reuse serving measurement fan-out agents prefix cache hit rate
- multi-agent LLM serving subagent orchestrator KV cache 2026 "fork" "join" retention scheduling paper
- Opened: CacheScout, TOPAS, TokenCake, Basin section 9, UNISON, KVFlow, claude-code #74318, DEV post, vLLM AgentX blog.

**Verdict:** Kill. Parent retention during subagent runs (CacheScout) and child ordering toward the join (TokenCake, TOPAS) are both published and evaluated in 2026; what is left is a refinement of their predictors.

**Oracle or upside estimate:** Estimate from L1615: retention-on-spawn cuts subagent prompt cost 6.0% (API billing, one user). No GPU-side number found for the parent-specific share.

## C3. Does cutting reasoning tokens buy more throughput than tokens saved?

**Attacks:**
1. Novelty: Survives - no fetched source measures throughput or goodput as a function of a thinking budget or early-exit savings while varying KV pool size. Closest: SART says pruning lets it "batch more requests" but reports latency only and never varies the pool [L1604]; Dynasor reports request-rate gains but no elasticity [L1605]; LearnStop holds concurrency at 16 [L1606]; LASER adapts early exit to load but reports latency and SLO [L1601].
2. Adjacent work: Narrows - memory-constrained queueing models already make output length the driver of KV dynamics [L1602]; Little's law gives the predicted elasticity in closed form (see oracle). The measurable part is where reality departs from that model.
3. Combination: Narrows - early exit plus KV admission meet in one new constraint: a budget clips the long tail, and KV-time per request grows with the square of output length, so the tail dominates residency. That coupling is real, but it is a property to measure, not a mechanism.
4. Simplicity: Open - the "simple baseline" is the closed-form model itself. If the measured elasticity matches it, the result is a confirmation, not a contribution. Needs the measurement.
5. Scale: Narrows - counter-evidence: Dynasor saw equal tokens/s in memory-bound online runs [L1605], meaning request gain tracked token savings; LearnStop saw time per token flat at concurrency 16 [L1606]. The superlinear effect, if it exists, lives only when KV binds and the max running-request cap does not.
6. Oracle: Open - estimate below says up to 1.8x more requests than tokens saved alone; the two fetched measurements point to about 1x. Measure first.
7. Correctness: Open - no consistency problem; the accuracy cost of budgets is the only correctness-like issue and needs per-budget accuracy runs.
8. Feasibility: Survives - one GPU, vLLM's shipped budget [L1607], a 4-8B reasoning model and a capped KV pool reproduce the regime.
9. Relevance: Survives - operators deploy budgets and ask for load-responsive ceilings [L1607] [L1608].
10. Scoop risk: Medium - LASER [L1601] and LearnStop [L1606] are one experiment away; many KV-budget papers for reasoning serving appeared in 2026 [L1603].

**Queries:**
- thinking budget throughput batch serving KV cache reasoning length reduction goodput vLLM
- early exit reasoning serving throughput continuous batching KV memory admission 2026 arXiv
- output length aware KV cache admission control LLM serving predicted length memory reservation
- budget-aware scheduling reasoning LLM serving token budget admission throughput arXiv 2026
- reasoning model serving early termination throughput gain under memory pressure "batch size" larger than token savings
- efficient reasoning serving system early stopping redundant thinking paths SLO throughput arXiv (SART OR "thought pruning" OR "length control")
- "reasoning length" OR "overthinking" serving cost concurrency KV cache occupancy throughput per GPU ... 2026
- vLLM thinking_token_budget performance benchmark issue throughput
- gh: vllm issues/PRs "thinking_token_budget", "thinking budget"; sglang issues "thinking budget"
- Opened: LASER, Service-Induced Congestion, GrowPage, SART (abstract and evaluation), Dynasor v2, LearnStop full text, vllm #55382, sglang #19200.

**Verdict:** Narrow to a MEASURE-FIRST question: under KV-bound continuous batching on one GPU, is the request-throughput elasticity of a thinking budget above 1, and which limit (max running-request cap, step time growing with batch, preemption churn, or accuracy loss) holds it to about 1 as Dynasor and LearnStop observed? Novelty survives, but Simplicity, Scale and Oracle are open and the two fetched measurements lean against superlinearity.

**Oracle or upside estimate:** Estimate. KV-token-steps per request = P*L + L^2/2. With prompt P = 500 and output L = 8,000, a budget halving L cuts KV-token-steps from 36M to 10M, so a KV-bound server with flat step time admits about 3.6x more requests while tokens fall only 2x: elasticity about 1.8. Fetched measurements in non-KV-bound or capped settings show about 1.0 [L1605] [L1606]. Kill threshold from the card (within 10% of 1 in every KV-bound setting) is the right test.

## C8. Recurrent-state placement and preemption for hybrid models

**Attacks:**
1. Novelty: Narrows - no fetched source picks per preempted request among swap, recompute and checkpoint for hybrid models. But Stint already has a save-versus-rebuild cost model that covers a pure KDA block [L1618], vLLM ships Mamba CPU offload and resume [L1620], and SGLang HiCache tiers mamba state to host [L1619]. SuffixReplay and FrontierReplay are prefix caching, not preemption [L1622] [L1623].
2. Adjacent work: Kills - preemption by offload-or-recompute is published for dense models with victim selection [L1618]; extending its cost model to a fixed-size state is arithmetic, and the engine paths exist [L1619] [L1620].
3. Combination: Kills - the only new constraint at the meeting point is that recurrent state is fixed size, which makes swap strictly cheaper as context grows [L1618]; the attention layers' KV in a hybrid behaves like dense KV. No new coupling.
4. Simplicity: Kills - the card's own hypothesis is that a length threshold captures most of the gain; with a fixed state the threshold is low and obvious (see oracle). Stint itself uses no per-request threshold and still gains 12.0% throughput over recompute [L1618].
5. Scale: Open - preemption frequency in hybrid serving is unmeasured; Stint shows preemption matters for long outputs on dense models [L1618].
6. Oracle: Narrows - estimate below shows swap of the recurrent part wins above a few hundred tokens; the remaining cost is the attention KV, same as dense.
7. Correctness: Narrows - the one non-trivial finding: resume-from-state and cold recompute are not bit-exact (about 0.8% mean relative error by layer 47) and greedy outputs flip on about 1 prompt in 4 in vLLM's own test [L1620]. "Keeping exact outputs" across swap and recompute fails today. This is a known kernel-path issue that batch-invariant mode would address, not a policy gap.
8. Feasibility: Survives - one Colab GPU and a small hybrid model suffice for the microbenchmark.
9. Relevance: Narrows - real users hit hybrid host-tier problems, but the one fetched case is a pool-sizing bug with a proposed fix [L1619]; vLLM's default stays recompute [L1624].
10. Scoop risk: High - both engines are actively adding hybrid offload and HiCache paths [L1619] [L1620]; Stint names hybrid and MoE models as unmeasured [L1618].

**Queries:**
- hybrid Mamba model serving preemption swap recurrent state SSM state offload CPU recompute vLLM SGLang
- SSM state hierarchical caching tiering host memory hybrid linear attention model serving 2026 arXiv Marconi
- preemption policy hybrid SSM transformer LLM serving recurrent state swap vs recompute checkpoint arXiv
- gh: sglang "mamba hicache" issues and PRs; vllm "mamba preemption swap", "mamba offload", "preemption hybrid mamba state recompute", "mamba preempt"; sglang "mamba retract"
- Opened: Stint (main text and appendix F), sglang #45400, vllm #53146, Native Dual Pools abstract, SuffixReplay abstract, FrontierReplay abstract, vLLM optimization docs.

**Verdict:** Kill. Swap of a fixed-size state is trivially cheaper than rebuilding it, engines already offload it, and Stint's cost model covers the comparison; the residue is engineering (host pool sizing, bit-exact resume).

**Oracle or upside estimate:** Estimate. Stint's pure KDA block saves 2,195,456 bytes per state [L1618]; at an assumed 20 GB/s host link, a 40-layer recurrent part (about 88 MB) moves in about 4-5 ms each way, while rebuilding a 4,000-token context at an assumed 10,000 prefill tokens/s takes about 400 ms. The policy decision therefore reduces to the attention-layer KV, which dense-model preemption work already handles.

## C11. Does length-prediction scheduling still help at large batch?

**Attacks:**
1. Novelty: Survives (narrowly) - no fetched source sweeps max batch and KV capacity for predicted-length SRPT. Seed evaluations are batch 1-4 [L1628], one A100 with memory discussed only qualitatively [L1629], and serial backends [L1626].
2. Adjacent work: Kills - size-based scheduling gains in real servers are an established queueing result [L1631]; the LLM version under a fixed KV capacity now has a fluid-optimal priority rule with proofs [L1630].
3. Combination: Kills - the question sweeps two parameters of a known policy; no new constraint, coupling or mechanism appears.
4. Simplicity: Narrows - the simple prediction is that the gain tracks load, not capacity, and capacity matters only through how full the queue is. ELIS observed deep queues weaken priority [L1628]; that is the same load story.
5. Scale: Kills - at 364,736 usable KV tokens (about the card's 40 GB top end for an 8B model) and traffic intensity about 0.95 on an H800, a size-aware priority rule cut average latency from 29.356 s to 8.412 s, about 71%, versus default vLLM [L1630]. The gain does not vanish at large capacity when load is high, which answers the card's hypothesis for the regime that matters.
6. Oracle: Narrows - estimate below; the upside is large at high load and near zero at low load, both already predicted.
7. Correctness: Survives as a non-issue - pure scheduling; no consistency problem. Not a reason to keep it.
8. Feasibility: Survives - simulator plus one GPU.
9. Relevance: Narrows - an SJF RFC in vLLM closed for inactivity [L1627]; length-prediction work has moved on to robustness and attacks [L1625].
10. Scoop risk: Low - the area is mature; risk is irrelevance, not scooping.

**Queries:**
- shortest job first output length prediction LLM serving gain diminishes large batch size KV capacity evaluation
- queueing analysis LLM inference scheduling SRPT continuous batching batch size memory constraint theory 2025 2026
- Harchol-Balter SRPT web server size-based scheduling improve performance mean response time load multiserver
- gh: vllm "shortest job first", "SJF scheduling"; sglang "length prediction scheduling"
- Opened: Jumping the Line abstract, Clairvoyant abstract, vllm #29406, ELIS full text, TRAIL full text, cmu-rule abstract and main text, Harchol-Balter et al. TOCS 2003 first page.

**Verdict:** Kill. The cmu-rule paper already shows about a 71% mean-latency gain at the card's top-end KV capacity under high load, queueing theory predicts the rest, and a parameter sweep of a known policy has no mechanism to contribute.

**Oracle or upside estimate:** Estimate from L1630: about 71% lower mean latency at 364,736 KV tokens and load about 0.95 on one H800 (versus default vLLM, which is FCFS-ordered). At low load the gain approaches zero because no request waits.
