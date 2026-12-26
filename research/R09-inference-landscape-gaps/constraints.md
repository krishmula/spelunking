# R09 scope

- R identifier: R09. Started 2026-12-02. Status: closed at dossier 2026-12-02 (survivor C5'', MEASURE-FIRST; no experiment run).
- Topic: T-05, inference engineering, whole landscape. Krishna asked to cover the entire field rather than one topic.
- Lenses (selected by us; Krishna supplied the topic and the extraction method, not lenses): L-03 preemption and recovery, L-04 scheduling and admission control, L-05 caching and memory hierarchy, L-06 resource disaggregation, L-08 speculative execution, L-10 load balancing and elasticity, L-11 isolation and multi-tenancy, L-14 fault tolerance, L-16 hardware-aware placement, L-17 power/capacity constraints. The landscape is broad, so ten of seventeen lenses apply; L-01, L-02, L-07, L-09, L-12, L-13, L-15 were not selected for candidate generation.
- Kstack: plugin version 0.2.0, commit c8fada9.

## Method requested by Krishna

Sweep the inference-engineering literature across every major area. From each paper extract:

1. Future work the authors name.
2. Limitations the authors state.
3. Evaluation scale: GPU model and count, nodes, interconnect, largest model, real or synthetic workloads. A mechanism whose benefit plausibly depends on scale but was shown small is a "not proven at scale" seed.

A seed is a lead, not a gap. Every seed faces both adversarial passes.

## Goals, timeline, compute

- Masters-thesis direction; one-year-thesis defaults (concrete mechanism, reproducible evaluation, strong baseline, measurable claim, open-source path, first kill-test within about a month).
- Nothing runs before Krishna writes a prediction (lab rule). This record designs kill-tests and does not run them.
- Local: MacBook Air M5, 16 GB unified memory. Colab single CUDA GPU available since 2026-10-12. Real or multi-GPU access unconfirmed.
- The scale-seed method biases toward questions this hardware cannot settle. Each candidate records the smallest configuration that preserves its phenomenon, with the compute blocker separate from merit.

## Prior records

- R01, R03 (T-01 KV cache), R04 to R06 (T-02 speculative decoding), R07 (lab-paper assumptions across T-01 to T-04). R08 (T-04 GPU underutilization, same scale-seed method) is open in parallel and untracked; R09 does not cite it as evidence and leaves its files alone. Prior kills are context; any source cited in R09 is reopened this session.
- Prior kills carried as context: adaptive speculation length, draft-state loss on preemption, suffix-cache sizing (R04); KV design-space tweaks (R03); FA4 varlen sort (R07).
- E00 step budget (Apple, Qwen3-4B) cannot establish a CUDA result.

## Frontier sweeps

Fourteen parallel sweeps, one per area, each with its own ledger id range (sweep A uses L101+, B L201+, ... N L1401+):

| Sweep | Area |
|---|---|
| A | Serving engines, batching and request scheduling |
| B | Prefill/decode disaggregation, KV transfer and KV storage tiers |
| C | Quantization and low-precision inference |
| D | Kernels, compilers, megakernels, host overhead |
| E | Mixture-of-experts inference |
| F | Multi-GPU and multi-node parallelism and communication |
| G | Cluster serving: autoscaling, cold start, routing, LoRA, multi-model, heterogeneous GPUs |
| H | Agentic, compound and multi-turn workloads; structured output |
| I | Reasoning, test-time compute and RL rollout inference |
| J | Workload characterization, energy, power and cost |
| K | New architectures and modalities: hybrid/SSM, diffusion LLMs, multimodal |
| L | Edge, offloading and non-NVIDIA hardware |
| M | Correctness, determinism, reliability and fault tolerance in serving |
| N | 2025-2026 KV compression, sparse attention and speculative decoding (recheck of T-01/T-02 for scale seeds) |

## Coverage

Frontier: 400 ledger rows from fourteen sweeps (A 29, B 34, C 22, D 29, E 28, F 27, G 31, H 27, I 26, J 32, K 31, L 27, M 30, N 27), each with a scale audit table and 3-6 seeds in `frontier/<letter>.md`. About 65 seeds in total. Pass 1 added 129 rows (`pass1/`). 6 rows are unverified and cited nowhere.

| Lens | Status | Evidence |
|---|---|---|
| L-03 preemption and recovery | Investigated | C1, C8 (killed); sweeps B, K, M |
| L-04 scheduling and admission | Investigated | C3', C11 (killed); sweep A, I |
| L-05 caching and memory hierarchy | Investigated | C2, C6 (killed), C5'; sweeps B, H, N |
| L-06 resource disaggregation | Investigated | C1 (killed), C13'; sweeps B, E, K |
| L-08 speculative execution | Checked briefly | C12'; sweep N; R04-R06 carried as context |
| L-10 load balancing and elasticity | Investigated | C5', C13'; sweep G |
| L-11 isolation and multi-tenancy | Checked briefly | seed A1 (fairness with shared prefixes) not carried |
| L-14 fault tolerance | Investigated | C1 (killed); sweep M |
| L-16 hardware-aware placement | Investigated | C4', C7', C9 (deprioritized), C12'; sweeps C, D, F, L |
| L-17 power/capacity | Investigated | C10 (killed); sweep J |

Limits:
- Sweeps read long arXiv pages to about 100k characters; appendix text may be missed. Several follow-ups were read at abstract level only (noted per row).
- Areas covered only at seed level, without candidate cards: MoE load balancing at wide EP (E1-E5), multi-node parallelism and comms (F1-F4), DiT/video serving (K4), non-NVIDIA hardware (L5), cross-provider numerical drift (M2). These need 16+ GPUs or 2+ nodes for decisive tests and are uninvestigated as candidates, not rejected.
- Training-side inference (RL rollouts) checked through sweep I only.
- Anthropic, OpenAI and Google internal serving systems have no public papers to audit.
