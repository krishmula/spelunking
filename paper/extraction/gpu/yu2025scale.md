# λScale: λScale: Enabling Fast Scaling for Serverless Large Language Model Inference
- yu2025scale / sharing-loading / 2025 / arXiv

## Problem
Serverless platforms must add model instances fast when load spikes. LLMs are large, so starting each new instance (moving and loading the weights) is slow, and requests queue during the spike.

## Mechanism
Weights are multicast between GPU nodes over RDMA. While blocks are still arriving, the receiving nodes form an execution pipeline and serve requests together ("execute-while-load"). λPipe plans the adaptive multicast and builds the pipelines. The system also manages models across GPU memory and host memory so scaling can start from any tier.

## Step budget part
Model loading time. New GPUs start doing forward passes before their copy of the weights is complete.

## Evaluated under
- Hardware: up to 24 H800 GPUs on 12 nodes, 400 Gb/s InfiniBand, 1 TB RAM and 4 TB NVMe per node. Testbed1: 12 nodes with 1 H800 each. Testbed2: 6 nodes with 4 H800 each.
- Models: Llama-2 7B and 13B (Testbed1), Llama-2 70B (Testbed2). k-way transmission with k in {1, 2, 4}.
- Workload: real-world LLM inference traces with bursty rates; trace names were not captured in this run.
- SLO: not found. Metrics: throughput (tokens/s), latency, cost.
- Baselines: ServerlessLLM (re-implemented without Ray Serve cluster management), FaaSNet (binary tree, extended with GPU-direct loading), NCCL.

## Results
- Up to 5x better tail latency and 31.3% lower cost than the baselines on real traces.
- Multicast up to 1.82x faster than FaaSNet and 1.53x faster than NCCL.

## Limits
- Supports only models that fit in the GPUs of one multi-GPU node.
- Needs a fast RDMA network between nodes; it is a cluster mechanism.
- Cost reduction is against other serverless systems, not static provisioning; no fleet utilization numbers (R09:L53).

## Stated future work
"We leave the support for larger models spanning multiple nodes for future work." A performance plateau is also named: "Addressing this performance plateau is part of our future work."

## Engine support
research code only. Related shipped work targets restart, not multicast: NVIDIA Dynamo shadow engines wake in 0.27 s (R09:L88, R09:L90) and SGLang restarts in under a second from a weight cache daemon (R09:L91).

## Sources
- R09:L53, R09:L88, R09:L90, R09:L91
- https://arxiv.org/html/2502.09922 (v3; abstract, Sec. 4, 7.1, 7.2)
