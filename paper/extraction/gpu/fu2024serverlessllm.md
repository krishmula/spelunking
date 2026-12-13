# ServerlessLLM: ServerlessLLM: Low-Latency Serverless Inference for Large Language Models
- fu2024serverlessllm / sharing-loading / 2024 / OSDI 2024

## Problem
Serverless inference frees GPUs when a model is idle, but starting a model is slow. Checkpoints are large, are downloaded from remote storage, and load slowly, so the first request waits a long time.

## Mechanism
Three parts. (1) Fast multi-tier checkpoint loading: a load-optimized checkpoint format and a loader that uses the full bandwidth of the server's storage tiers (for example direct file access). (2) Live migration of running inference, so a new model can start on the server that already holds its checkpoint. (3) A scheduler that places each model where startup time is lowest, using checkpoint locality.

## Step budget part
Model loading time. It shortens the time a GPU spends loading weights before it can run the first forward pass.

## Evaluated under
- Hardware: (i) one server with 8 A5000 GPUs, 1 TB memory, NVMe and SATA SSD arrays, 1 Gbps link to a MinIO store. (ii) a cluster of 4 servers on 10 Gbps Ethernet, each with 4 A40 GPUs and one NVMe SSD.
- Models: OPT, LLaMA-2 and Falcon in several sizes. Cluster tests use OPT-6.7B, OPT-13B and OPT-30B replicated as 32, 16 and 8 "different" models.
- Workload: prompts from GSM8K and ShareGPT, truncated to 2048 tokens. Arrivals from the Azure Serverless Trace, bursty (Gamma, CV=8).
- SLO: none stated in the parts read. Metric is latency including startup.
- Baselines: Safetensors and PyTorch loaders (microbenchmarks); KServe, Ray Serve, and Ray Serve with a local checkpoint cache (cluster).

## Results
- Checkpoint loading 3.6x to 8.2x faster than Safetensors and PyTorch.
- 10x to 200x lower latency than the serverless baselines on OPT models with the Azure-based workload.

## Limits
- GPU busy fraction and fleet GPU-hours saved against always-on serving are not measured (R09:L24, R09:L52).
- It scales per request, which Aegaeon argues causes head-of-line blocking when many models are active (R09:L24).
- Models are loaded one at a time on the I/O path.
- The paper notes its effectiveness "is constrained by resource limitations" in one scenario.

## Stated future work
"exploring concurrent loading on servers with a fairness guarantee is planned for future work."

## Engine support
research code only as a system (github.com/ServerlessLLM/ServerlessLLM). Engines ship related features: vLLM sleep mode switches models 18x to 200x faster than a full reload (R09:L36), and SGLang has sub-second engine restart through a weight cache daemon (R09:L91).

## Sources
- R09:L24, R09:L52, R09:L36, R09:L91
- https://arxiv.org/html/2401.14351 (abstract, Sec. 1, 7.1); venue from the arXiv comment and from the OSDI 24 citation in arXiv 2509.06261
