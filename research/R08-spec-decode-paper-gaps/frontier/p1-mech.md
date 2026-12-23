# Pass 1 threat search: C4, C5, C8

Fetched 2026-12-02. New rows L280 to L302 are in `p1-mech.tsv`. Existing ids are cited where they settle an attack.

Callo check [L65], reopened: the mechanism is target-model drafting on repositioned invalidated KV while exact re-prefill streams in layer by layer, then verification on exact KV. The adapter sentence is verbatim: "Whether a cache computed before an adapter switch also drafts well remains open." It appears only in the Discussion. Experiments cover context edits in SWE-agent sessions only. Reported gain: 1.05 to 1.19 times over vLLM for all requests at moderate load, on a two-GPU P/D testbed.

## C4. Does a KV cache computed under another LoRA adapter draft well?

| Attack | Outcome | Ledger | Reason |
|---|---|---|---|
| 1 Novelty | Survives | L65, L280, L281, L282, L283, L76 | No opened source drafts on another adapter's KV and verifies under the target adapter. Callo leaves the case open, and aLoRA, DroidSpeak and L76 reuse KV without verification. |
| 2 Adjacent work | Narrows | L65, L283 | Drafting on approximate KV and verifying on exact KV already exists in Callo (edits) and VeriCache (compression, remote prefix caching). Porting it to adapter mismatch is engineering, so only the acceptance of adapter-mismatched KV is new. |
| 3 Combination | Narrows | L65, L284, L282 | The only new constraint is the shape of the error. An adapter perturbs every position and every layer, while a Callo edit is local. KV patching shows that fine-tuned behaviour rides on template and system-prompt KV, so acceptance may fall short of Callo's 65% full-window rate. |
| 4 Simplicity | Narrows | L280, L281, L285 | aLoRA removes the miss for retrainable adapters (over 100 times TTFT). Base-trained drafters transfer zero-shot to fine-tuned targets (L285). Only already-trained standard LoRA remains. |
| 5 Scale | Open | L65, L289 | The gain needs spare decode capacity while adapter B prefills. On one GPU, drafting competes with that prefill. Misses grow with adapter count (L289, simulation). Measure the overlap. |
| 6 Oracle | Open | L65, L76 | The bound hides about one prefill (489 ms at 8k on 1.7B, L76) behind the first k tokens. The closest system gets 1.05 to 1.19 times end to end (L65). Whether the heuristic 20% holds outside long prefixes is unmeasured. |
| 9 Relevance | Survives | L286, L287, L288, L289 | Engines key prefix blocks by adapter. SGLang maintainers expect the same prompt under several adapters. Same-name adapter reload in vLLM leaves the old adapter's KV resident (L287), which is Callo's exact adapter-switch case. |
| 10 Scoop | Open (risk high) | L65 | The Callo authors posed this question in November 2026 and own the mechanism. They are the most likely to publish it next. |

Recommended verdict: **NARROW** to "teacher-forced acceptance of adapter-B greedy output when attention reads adapter-A, base, or pre-update adapter KV, for standard LoRA." Treat it as a measure-first screen and feed the result to Callo's mechanism. Kill it if full-window acceptance falls well below Callo's 65%, because what remains is Callo plus a new invalidation source.

## C5. Speculative reasoning under many concurrent requests on one GPU

| Attack | Outcome | Ledger | Reason |
|---|---|---|---|
| 1 Novelty | Narrows | L290, L294, L113 | No opened source runs SpecReason-style step drafting at batch 16 to 64 (L294 states the gap). SpecScale already builds serving for speculative step-level search at 16 to 128 concurrent requests. |
| 2 Adjacent work | Kills (dynamic KV split part) | L291, L292, L293 | Elastic KV shared between colocated models exists as kvcached (Prism, OSDI 2026) and an SGLang elastic pool. The "shared, dynamic KV pool" in the research question is engineering. |
| 3 Combination | Narrows | L290, L139 | Batching plus step speculation does create a coupling: verification calls become frequent and fragment batches (L290). SpecScale already answers part of it with lazy batched verification. |
| 4 Simplicity | Narrows | L295, L115, L172 | At matched accuracy, SpecReason (s=9) averages 0.96 times even at low load (L295), so SpecReason is the wrong base mechanism. The baseline to beat is token-level SD or ConfSpec/Lookahead Reasoning. |
| 5 Scale | Open | L290, L172, L173 | Naive step speculation loses past 8 requests in L290, and token-level SD erodes with load. Step drafting cuts base-model decode tokens rather than adding verify work, so its scaling may differ. Measure it. |
| 6 Oracle | Open | L113, L295 | The upper bound is the share of steps the small model writes (38 to 80% in L113) minus base verification prefill. No batch-level bound has been computed yet. |
| 9 Relevance | Survives | L294, L113 | Reasoning serving is real load, and the open repo runs two vLLM engines with a static split. |
| 10 Scoop | Open (risk medium) | L113, L290 | The SpecReason authors plan pipelining, and SpecScale's group is close. |

Recommended verdict: **NARROW** to "does matched-accuracy step-level speculation (ConfSpec or Lookahead Reasoning) still beat token-level SD in goodput at batch 16 to 64 on one GPU?" Treat it as MEASURE-FIRST: replay traces through a step-time model, and use kvcached as the KV pool instead of contributing one.

## C8. Fairness when one drafter serves many targets

| Attack | Outcome | Ledger | Reason |
|---|---|---|---|
| 1 Novelty | Survives | L66, L71, L296, L299 | No opened source schedules a shared drafter for fairness across targets. SPECTRE's rule only separates speculative from regular traffic, and L299 addresses task disparity for one pair. |
| 2 Adjacent work | Kills | L297, L298, L301 | Per-tenant fair queueing, weighted preemption and SLO-deadline ordering are standard LLM-serving components. A drafter queue is one more FIFO to replace, which is engineering. |
| 3 Combination | Narrows | L66 | The one new coupling: a target's service demand on the drafter depends on its acceptance rate, so fair-share weights interact with acceptance. This is a parameterization detail, not a new constraint. |
| 4 Simplicity | Narrows | L66, L296 | StarSD's N_max admission rule and SPECTRE's every-K-steps rule are simple baselines already in print. Weighted round-robin likely gets most of the benefit. |
| 5 Scale | Open | L66 | In StarSD, drafter wait grows from 0.01 to 22.3 ms past full load against a 1.4 ms draft step. The harm per low-acceptance target is unmeasured. |
| 6 Oracle | Narrows | L66 | Fairness redistributes a fixed drafter capacity, so the p99 gain for one target is bounded by its share imbalance at equal throughput. Admission control already caps total wait. |
| 9 Relevance | Kills | L66, L71, L296 | Shared drafters serving several targets appear only in research prototypes. SPECTRE pairs one target per drafter in its experiments. No production trace, issue or engineering post shows this contention. |
| 10 Scoop | Survives (risk low) | L296 | No converging RFC was found. |

Recommended verdict: **KILL**. The fix is fair queueing that already exists (L297, L298, L301) applied to a drafter queue, simple admission rules already exist (L66, L296), and no real deployment shows the problem.

## Queries run

- Opened Callo [L65]; searched "Activated LoRA aLoRA KV cache reuse base model arxiv" and "DroidSpeak cross-LLM KV cache sharing fine-tuned models"
- Exa: speculative decoding using reused KV from the base model or another LoRA adapter as the draft, verified by the fine-tuned target
- Exa: approximate KV cache reuse plus speculative verification, lossless prefill skip
- Web: vllm github issue prefix caching shared across LoRA adapters; Exa: vLLM/SGLang prefix cache not shared between LoRA adapters
- Exa: serving system for speculative reasoning, many concurrent requests, step-level speculation goodput
- Exa: SpecReason batched serving throughput, step-level speculative reasoning under load
- Exa: step-level speculative reasoning speedup diminishes at large batch size
- Exa: speculative reasoning serving with dynamic KV sharing for a small and a large model on one GPU
- Exa: kvcached elastic KV cache shared between colocated LLMs
- Exa: shared draft model serving multiple targets, fairness scheduling, tail latency
- Exa: drafter shared across tenants or verifiers, per-target scheduling, weighted fair queueing, SLO
- Opened: aLoRA, the aLoRA serving engine, DroidSpeak, VeriCache, KV-Cache Patching, SPECTRE, SpecScale, the SpecReason review, ConfSpec (the PDF parse failed, so its quote comes from Exa-retrieved text)
