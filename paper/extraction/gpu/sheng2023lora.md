# S-LoRA: S-LoRA: Serving Thousands of Concurrent LoRA Adapters
- sheng2023lora / sharing-loading / 2023 / MLSys 2024

## Problem
One base model often has many LoRA adapters, one per task or tenant. Merging an adapter into the weights gives one model copy per adapter, so requests for different adapters cannot share a batch and each tenant's GPU share is underused.

## Mechanism
Adapters stay separate from the base model. All adapters are kept in host memory and only those needed by the running batch are fetched to the GPU. Unified Paging manages adapter weights and KV cache in one memory pool to limit fragmentation. A tensor parallelism strategy and custom CUDA kernels run the LoRA computation for a batch whose requests use different adapters and ranks. Base-model work is shared by the whole batch.

## Step budget part
Requests sharing one decode step (batch size). Requests for different adapters run in the same decode step over one base model.

## Evaluated under
- Hardware: one A10G (24 GB), one A100 (40 GB), one A100 (80 GB), and several A100.
- Models: Llama-7B (adapter rank 8, or ranks 64/32/16/8), Llama-13B (ranks 64/32/16), Llama-30B (rank 32), Llama-70B (rank 64).
- Workload: synthetic traces from a Gamma arrival process per adapter, with a power-law spread of rates across adapters (exponent alpha), total rate R, burstiness cv, and prompt and output lengths drawn from ranges such as [8, 512].
- SLO: a request meets the SLO if its first token returns within 6 seconds. Metrics: throughput, average request latency, average first token latency, SLO attainment.
- Baselines: HuggingFace PEFT; "vLLM-packed" (LoRA weights merged into the base model, one vLLM process per adapter on one GPU under NVIDIA MPS); and S-LoRA variants.

## Results
- Up to 4x higher throughput than HuggingFace PEFT and vLLM with naive LoRA serving.
- The number of adapters served grows by several orders of magnitude (thousands on one GPU), limited by host memory.

## Limits
- Applies only when tenants share a base model (R09:L25).
- No isolation between tenants (R09:L25).
- For Llama-70B the authors used non-official architecture parameters and no grouped-query attention.

## Stated future work
not found

## Engine support
research code only for S-LoRA itself (github.com/S-LoRA/S-LoRA, on LightLLM). vLLM serves requests under LoRA adapters next to base-model requests in one engine (R01:L91), but no ledger row shows that it uses S-LoRA's unified paging.

## Sources
- R09:L25, R01:L91
- https://arxiv.org/html/2311.03285 (abstract, Sec. 7.1, 7.2)
