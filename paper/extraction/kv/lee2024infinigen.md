# InfiniGen: InfiniGen: Efficient Generative Inference of Large Language Models with Dynamic KV Cache Management
- lee2024infinigen / token-eviction / 2024 / OSDI 2024
## Problem
In offloading-based systems the KV cache lives in CPU memory and must be fetched over PCIe each step. Permanent eviction policies lose accuracy and do not use the link well.
## Mechanism
Before each layer, run a small "rehearsal" with the current layer's input and part of the next layer's query weights and key cache to predict which tokens matter. Prefetch only those KV entries to the GPU. Query and key weights are modified offline to make the prediction cheaper.
## Step budget part
Bytes read per decode step. Only the selected KV entries are moved to the GPU and attended.
## Evaluated under
1 NVIDIA RTX A6000 48GB, Intel Xeon Gold 6136, 96 GB DDR4, PCIe 3.0 x16. Models: OPT 6.7B/13B/30B, Llama-2 7B/13B. Tasks: COPA, OpenBookQA, WinoGrande, PIQA, RTE, WikiText-2, PTB, PG-19. Environments: CUDA UVM and FlexGen, with KV in CPU memory. Batch sizes used include 4, 8 and 20. Baselines: FlexGen and UVM with the full cache, and prior KV cache management methods on the same offloading system (H2O is one of them; the full list was not captured in the fetched sections).
## Results
Up to 3.00x faster than prior KV cache management methods on an offloading-based system, with better accuracy (abstract).
## Limits
Ledger: offloading setting (FlexGen style), not continuous-batching GPU serving; no workload-shift test; the transfer it hides does not exist on unified memory (R01:L149, R03:L22).
## Stated future work
not found
## Engine support
research code only (implemented on FlexGen). No engine row in the ledger.
## Sources
R01:L149, R03:L22; https://arxiv.org/html/2406.19707; arXiv API comment "OSDI 2024".
