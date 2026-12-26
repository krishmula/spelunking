# R08 scope

- R identifier: R08. Started 2026-12-02. Status: closed 2026-12-02 with survivor C4' (MEASURE-FIRST, in dossier.md) and runner-up C2' (MEASURE-FIRST); no experiment run.
- Topic: T-04, GPU underutilization.
- Lenses (selected by us; Krishna supplied the topic and the extraction method, not lenses): L-04 scheduling and admission control, L-06 resource disaggregation, L-10 load balancing and elasticity, L-11 isolation and multi-tenancy, L-16 hardware-aware placement, L-17 power/capacity constraints.
- Kstack: plugin version 0.2.0, commit c8fada9.

## Method requested by Krishna

Sweep a wide range of GPU-utilization papers. Extract three kinds of gap seed from each paper:

1. Future work the authors name.
2. Limitations the authors state.
3. Evaluation scale: GPU count, node count, model sizes, and whether workloads were real traces. A mechanism whose benefit plausibly depends on scale but was shown on one GPU or one node is a "not proven at scale" seed.

A seed is a lead, not a gap. Every seed still faces both adversarial passes: later work may already have done the named future work or the scaled evaluation.

## Goals, timeline, compute

- Masters-thesis direction; one-year-thesis defaults (concrete mechanism, reproducible evaluation, strong baseline, measurable claim, open-source path, first kill-test within about a month).
- Nothing runs before Krishna writes a prediction (lab rule). This record designs kill-tests and does not run them.
- Local: MacBook Air M5, 16 GB unified memory. Colab single CUDA GPU available since 2026-10-12. Real or multi-GPU access unconfirmed (Krishna, 2026-10-14).
- The method itself biases toward scale questions, which this hardware cannot settle. Each candidate records the smallest configuration that preserves its phenomenon, and the compute blocker separately from merit.

## Prior records

- R07 audited lab papers across T-01 to T-04 and killed an FA4 varlen sort question for GPU kernels (R07 frontier/gpu.md). R07 covered FlashAttention-3/4, FlexAttention, FlashInfer and POD-Attention. Those are context, not evidence here; any source cited in R08 is reopened this session.
- R01, R03 to R06 are T-01 and T-02. E00 step budget (Apple, Qwen3-4B) cannot establish a CUDA result.

## Coverage

Frontier: six parallel sweeps, each auditing papers for future work, limitations and evaluation scale (`frontier/A.md` to `F.md`, ledger L1-L525). Pass 1 kill searches added L601-L721 (`pass1/`).

| Cluster | Sweep | Ledger | Status | Limits |
|---|---|---|---|---|
| GPU sharing and multi-tenancy (L-11, L-04) | A | L1-L26 | Investigated | Springer MPS/MIG study behind login; no vLLM/SGLang green-context issues found |
| LLM serving prefill/decode and disaggregation (L-06, L-10) | B | L101-L126 | Investigated | Several long pages read to 100k chars; HeteroScale, FluidPD, RAPID-Serve abstract only |
| Kernel-level utilization: megakernels, overlap, launch (L-16) | C | L201-L224 | Investigated | Nine rows abstract-only; Concerto not opened |
| Training clusters and RL post-training (L-04, L-10) | D | L301-L323 | Investigated | Lucid paper body not opened; WEAVE, DORA, CoPRIS not opened |
| Utilization traces and power (L-17) | E | L401-L420 | Investigated | No 2025-2026 Meta/ByteDance/Microsoft utilization study found; GreenLLM, throttLL'eM unopened in sweep |
| Multi-model, serverless, multi-LoRA (L-10, L-06) | F | L501-L525 | Investigated | C2CServe abstract only; HAMi limits unverified |

Uninvestigated: non-NVIDIA accelerators beyond one AMD report, training-side compiler work, vendor-private fleet data. Of about 75 papers audited, most LLM-serving mechanisms were evaluated on one node (8 GPUs or fewer) with Poisson or scaled-Poisson arrivals; the exceptions are production-deployed systems (Aegaeon, HeteroScale, MegaScale, RollMux, Valve).
