# Sweep H: agentic, compound-AI and multi-turn serving

Ledger rows L801 to L827 are in `H.tsv`. Every page was fetched on 2026-12-02, and every quote in the TSV was checked by script against the fetched text.

## Scale audit

| Ledger | Paper | Eval hardware (GPUs x nodes) | Largest model | Workload realism | Limitation / future-work quote (short) | Scale-sensitive effect left untested |
|---|---|---|---|---|---|---|
| L801 | Parrot | 1 A100 x 1; 4 A6000 x 1 | LLaMA 13B | Fixed app DAGs (Arxiv summarization, chat, multi-agent) | "We leave these extensions as future works." | Dynamic agents; many tenants; real arrivals |
| L802 | Teola | 3090s plus 2 A800, multi-server at 100 Gbps | llama-30B | Fixed RAG workflows | "Teola's ahead-of-time graph optimization would struggle with dynamic workflows" | Dynamic loops; cross-app KV sharing |
| L803 | Autellix | 8 A100 x 1 (8B on 1, 70B on 4, 180B on 8) | Falcon-180B | Programs sampled from ShareGPT/BFCL/LATS, Poisson arrivals | "we synthesize a trace by randomly sampling programs" | Closed-loop, skewed real sessions; multi-node |
| L804 | InferCept | up to 4 A100 x 1 | Llama3-70B | Mixed datasets; chatbot interception times estimated | "We leave the comparison of these scheduling policies to future work." | PD-disaggregation; multi-node; real tool gaps |
| L805 | Continnum (Continuum) | 1 A100, 1 B200, 4 B200; 8xH100 rollout; internal H100 testbed | Llama-3.1-70B (GLM-4.5-fp8 rollout) | GPT-5-collected SWE-bench/BFCL traces with Poisson arrivals; one real SWE agent run | "Extending Continnum to support such workloads is an important direction for future work." | Non-linear flows (branches, async multi-agent, context folding) |
| L806 | KVFlow | 1 A10G or 1 H100 | Qwen2.5-32B | Random-token prompts; PEER simulation with LLM-made prompts | "the relative gain from KVFlow diminishes" (with more output tokens) | Multi-GPU; many concurrent workflows at cluster scale |
| L807 | CachedAttention | 4 A100 x 1, PCIe Gen4, DRAM+SSD | LLaMA-70B | ShareGPT conversations | (truncation invalidates saved KV; handled by design) | Shared host tier across many sessions/nodes |
| L808 | Pensieve | up to 4 A100 x 1 | Llama 2-70B | ShareGPT (real), UltraChat (synthetic) | (none stated) | Agent tool gaps; multi-node |
| L809 | XGrammar | RTX 4090 (mask); 1 H100 (end-to-end) | Llama-3.1-8B | JSON-mode-eval plus synthetic XML/Python | (none stated) | Batch 256+, mixed schemas, short step times |
| L810 | XGrammar-2 | 1 RTX 5090 (end-to-end); 1 B200 (accuracy) | Llama-3.1-8B | Agentic tool-calling formats | (single-thread engines) | Datacenter step times; tenant schema mix |
| L811 | AsyncLM | 1 RTX 4090 | Llama-3.2-3B (local) | Generated DAG tasks | "Preliminary work. Under review." | Interrupts within a large shared batch |
| L812 | PASTE | 8 A100 x 1 (motivation) | Qwen-DeepResearch-30B | Real agents (VirtualLab, Qwen DR, gemini-cli) | tool split measured "with no request queueing or resource contention" | Speculation cost under shared GPUs and sandboxes |
| L813 | TraceLab | n/a (trace) | Claude, Codex | Own developers' coding-agent logs | "may not fully generalize to other organizations" | Provider-side cache behavior invisible |
| L814 | Semantics, Workflows, and Infrastructure | over 10k GPUs (trace) | n/a | 11.7M production requests, 2 weeks | Open questions 1 to 3 (retention, episode scheduling) | No system evaluated |
| L815 | Metastability in Agent Serving | H100 NVL 1P1D; H200 1P3D; 2P6D in simulation | Qwen3.6-35B-A3B | Terminal-Bench/SWE-bench Pro trajectories, Poisson sessions | "The evaluated trajectories consist of independent sessions." | Dependent parent-child sessions; >1P real hardware |
| L816 | Coda | 1 A100; 4 A100; 16 A100 x 2 nodes (IB 50 GB/s) | not extracted | Coding-agent trace replay | (no limitations section) | Newer hardware; larger pools |
| L817 | EfficientAgent | 8 H20 x 1 (TP8); also 8 RTX 3090, 2 and 8 H800 | Qwen2.5-Coder-32B / Qwen3-Coder-30B-A3B | SWE-bench Verified replay plus live runs | (active pool at most 16) | Working set with cross-node routing |
| L818 | ConServe (Observation, Not Prediction) | 4 A40 x 1, power caps emulate older GPUs | Qwen3-0.6B (served) | swe-agent traces replayed | (power caps "to simulate" heterogeneity) | Real KV footprint of large models; real heterogeneous GPUs |
| L819 | From LLM Inference to Agentic Workloads | API models; 8 4090D for RAG | DeepSeek-V4-Pro (self-served) | Benchmark suite of real agent apps | prefix reuse "drop to 1% or lower" for context-rewriting apps | n/a (characterization) |
| L820 | Trie Automata | A100 | Qwen3-8B | Public classification plus synthetic tools | "End-to-end throughput is measured only on vLLM" | Nested schemas; measured (not assumed 10 ms) step times |
| L821 | Parser Stack Classification | 1 A100 40GB, 1 CPU thread | not extracted | Grammar benchmarks | "requires preprocessing to construct the DFA" | Multi-thread; large batch on fast GPUs |
| L822 | GRID | 1 H100 SXM5 | 7B | SQL (Spider) | compute isolation "noted as future work" | Many concurrent cold schemas; batch above 32 |
| L825 | SAGA | 8 A100 x 8 nodes (64 GPUs), IB 200 Gbps | Llama-3-70B only | SWE-bench, WebArena, BurstGPT-derived synthetic tenants | "Empirical evaluation uses Llama-3-70B-Instruct only" | Real production arrivals; over-subscription |
| L826 | ForkKV | 1 L40; 2 RTX 5000 | Qwen2.5-14B | ReAct and other agent patterns | (none extracted) | Large pools; retention timing |

Follow-up and engineering sources: L823 (Gram2Token abstract), L824 (vLLM structured-output source), L827 (Dynamo agentic-inference doc).

## Seeds

### H1. Grammar-mask cost against short decode steps at scale
- **Source kind:** small-scale eval (L809, L810, L821) plus limitation (L820).
- **Question:** When step time gets short and batch size is large, how much of the step budget does CPU-side grammar-mask generation take? Short steps come from B200 or FP4, from tensor parallelism, or from small-active-parameter MoE. The batch here is 256 or more, with many distinct tool schemas from many tenants. Do current overlap and thread-pool designs still hide that mask time?
- **Why open and scale-sensitive:** Mask cost is per request and runs on the CPU, and it grows linearly with batch size. Step time shrinks with faster hardware. The ratio of the two therefore grows exactly where deployments are heading. Most published numbers use one desktop CPU thread and an RTX 4090 or 5090 (L809, L810), a single CPU thread (L821), or a fixed assumed 10 ms forward pass (L820). Even then, L820 measures LLGuidance at 37% and XGrammar at 7.8% of the step at batch 128. GRID (L822) shows a cold schema slowing co-batched TPOT by about 34% at only batch 32 on an H100. vLLM parallelizes bitmask filling only above 128 structured requests and caps it at 8 threads (L824).
- **Follow-up searches:** "vLLM github issue structured output guided decoding CPU overhead large batch throughput xgrammar bitmask"; "GPU-accelerated grammar constrained decoding token mask computed on GPU batch serving 2026 arxiv"; earlier "arxiv 2025 structured generation constrained decoding overhead batch serving grammar mask GPU llguidance XGrammar comparison".
- **Later work found:** Gram2Token [L823] moves grammar transitions to GPU tables because CPU control flow "become[s] bottlenecks under continuous batching". Only its abstract was opened, so its scale is unknown. GRID [L822] reports interference at batch 32. The trie paper [L820] covers flat enums only. None of these measures mask time as a share of measured step time on B200/FP4 or at batch 256+ with mixed schemas. Not answered.
- **Smallest hardware that keeps the effect:** one GPU serving a small model, about 0.6B to 4B, at batch 128 to 256. The quantity that matters is the ratio of mask time to step time, and a small model gives the short step that a big model gets on B200. A host with few cores makes the CPU side visible.

### H2. KV retention across tool calls for dependent and non-linear agent sessions
- **Source kind:** future work (L805) and limitation (L815, L825).
- **Question:** A parent agent waits while its subagents run. How should the engine retain or offload the parent's KV, and how should it order the children? The children's progress gates the parent's reuse, and fan-out branches share a prefix. Does a per-request TTL (Continuum) or per-session admission (Basin) still work when session lifetimes are coupled, especially under PD disaggregation?
- **Why open and scale-sensitive:** Continuum says non-linear flows such as speculative branches, async multi-agent work and context folding are "an important direction for future work" [L805]. The metastability paper says "The evaluated trajectories consist of independent sessions" [L815]. SAGA degrades on dynamic multi-agent frameworks [L825]. Dynamo's doc says harnesses fan out to parallel subagents, but v1.5.0 has no TTL pinning [L827]. The cost of wrong retention grows with memory pressure, with fan-out width, and with the number of decode instances a parent and its children are spread over.
- **Follow-up searches:** "subagent parent child agent KV cache sharing serving system 2026 arxiv non-linear agent workflow KV retention"; "llm-d OR Dynamo agentic workloads KV cache retention tool call pinning session-aware routing RFC".
- **Later work found:** ForkKV [L826] shares KV across LoRA agents by copy-on-write on one L40. It deals with sharing, not with retention timing. Dynamo [L827] exposes priority and osl hints only. No llm-d RFC turned up. Not answered.
- **Smallest hardware that keeps the effect:** 1 GPU with a KV memory cap reproduces the retention trade-off for a parent and its children. The PD and placement part needs 2 GPUs (1P1D), as in L815.

### H3. Program-level scheduling under real agent arrival structure
- **Source kind:** small-scale eval (L803) threatened by a production trace (L814).
- **Question:** Do program-level attained-service policies such as PLAS/ATLAS keep their 4-15x gain over FCFS on real agent traffic? Real traffic means closed-loop sessions, highly skewed request volume per session, rare overlap among sibling calls, and human or tool think-time gaps. Autellix tested sampled programs with Poisson arrivals instead.
- **Why open and scale-sensitive:** Autellix ran on one 8xA100 node with synthesized Poisson program arrivals [L803]. The production trace from over 10k GPUs reports "rare execution overlap among logical sibling requests" and skewed session volume [L814]. That weakens the multi-threaded (ATLAS) case and could change PLAS's head-of-line gains. SAGA scales to 64 A100 but uses SWE-bench, WebArena and BurstGPT-derived synthetic tenants, and it gives up about 30% throughput [L825]. PASTE's tool-latency share was measured without contention [L812].
- **Follow-up searches:** "program-level agent scheduling evaluated on production agent trace closed-loop sessions Autellix comparison 2026"; "arxiv 2025 serving LLM agents KV cache tool call multi-agent workflow scheduling SGLang vLLM".
- **Later work found:** SAGA [L825] partly answers the node-count question but not workload realism. Continuum [L805] beats Autellix on GPT-5-collected traces, but still with Poisson arrivals. L814's trace is not released yet ("plan to release"). Not answered.
- **Smallest hardware that keeps the effect:** 1 GPU with an 8B model, replaying closed-loop sessions with skewed per-session volume. The multi-engine part of the question needs at least 2 engines.

### H4. Metastable cache traps beyond one prefill instance
- **Source kind:** small-scale eval and limitation (L815).
- **Question:** Do surge-induced trapped states persist or vanish with more prefill and decode instances? With a cluster-wide KV-block index and cache-aware routing (L827), cache and sessions spread over many workers.
- **Why scale-sensitive:** The real-hardware runs are 1P1D and 1P3D only, and 2P6D is simulation [L815]. With more instances, routing could diffuse the feedback loop, or migration and cold caches could deepen it.
- **Searches:** covered by the H2 searches. No later work found.
- **Smallest hardware:** 2 GPUs (1P1D) reproduce the trap. Testing the scale effect needs at least 2P plus several D, about 4 to 8 GPUs.

### H5. Conversation pinning and host-tier sizing with realistic per-session KV
- **Source kind:** small-scale eval (L818, L817).
- **Question:** ConServe's rule commits a conversation to one decoder for its lifetime. Does it still win when each conversation's KV is gigabytes? EfficientAgent's working-set rule held for at most 16 agents on one node. Does it still hold with cross-node routing?
- **Why scale-sensitive:** ConServe served Qwen3-0.6B on 4 A40s and emulated older GPUs with power caps [L818], so KV per conversation was tiny. Coding sessions replay huge prefixes with about 96% hit rates [L813], and context-rewriting agents drop to 1% reuse [L819].
- **Searches:** "arxiv characterization of agentic coding workload traces KV cache reuse prefix inference serving 2025 2026". Related work found: Coda [L816] (16 A100 over 2 nodes). Not answered.
- **Smallest hardware:** 1 node with 4 GPUs and a model of 30B or more, so that decoder KV memory actually binds.

## Coverage
- **Searched:** program-aware scheduling (Parrot, Teola, Autellix, SAGA), KV retention across tool calls (InferCept, Continuum, KVFlow, EfficientAgent, Metastability, Coda, ConServe, ForkKV), multi-turn caching (CachedAttention, Pensieve), coding-agent traces (TraceLab, production trace, agentic characterization), constrained decoding (XGrammar, XGrammar-2, Trie Automata, PSC, GRID, Gram2Token, vLLM source), and function calling (AsyncLM, PASTE). Engineering sources: vLLM structured-output source and the Dynamo agentic-inference doc.
- **Not opened or not used:**
  - "Understanding KV Residency in Production-Scale Agentic LLM Workloads" (2610.22863): arXiv has no HTML version for it, and the PDF was not tried. Not in the ledger.
  - Ayo was not found as a separate paper. Teola is covered.
  - The llguidance repo and any llm-d RFC were not opened. A search found no llm-d RFC.
  - The SGLang compressed-FSM paper was not used as a seed source.
  - vLLM issue #3567 was seen only in a search snippet and is not in the ledger.
  - Gram2Token: only its ICML abstract page was read.
  - The Autellix NSDI'26 venue appeared in a search snippet only, so the ledger records the arXiv version.
- **Not extracted:** Coda's largest model and PASTE's Table 1 hardware.
