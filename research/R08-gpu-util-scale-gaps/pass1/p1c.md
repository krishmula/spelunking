# Pass 1, p1c: C8, C9, C10

## C8. Power capping when chunked prefill mixes every step

1. Novelty: Narrows. QUICKTOPIA (CCGrid 2026) already sets the GPU clock every iteration in vLLM continuous batching, keyed to that iteration's compute load across mixed prefill and decode requests, with a TBT-SLO variant [L703]. VoltanaLLM's EcoFreq is also per iteration (v3 page: "performs iteration-level GPU frequency adjustment for both prefill and decode instances"), but for disaggregated serving [L415]. GreenLLM separates phase controllers [L701]; throttLL'eM is admission-triggered and skips prefill [L702]. What is left: chunked prefill made explicit, a datacenter GPU, p99 TPOT, and the best static setting as the baseline.
2. Adjacent work: Narrows. The primitive is already in LLM serving: NVML locked clocks switch in under 3 ms per VoltanaLLM [L415]. A per-step controller is engineering on top of an existing primitive.
3. Combination: Narrows. Chunked prefill breaks phase-separated controllers [L701] [L704], but QUICKTOPIA handles mixed iterations directly [L703]. The only new constraint is the chunk budget as a known per-step input, which a scheduler-side controller already sees.
4. Simplicity: Open. Power caps are the wrong knob: they barely engage in decode, and a static SM clock lock recovers up to 32% of decode energy at minimal throughput loss [L705]. No source compares per-step control with the best static clock lock under chunked prefill. QUICKTOPIA compares only with default vLLM and throttLL'eM [L703]. Next action: run the static-lock sweep first.
5. Scale: Open. Chunked prefill flattens the power ramp but barely changes energy per token [L414]. Translation to cluster headroom stays untested (E3 seed).
6. Oracle: Open. In a mixed step, the whole step runs at one clock. Prefill loses throughput almost linearly with frequency, while decode holds to about 0.57x nominal [L704]. So per-step gain is bounded by how many steps are prefill-light. Next action: compute the oracle per-step schedule from a sweep.
7. Correctness: Survives. This is a control problem, not a data-movement problem.
8. Feasibility: Open. It needs a root GPU with clock locking. Colab and Apple cannot do it. The lower-resource option is any rented A100 or L40S with root.
9. Relevance: Survives. Production demand-response power caps are a live problem, as shown by PowerSlider from Microsoft Azure Research [L704]. Chunked prefill is the default [L104].
10. Scoop risk: High. Three 2025-2026 papers (QUICKTOPIA, VoltanaLLM v3, PowerSlider) converge on per-iteration or per-stage frequency control [L703] [L415] [L704].

Queries run: GreenLLM arXiv 2508.16449 (opened); "throttLL'eM GPU frequency LLM inference iteration-level power"; "per-iteration GPU frequency scaling chunked prefill mixed batch energy LLM serving 2025 arXiv" (extended); "vLLM OR SGLang GitHub issue GPU frequency DVFS power cap energy per token RFC"; "static GPU power cap vs dynamic frequency LLM inference energy per token chunked prefill sweep 2026". I opened throttLL'eM v2, the QUICKTOPIA PDF, the PowerSlider PDF, Illusion of Power Capping v2 and VoltanaLLM v3. No vLLM or SGLang issue on DVFS turned up.

Verdict: NARROW. Under chunked prefill on a datacenter GPU, does a per-step SM clock keyed to the step's prefill token count beat the best static SM clock lock by at least 3 points of energy per token, with p99 TPOT within 5%? This is MEASURE-FIRST. Kill it if the static-lock sweep gets within 3 points [L705].

## C9. Concurrent cold starts of many models on a shared load path

1. Novelty: Narrows. HydraServe models network-bandwidth interference among concurrent cold-start workers on one server, sharing bandwidth B/(N+1). It admits a new worker only if the SLO check passes for every existing worker. It explicitly does "not take PCIe contention into account" [L513] (Section 4.2 read this pass). C2CServe schedules shared-link contention for cold starts on MIG [L518]. ModelExpress coalesces identical concurrent downloads [L707]. What is left: distinct models on one node, with PCIe and host-DRAM paths.
2. Adjacent work: Open. Bulk-transfer admission and SRPT-style ordering are standard in storage QoS and HPC I/O scheduling. I opened no fetched source for that this pass. Next action: search HPC burst-buffer and I/O admission scheduling.
3. Combination: Narrows. The only new coupling is execute-while-load [L504]. Partial loads change which ordering minimizes TTFT. Without it, the work is SRPT applied to loads.
4. Simplicity: Open. The simple baselines are:
   - Read the model into host memory once and copy it to each GPU [L706].
   - Coalesce downloads [L707].
   - Fix the network path [L708].

   Each GPU's host copy is confined to its own PCIe path [L711]. So distinct loads to distinct GPUs share only host DRAM and switches, and FIFO may already be near optimal.
5. Scale: Narrows, leaning Kills. With 1 to 8 concurrent cold starts on one 8xH20 node, latency grows mainly in process setup (imports, CUDA context), not weight transfer [L706]. vLLM startup is predominantly CPU-bound [L710]. The card's own kill condition (contention under 20% on the load path) looks likely but is unmeasured.
6. Oracle: Open. The bound is total bytes over aggregate host-to-GPU bandwidth. With independent per-GPU PCIe [L711], FIFO may equal the oracle. Next action: run K=1..8 distinct-model loads with PCIe and DRAM counters.
7. Correctness: Narrows. Only byte movement and its ordering remain. The transports (Run:ai streamer, NIXL, GDS) already exist [L707]. Ordering is the only research content.
8. Feasibility: Open. It needs a 4 to 8 GPU node on shared PCIe switches. Lower-resource option: 2 to 4 GPUs on one host.
9. Relevance: Narrows. Concurrent-load contention shows up in production at the network-egress level [L708], and with 8 TiB of identical pulls [L707]. Both cases are same-model and are solved by coalescing or path configuration, not by load scheduling.
10. Scoop risk: Medium. Active 2026 cold-start work targets setup sharing and prewarming (Cairn [L709], InstantInfer [L706], WarmServe [L517]) and contention-aware placement (C2CServe [L518], HydraServe [L513]).

Queries run: "concurrent model loading contention PCIe host memory bandwidth multiple LLMs cold start simultaneous scale-up measurement" (extended); "NVIDIA Dynamo ModelExpress model weight streaming GPU-to-GPU NIXL concurrent loads"; "Run:ai Model Streamer benchmark concurrency multiple models loading storage throughput" (single-model results only, none opened as rows); "serverless LLM scheduling concurrent cold starts multiple models bandwidth contention placement cold start 2026 arXiv loading interference" (extended); "llm-d OR KServe LocalModelCache concurrent model download node bandwidth scale-up many models GitHub issue". I found no llm-d issue. KServe's throttling note is in a Google Doc I did not open.

Verdict: NARROW, leaning KILL. On one 8-GPU node, do K=8 concurrent cold starts of distinct models lose more than 20% versus solo loads in the weight-transfer phase specifically, as opposed to CPU-bound engine setup? This is MEASURE-FIRST. Prior evidence [L706] [L710] says the loss is in setup, which would make load-path-aware ordering the wrong mechanism.

## C10. Multi-LoRA at thousands of adapters across replicas

1. Novelty: Kills for the stated question. Adapter-affinity routing is shipped production practice, so "affinity vs load-only" compares against a strawman:
   - llm-d `lora-affinity-scorer`: 1.0 if active, 0.8 if a free slot, else 0, combined with queue, KV and prefix scorers [L714] [L715].
   - The GAIE endpoint picker [L712] [L713].
   - Dynamo adapter-aware KV routing [L716].
   - Serverless locality-plus-contention routing [L721].
   - Distributed placement at up to 1280 adapters [L719] and LoRAServe placement and routing on production traces [L514].
2. Adjacent work: Open. Bounded-load consistent hashing and CDN cache-affinity load balancing are the likely ports. I opened no source this pass. Next action: fetch a bounded-load consistent hashing source.
3. Combination: Narrows. One coupling is new. The production signal covers only GPU-resident adapters (`max_lora` slots, running and waiting) [L713] [L714], so the router cannot see host-memory adapter caches. At 2,000+ adapters that blind spot is the open part.
4. Simplicity: Open. The strong simple baseline is the shipped llm-d scorer, or bounded-load hashing of adapters to replicas. Neither has been measured at 10^3+ adapters.
5. Scale: Open. Among 47 systems that state their scale, the median main experiment uses 20 adapters, and ten report a run with 1,000 or more [L718]. L719 reaches 1280 adapters, but with uniform popularity.
6. Oracle: Open. Cache-hit simulation on a Zipf trace with drift can run locally.
7. Correctness: Survives. This is caching and routing, not a consistency problem.
8. Feasibility: Open. No public LLM trace carries adapter IDs [L718]. A real popularity trace, the card's scale risk, is unavailable, so the decisive test rests on synthetic skew.
9. Relevance: Survives. Production gateways ship the scorer and GAIE runs nightly multi-LoRA benchmarks (issue #2552, read only for context), so the problem is real [L714] [L712].
10. Scoop risk: High. The llm-d scorer was last changed 2026-10-30 [L714]. LoRAServe [L514], InfiniLoRA [L516] and the 2026 placement work [L719] are active.

Queries run: "Gateway API Inference Extension LoRA affinity scorer endpoint picker adapter routing"; "AIBrix LoRA dynamic loading routing adapter-aware high density LoRA" (the AIBrix paper gives no LoRA routing numbers [L717]); "multi-LoRA serving cluster adapter placement routing thousands of adapters production trace popularity skew 2026 arXiv" (extended); "llm-d LoRA adapter affinity scheduler cache thrashing many adapters issue". I ran `gh search issues` on kubernetes-sigs/gateway-api-inference-extension for "lora" and found no thrashing or scale issue. The llm-d-inference-scheduler repository was not searchable. `gh api search/code` for LoRA affinity found the llm-d-router scorer.

Verdict: KILL the stated question, since affinity routing is the production default [L714]. A weak residual remains: at 2,000+ adapters with Zipf drift, does a scorer that sees host-memory adapter caches beat the shipped GPU-slot-only scorer by at least 15% goodput? It is OPEN, blocked on a real popularity trace [L718]. Screen it by local simulation before any GPU run.
