# Correctness Forensics for Batch Speculative Decoding: Diagnosing the Ragged Tensor Problem
- bibkey: zhang2025correctness / group: under-load / year: 2025 / venue: Findings of EMNLP 2026
## Problem
In a batch, requests accept different numbers of draft tokens. Position IDs, attention masks and the KV cache go out of sync (the ragged tensor problem). Throughput numbers hide the resulting output errors.
## Mechanism
State two invariants that batching with a contiguous KV layout must keep: rectangular alignment, and matching positions and KV entries. EqSpec realigns the batch after every verification round. EXSpec schedules sequences of the same length together so no realignment is needed.
## Step budget part
Adds draft model forward passes plus a realignment step after each verification round. The paper measures realignment overhead growing faster than linearly, reaching 40% at batch 8.
## Evaluated under
- Hardware: NVIDIA A100 80GB; a vLLM check on H100.
- Stack: PyTorch 2.7, Hugging Face Transformers 4.51.3.
- Pairs: Vicuna-7B with a 68M draft; Qwen3-8B with Qwen3-0.6B; GLM-4-9B with a 0.6B draft; FP16.
- Benchmark: SpecBench, plus a multi-turn workload.
- Batch size: several batch sizes; headline at batch 8. A separate test simulates dynamic request arrivals with multi-turn conversations.
- Draft length: five tokens per round. Prompt length: not found.
- Sampling: greedy.
- Baselines: batch 1 speculation in Transformers; published batch implementations BSP and DSD; autoregressive decoding.
## Results
EXSpec reaches 3x throughput at batch 8 on SpecBench and 64% higher throughput than EqSpec in one table. Outputs match batch 1 non-speculative decoding exactly in 90.8% to 97.3% of cases. EXSpec has 1.5x to 7.7x worse P90 and P99 latency because requests wait for partners of the same length. BSP and DSD produce repeated tokens or unknown-token symbols under greedy decoding.
## Limits
The authors state the study "is limited to the contiguous KV-cache setting; we do not integrate EqSpec or EXSpec into continuous-batching systems such as vLLM or SGLang", that the advantage "is confined to moderate batch sizes", and that bit-exact identity is not reached. Ledger (R04:L292): "several" implementations, not all. Ledger (R08:L21): no results in vLLM or SGLang with paged KV.
## Stated future work
The paper "suggests future work on improving KV-cache locality within the cross-batch framework" (R08:L21).
## Engine support
research code only (Hugging Face Transformers based). The paper reports that vLLM v1, which has a paged layout, is output-equivalent on H100.
## Sources
- Ledger rows for this paper: R04:L292, R05:L181, R08:L21
- Fetched in this run: https://arxiv.org/html/2510.22876 ; arXiv API record for arxiv:2510.22876
