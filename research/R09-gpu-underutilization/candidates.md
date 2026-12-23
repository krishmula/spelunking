# R09 candidates

Topic T-04 GPU underutilization. Lenses L-04, L-06, L-10, L-11, L-17 (selected by Claude). Sources are `[L<n>]` rows
in `ledger.tsv`. Frontier slices: `frontier/a-intra-step.tsv` (L1-L20), `frontier/b-sharing.tsv` (L21-L41),
`frontier/c-fleet-power.tsv` (L42-L61). L47 duplicates L21 (Aegaeon) and L52 duplicates L24 (ServerlessLLM).

Frontier in one paragraph. Host gaps between decode steps were the 2024 problem; vLLM, SGLang and TensorRT-LLM now
overlap CPU work with the GPU by default [L2] [L5] [L6], and an offline study puts host time at 5-10% [L9]. Async
scheduling was switched off for spec decode, pipeline parallelism and structured outputs when it became default [L5].
At batch 1 the engines still reach at most half of H100 bandwidth because of kernel boundaries [L7]. A large body
of work co-runs prefill and decode on one GPU [L11] [L13] [L14] [L15] [L16] [L17], but the one shipped version is
fragile [L18] [L19] and separate SMs still share bandwidth [L33]. Fleet traces show online inference at a 6% median
SM utilization with GPUs over-provisioned for peaks and failover [L42]. Co-locating two decoders gives little at high
load because both read weights [L35]. Clock lowering helps small-batch decode [L59] but little at production batch
[L60].

---

## C1. Residual GPU idle in a current engine at serving batch sizes

- Lens: L-04.
- Existing mechanism: async scheduling prepares step n+1 on the CPU while the GPU runs step n [L3] [L4]; it is the
  vLLM default [L5]. CUDA graphs remove most launch cost; a per-kernel cost of about 1.3 us remains under graphs [L7].
- Problem: unknown how much of a decode step is still GPU idle in vLLM after async scheduling, split into host gaps
  (between steps) and device gaps (kernel boundaries, tail SMs), across batch 1 to 64, and with the features that
  turned async off (spec decode, structured outputs) [L5].
- Why now: async default since Dec 2025 [L5]; earlier idle measurements predate it [L1] or are offline with large
  batches [L9].
- Existing work: L1 (old engine), L2 (one vendor profile, five steps), L7 (batch 1, one 1B model), L9 (offline, host
  only), L10 (CPU-starved multi-GPU).
- Exact gap: a step budget (weights matmul, attention, small kernels, idle) for current vLLM on one CUDA GPU across
  batch sizes and feature flags.
- Research question: In vLLM with async scheduling and CUDA graphs on one H100-class GPU, does GPU idle (host plus
  kernel-boundary) exceed 10% of step time at any batch size 1-64 for an 8B model, compared with the weight-read
  floor, and do spec decode or structured outputs raise it?
- Hypothesis: host idle is under 3% at all batch sizes with async on; kernel-boundary idle is 10-30% at batch 1 and
  shrinks with batch; structured outputs reintroduce host idle.
- Cheapest decisive test: Nsight Systems trace of 200 decode steps per config; sum gaps between kernels and between
  steps; compare step time with the weight-read floor.
- Biggest novelty threat: a measurement paper or vLLM issue that already reports this; megakernel follow-ups at batch
  greater than 1.
- Scale risk: at large batch, attention and matmul time grow and idle shrinks as a fraction.
- Compute: readiness blocked on CUDA (Colab GPU type unconfirmed). Blocker: Apple GPU cannot show CUDA launch or
  graph behavior (E00 shows 0.03 ms idle on Metal, a different stack). Local screening: none that bears on the claim.
  Ideal: 1x H100 80 GB, any host. Lower-resource: 1x A100 or L4 with a 1-3B model; launch costs differ by GPU, so it
  cannot support an H100 claim. Estimate: under 10 GPU-hours (heuristic). Access: Colab Pro or a rented H100; not
  confirmed.

## C2. Do kernel-boundary bubbles survive continuous batching?

- Lens: L-04.
- Existing mechanism: one kernel per operator with a barrier between launches; a megakernel fuses the forward pass
  into one persistent kernel and pipelines across operators [L7] [L8].
- Problem: the megakernel gain is shown at batch 1 on a 1B model [L7]; MPK reports up to 1.7x lower latency [L8].
  Unknown whether the bubble is a large share of step time at batch 8-64 with continuous batching, where each kernel
  runs longer.
- Why now: megakernel compilers appeared in 2025 [L7] [L8]; engines rely on CUDA graphs.
- Existing work: L7, L8.
- Exact gap: bubble fraction as a function of batch size and model size in a serving engine, the oracle for
  megakernels in serving.
- Research question: Does removing all kernel-boundary idle (oracle) reduce step time by more than 10% for an 8B
  model at batch 16-64 in vLLM with CUDA graphs, compared with the measured step?
- Hypothesis: the oracle gain falls below 10% above batch 16 for 8B models.
- Cheapest decisive test: same Nsight trace as C1; per-kernel gap and tail-SM time.
- Biggest novelty threat: MPK or Hazy follow-ups that report batched serving numbers.
- Scale risk: this is the scale question itself.
- Compute: as C1.

## C3. Does intra-GPU prefill-decode spatial multiplexing beat a tuned current baseline?

- Lens: L-06, L-11.
- Existing mechanism: chunked prefill adds prefill chunks to decode steps under a token budget [L12]. Spatial
  multiplexing runs prefill and decode as separate streams on disjoint SM sets, with green contexts [L14] [L15] [L16]
  [L17] [L18].
- Problem: reported gains of 1.26x-2.2x [L14] [L16] [L17] are against engines without async scheduling or with
  untuned chunk sizes; the one shipped version requires turning off the overlap scheduler and chunked prefill and
  showed no overlap for one user [L19]; separate SMs still contend for bandwidth [L33].
- Why now: green contexts shipped in SGLang [L18]; async scheduling became default in 2025 [L5].
- Existing work: the papers above, each with its own baselines.
- Exact gap: an independent comparison of spatial multiplexing with tuned chunked prefill plus async scheduling under
  the same arrivals and SLO.
- Research question: Under recorded arrivals (Azure, BurstGPT) on one H100, does SGLang PD multiplexing raise goodput
  at a fixed TTFT and TPOT SLO by more than 10% over SGLang with chunked prefill at its best token budget and overlap
  scheduling on?
- Hypothesis: the gain is under 10% at moderate load and appears only when prefills are long and decode batches are
  large.
- Cheapest decisive test: goodput sweep over arrival rate for three configs (default, tuned chunk budget, PDMux).
- Biggest novelty threat: a paper in this group that already compares against tuned chunked prefill with overlap.
- Scale risk: multi-GPU TP changes the SM budget; single-GPU result may not transfer.
- Compute: blocked on CUDA with green-context support (CUDA 12.4+, Hopper preferred). Local screening: none. Ideal: 1x
  H100/H200. Lower-resource: 1x A100 with an 8B model; green contexts are supported but SM counts differ. Estimate:
  20-40 GPU-hours (heuristic). Access: unconfirmed.

## C4. Tiered step budgeting for online and offline requests in one engine

- Lens: L-04, L-11.
- Existing mechanism: priority scheduling in vLLM orders the waiting queue and preemption [L37]; offline work can hold
  batch slots [L38]; a tier proposal with a per-step cap was closed [L39].
- Problem: online load leaves a large per-step budget unused off-peak [L42] [L56]; filling it with offline work
  without hurting online TPOT needs a per-step cap.
- Why now: upstream still lacks it [L38] [L39].
- Existing work: HyGen [L26], BROS [L27], ConServe [L28], Harli [L29].
- Exact gap: to be found; the papers appear to answer the mechanism.
- Research question: Can a per-step token cap for an offline tier recover more than 50% of the idle step budget while
  keeping online p99 TPOT within 10% of online-only, compared with HyGen-style latency-predicted admission?
- Hypothesis: a static cap tuned per batch size matches the predictor-based admission.
- Cheapest decisive test: replay Azure arrivals plus an offline backlog on one GPU.
- Biggest novelty threat: HyGen [L26] and ConServe [L28].
- Scale risk: low.
- Compute: one CUDA GPU, any class. Local screening possible on Mac for scheduling logic only.

## C5. Harvesting standby and failover replicas with a bounded reclaim time

- Lens: L-10, L-11.
- Existing mechanism: inference users over-provision for peaks and failover; idle standby capacity peaks at 10,000
  GPU-hours around midnight in one fleet [L42]. vLLM sleep mode switches models 18-200x faster than reload [L36].
- Problem: standby GPUs hold weights and wait. Running preemptible offline inference on them requires a reclaim time
  under the failover SLO.
- Why now: sleep mode [L36] and kvcached [L41] make fast reclaim possible.
- Existing work: SpotGPU in the Alibaba fleet raises allocation ratio from 68% to 93% [L42]; ServerlessLLM [L24],
  lambdaScale [L53].
- Exact gap: unknown until the SpotGPU mechanism is read.
- Research question: Can a standby replica run offline batch inference and return to serving within the failover
  budget (for example 5 s), compared with an idle hot standby, while recovering more than 50% of its GPU-hours?
- Hypothesis: sleep-level-1 reclaim fits a 5 s budget for 8B models; KV for the offline job is lost.
- Cheapest decisive test: measure reclaim time of sleep mode with an offline job running, on one GPU.
- Biggest novelty threat: SpotGPU [L42]; spot-instance serving (SpotServe).
- Scale risk: failover is correlated across replicas; reclaim of many at once is a cluster question.
- Compute: one GPU for reclaim time; fleet value needs a trace.

## C6. Autoscaling signal versus oracle provisioning

- Lens: L-10.
- Existing mechanism: engines scale on queue depth, KV occupancy or a predicted TTFT/ITL target, not GPU utilization
  [L49] [L50] [L51].
- Problem: no published measurement of GPU-hours saved or SLO attainment for these signals [L49] [L50] [L51].
- Why now: these planners shipped in 2025-2026.
- Existing work: DynamoLLM reconfigures instances and frequency [L56]; DistServe [L54].
- Exact gap: how far each production signal is from oracle provisioning on recorded diurnal traces, including
  cold-start cost.
- Research question: On Azure and BurstGPT arrivals, does a predicted-TPOT signal reduce GPU-hours by more than 15% at
  equal SLO attainment over queue-depth scaling, and how close does either come to an oracle?
- Hypothesis: both within 20% of oracle when cold start is under 10 s.
- Cheapest decisive test: trace-driven simulation with a step-time model.
- Biggest novelty threat: DynamoLLM [L56], autoscaling papers in 2026.
- Scale risk: requires cluster-scale validation.
- Compute: simulation runs locally; validation needs several GPUs.

## C7. Clock lowering for memory-bound decode at production batch sizes

- Lens: L-17.
- Existing mechanism: DVFS per phase [L57] [L58].
- Problem: small-batch decode saves 42% energy at low clock [L59]; production SGLang saves 4-11% and nothing with spec
  decode at batch 16+ [L60].
- Exact gap: the crossover batch size; L60 already largely maps it.
- Research question: Does per-step clock selection save more than 15% energy per token at batch 16-64 on H100 at equal
  TPOT SLO, compared with a fixed 1500 MHz lock?
- Hypothesis: no; savings below 10%.
- Biggest novelty threat: L60, L58.
- Compute: one H100 with clock control (root); Colab does not allow clock locks.

## C8. Pairing a bandwidth-bound decoder with a compute-bound co-runner

- Lens: L-11, L-06.
- Existing mechanism: two decoders packed with MPS keep 63.5-87.9% of dedicated throughput and lose the cost benefit
  at high load, because both read weights every step [L35]. Separate SMs still share bandwidth [L33].
- Problem: the right co-runner for a decoder is compute-bound (prefill of another model, finetuning, embedding).
- Existing work: Harli co-locates finetuning with decode [L29]; MuxServe co-locates prefill and decode jobs of
  different models [L23]; Bullet and Nexus do it within one model [L14] [L17].
- Exact gap: unknown.
- Research question: Does pairing a decoder with a compute-bound co-runner from another tenant keep the decoder's
  TPOT within 10% while delivering more than 50% of the co-runner's dedicated throughput, compared with pairing two
  decoders?
- Biggest novelty threat: Harli [L29], MuxServe [L23].
- Compute: one GPU with MPS.

---

# Pass 1 (Claude Opus 5.5, 2026-12-02)

Searches: two fresh subagents ran targeted kill searches; queries are listed at the end of each slice's notes below.
New sources L62-L112 (`frontier/p1-c1c3.tsv`, `frontier/p1-c4c8.tsv`, id map in `frontier/id-map.txt`). Every attack
below cites rows that were opened.

## C1 pass 1

Premise correction: async scheduling was made compatible with structured outputs [L63] and EAGLE spec decode [L64]
before it became default [L62]; Model Runner V2 targets zero CPU-GPU sync with both [L65]. The "features that turn
async off" part of C1 is gone.

1. Novelty: Narrows. Batch 1 on vLLM 0.31.0 and one H100 is measured: about 2.6% idle, step 1.34x the weight-read
   floor [L66]. Batch 8-64 split into host and kernel-boundary idle is not published in what we opened.
2. Adjacent: Narrows. Host overhead decompositions exist outside a serving engine [L70] [L71].
3. Combination: Survives (measurement, not a combination).
4. Simplicity: Kills the mechanism side. Host idle is already near zero at batch 1 [L66] and 5-10% offline [L9]; the
   remaining gap to the floor in L66 is inside kernels, not between them.
5. Scale: Open; idle fraction should shrink with batch.
6. Oracle: Kills as a standalone question. With 2.6% idle at batch 1 [L66], removing host idle cannot clear 10%.
7. Correctness: no state issue; data movement only.
8. Feasibility: Open, one CUDA GPU.
9. Relevance: Survives; latency-bound decode is common.
10. Scoop: high; MRV2 [L65] is active upstream.
Result: KILL C1 as written. Its surviving part (kernel-boundary loss at serving batch) folds into C2'.

## C2 pass 1

1. Novelty: Narrows. Fused decode on AMD loses its gain by batch 16 for one MoE model and drops from 1.35x to 1.14x
   for another between batch 1 and 8 [L72]. A production MoE megakernel is 1.25-1.41x faster than vLLM v0.24 at batch
   8 [L68]. Hazy's throughput megakernel reports large batches only [L67]. Nothing opened gives the oracle for a dense
   model on NVIDIA at batch 8-32 against current vLLM.
2. Adjacent: Narrows. Launch overhead is up to 14.6% of end-to-end time at batch 1 in TensorRT-LLM [L69].
3. Combination: Survives.
4. Simplicity: Survives; no source gives the oracle bubble fraction from a trace.
5. Scale: Open. L72 says the gain vanishes with batch; L68 says it is still 1.25x at batch 8 (against an older
   engine).
6. Oracle: Open; this is the question.
7. Correctness: data movement only.
8. Feasibility: one H100-class GPU; Colab type unconfirmed.
9. Relevance: Survives for interactive and agent decode [L72].
10. Scoop: high; MPK [L8], FlyDSL [L72], Cohere [L68] are converging.
Result: reformulate as C2' with C1's surviving part.

## C3 pass 1

1. Novelty: Survives. No opened source compares intra-GPU PD multiplexing with tuned chunked prefill and overlap
   scheduling on. Baselines: Bullet vLLM 0.8.5 and SGLang 0.4.6 with a fixed 1024/2048 chunk [L14]; Nexus vLLM 0.8.1
   and SGLang 0.4.4 [L17]; semi-PD vLLM 0.6.0 [L15]; NanoFlow vLLM 0.5.3 [L11]. None states overlap or async on (from
   the subagent reading the experimental sections; I opened the abstracts).
2. Adjacent: Narrows. The same question across GPUs (chunked prefill replicas vs 1P1D) found tuned chunked prefill
   never beaten at short inputs [L76]; the aggregation/disaggregation winner depends on the SLO mix [L78].
3. Combination: Survives.
4. Simplicity: Narrows. MuxWise did tune the chunk budget per TBT target [L16]; the remaining untested piece of the
   baseline is overlap scheduling. DuetServe already stays aggregated and multiplexes only when needed [L74].
5. Scale: Open; most papers use 8-GPU TP except single-GPU runs for 8B models.
6. Oracle: Open.
7. Correctness: Survives; no state issue, but green contexts do not split bandwidth [L18] and L2 interference
   regresses heavy prefill [L77].
8. Feasibility: Open; one Hopper GPU with CUDA 12.4+.
9. Relevance: Survives; shipped in SGLang [L18], users hit it [L19].
10. Scoop: medium; DuetServe [L74], ExpertPlex [L75] move to adaptive multiplexing.
Result: narrow to C3'.

## C4 pass 1

1. Novelty: Kills. ConServe has a latency-aware token-level scheduler that sizes offline batches per step [L28];
   Echo [L80] and OmniServe [L81] admit offline work per iteration against the online SLO; HyGen [L26].
2. Adjacent: Narrows. SGLang ships priority scheduling and retraction without a per-step cap [L83].
4. Simplicity: Kills the remaining "static cap" variant: static budgets lose in ConServe's and HyGen's own baselines
   [L28] [L26].
6. Oracle: an oracle for harvesting behind interactive serving is already reported [L86].
10. Scoop: production system with sub-ms preemption [L84].
Other attacks not needed after Kills. Result: KILL.

## C5 pass 1

1. Novelty: Kills the fleet version. Alibaba SpotGPU swaps standby services for a sleep command and runs spot jobs,
   with eviction mean 13 s, P95 48 s [L42]. Lyra loaned idle inference servers to training [L85].
2. Adjacent: Kills the premise for process failures. Shadow engines park a standby engine on the same GPUs; wake is
   0.27 s [L88] [L89] [L90]; SGLang proposes sub-second failover without standby GPUs [L91].
4. Simplicity: Kills the sub-5 s variant; sleep-mode wake [L90] already meets it.
Result: KILL.

## C6 pass 1

1. Novelty: Kills. OpScale compares SLO-driven, utilization and queue autoscalers head to head on production traces
   and reports an oracle gap for its heuristic [L95]; TokenScale [L93], SageServe [L96], TEAS [L97], WVA [L99];
   PACO compares against a clairvoyant oracle [L94].
6. Oracle: Narrows to "oracle gap per shipped signal", which is benchmark engineering, not a research question.
Result: KILL.

## C7 pass 1

1. Novelty: Kills. Iteration-level DVFS is published [L104] [L105] [L57] [L58].
4. Simplicity: Kills. A static lock gets most of the saving; per-batch selection adds about 6% over static placement
   [L103]; at batch 16+ and long outputs the lock saves under 10% [L102]; with spec decode it saves nothing [L60].
Result: KILL. Also blocked: Colab gives no clock control.

## C8 pass 1

1. Novelty: Kills. JigSLO already pairs complementary instances across models on H100 with MPS because a compute-bound
   interferer slows decode less than a memory-bound one [L106]. Co-location with training [L107], LoRA finetuning
   [L108], other tenants' jobs [L109], and encoders [L110] is published.
3. Combination: Kills; L35 plus L106 is the whole argument.
Result: KILL.

---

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

---

# Pass 2 (panel: Claude Fable 5.1, Claude Opus 5.5 medium; judge Claude Opus 5.5)

Panel record and dropped members in `pass2/panel.md`. Codex and Cursor entries failed, so no reviewer came from
another model family. New sources L113-L126, each reopened by the judge.

## C2' pass 2

Shortest rejections:
- Fable: public Nsight data for vLLM 0.30 on one H100 already gives the batch sweep; launch plus gap is about 10% at
  batch 8 and 7% at batch 32, and PDL already recovers most of it.
- Opus: MegaOps and ForgeMegakernel already measure the barrier-removal gain on dense models up to 8B on H100; the
  proposed oracle (gaps plus tails) leaves out weight prefetch, the largest recoverable term.

Merged argument, raised by both: the question is already measured and the cheap fix already ships.

Judge's check:
1. Novelty: Kills. I read decode-decoded's `results/cells.csv`: Qwen3-8B, vLLM 0.30.0 defaults, one H100 SXM, 896-token
   prompt. Launch share is 10.6% at batch 1, 10.1% at batch 8, 7.4% at batch 32, 6.0% at batch 64; host stall is
   0.4-0.7% [L119]. A second public profile shows vLLM 0.34 at 76% of the weight-read floor at batch 1 on Llama-3.1-8B
   [L116]. A counter-level study of vLLM decode on H100 sweeps batch size [L126].
2. Simplicity: Kills. CUDA graphs plus PDL recover 98% of a megakernel at batch 1 [L120]; PDL on separate kernels cuts
   step latency 5.7% and matches VDCores [L115]; PDL is in vLLM behind flags and moving to automatic [L122]. Kernel
   barrier removal without fusion gives 1.09-1.10x decode throughput over the best baseline [L113].
3. Oracle: Kills. The launch share is at the 10% margin at batch 8 and below it at batch 32 [L119]; filling idle SMs
   gives little once bandwidth is saturated [L115], so the planned tail metric overstates the bound.
4. Scale: Kills the batch-32 half [L119].
What remains is "kernel excess", about 13-14% of the step inside kernels [L119] (wave quantization and fragment fill
[L126]). That is kernel optimization (T-03), outside this run's lenses.
Result: KILL.

## C3' pass 2

Shortest rejections:
- Fable: MuxWise already tuned its chunk budget per TBT target and SGLang's overlap scheduler is on by default; a
  vendor PR brackets the single-GPU gain at 8.9-14.1%; PDMux requires the overlap scheduler off, so the proposed
  comparison is confounded.
- Opus: DuetServe already ran adaptive SM multiplexing on one H100 with Qwen3-8B on the Azure Code and Conversation
  traces against chunked prefill; what is left is one baseline knob and no mechanism.

Merged argument, raised by both: the residual is a re-benchmark of published systems, not a research question; the
premise that published baselines were untuned is wrong for MuxWise.

Judge's check:
1. Novelty: Narrows. DuetServe: Qwen3-8B TP1 on H100, Azure Code, Azure Conversation, Mooncake, up to 1.3x against
   vLLM and SGLang with an untuned 8192 budget, Poisson arrivals [L117]. MuxWise tuned the budget by the Sarathi method
   [L118]. SGLang benchmarked PDMux against chunked prefill on one H200 [L125]. The untested intersection is single
   H100 + tuned or adaptive chunking + overlap on + recorded arrivals + goodput.
2. Combination: Kills. The remaining work compares system A (multiplexing) with system B (tuned or adaptive chunking).
   The only coupling, that PDMux disables overlap scheduling [L19], is already solved by DuetServe's look-ahead decode,
   which removes CPU-GPU sync while multiplexing [L117].
3. Simplicity: Narrows. Adaptive chunking beats the best fixed chunk by 38-39% goodput at a 25 ms TPOT target [L124],
   so the "tuned fixed chunk" baseline in C3' was already too weak.
4. Oracle: Open but bracketed. A vendor fixed split on one B200 gains 8.9-14.1% GPU throughput over chunked prefill
   [L123]; DuetServe gains up to 1.3x over an untuned baseline [L117]. The expected answer straddles the 10% margin.
5. Relevance: Survives [L18] [L19] [L125].
Two Narrows and a Kills on Combination. Rewriting from the smallest core gives "measure DuetServe-style multiplexing
against SLOWeave-style chunking on one H100", which is a replication note, not a thesis question.
Result: KILL.

# Final status

| Candidate | Status | Ending attack |
|---|---|---|
| C1 | KILL (pass 1) | Oracle and simplicity: async already covers spec decode and structured outputs; idle 2.6% at batch 1 [L63] [L64] [L66] |
| C2 / C2' | KILL (pass 2) | Novelty, simplicity, oracle: public batch sweep [L119]; PDL recovers most [L120] [L115] |
| C3 / C3' | KILL (pass 2) | Combination: published systems compared [L117] [L118] [L124] |
| C4 | KILL (pass 1) | Novelty [L28] [L80] [L81] |
| C5 | KILL (pass 1) | Novelty, adjacent [L42] [L88] [L90] |
| C6 | KILL (pass 1) | Novelty [L95] [L94] |
| C7 | KILL (pass 1) | Novelty, simplicity [L102] [L103] [L104] |
| C8 | KILL (pass 1) | Novelty [L106] |
