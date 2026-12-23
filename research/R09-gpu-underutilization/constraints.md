# R09 constraints

- R identifier: R09. Started 2026-12-02. Status: closed 2026-12-02, no survivor.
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

- Ledger L1-L126, all opened 2026-12-02. Frontier slices in `frontier/`; pass 1 searches in `frontier/p1-*.tsv`;
  pass 2 panel in `pass2/panel.md`.
- L-04 scheduling: investigated. Host overlap (async scheduling, overlap schedulers), kernel-boundary cost and
  megakernels, PDL, online/offline per-step admission.
- L-06 disaggregation: investigated inside one GPU (SM multiplexing of prefill and decode). Disaggregation across GPUs
  checked briefly (L54, L76, L78). Attention offload to memory-rich devices uninvestigated.
- L-10 elasticity: investigated. Fleet traces, autoscaling signals, scale to zero, standby harvesting, shadow engines.
- L-11 multi-tenancy: investigated. Multi-model pooling, MPS/MIG/time-slicing interference, decode co-runners, agent
  KV idling.
- L-17 power: investigated. DVFS for decode, power capping, oversubscription.
- Uninvestigated or brief: training-cluster utilization, multi-node TP/EP communication idle, MoE expert imbalance,
  non-NVIDIA hardware except one AMD blog (L72), speculative decoding as a filler of idle compute (covered by R04-R06).
- Search limits: `gh` CLI was unavailable to subagents, so PR comment threads were read only where the page loaded.
  The pass 2 panel lacked a non-Anthropic reviewer (`pass2/panel.md`).
