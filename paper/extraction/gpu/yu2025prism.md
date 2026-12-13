# Prism: Prism: Cost-Efficient Multi-LLM Serving via GPU Memory Ballooning
- yu2025prism / sharing-loading / 2025 / OSDI 2026

## Problem
Providers must keep many LLMs available, including low-volume ones. Production traces show a "bursty-group" pattern: sets of models become active together and the sets shift over time. Space sharing and time sharing each fit only part of that pattern, so operators trade SLOs against efficiency.

## Mechanism
Elastic memory unifies space and time sharing. A balloon driver, kvcached, sits between the engine and GPU memory. Engines reserve virtual address space and physical pages are mapped on demand for weights and KV cache, so memory moves between co-located models as load shifts. On top: fast model activation, and placement by a KV Pressure Ratio (SLO-weighted token rate over shared KV memory). TTFT is given priority. Built on SGLang.

## Step budget part
Requests sharing one decode step (batch size). KV memory moves to the model that is busy now, so its batch can grow while idle models hold little memory.

## Evaluated under
- Hardware: 4 nodes, each with 8 H100-80G (NVLink), 100 Gbps Ethernet. Up to 32 H100.
- Models: 58 LLMs of varied architecture and size.
- Workload: two production traces.
- SLO: per model, the P95 TTFT and TPOT measured on dedicated GPUs (TTFT 0.04 s to 0.13 s, TPOT 5.2 ms to 50.9 ms), multiplied by a scale factor. Metrics: TTFT and TPOT attainment and total throughput.
- Baselines: static partition, MuxServe++ (MuxServe ported to SGLang with kvcached), QLM, ServerlessLLM.

## Results
- Up to 3.3x higher TTFT SLO attainment and 2x higher TPOT SLO attainment with the same GPUs.
- At the same SLO attainment: over 2x lower cost, or 3.5x more requests.
- The authors state kvcached is deployed across 10K+ GPUs.

## Limits
- Compute interference is not separated from memory contention; gains come from memory elasticity, not from filling idle SMs in a decode step (R09:L22).
- Deployment claims are reported by the authors (R09:L22).
- The paper says general GPU-sharing systems "cannot be directly compared" and are left out.

## Stated future work
not found

## Engine support
merged in vLLM and SGLang through kvcached: the open-source release v0.1.6 (Oct 2026) integrates with vLLM v0.30 and SGLang v0.5.20 (R09:L41). It is a separate project that hooks into the engines, not code in their main trees.

## Sources
- R09:L22, R03:L64, R08:L292 (OSDI), R09:L41
- https://arxiv.org/html/2505.04021 (v3; abstract, Sec. 1, 6, 7.1); arXiv comment "OSDI'26"
