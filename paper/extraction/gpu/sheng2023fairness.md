# VTC: Fairness in Serving Large Language Models
- sheng2023fairness / scheduling / 2023 / arXiv

## Problem
Services use per-client request rate limits so no client can fill the queue. That leaves the GPU underused when there is spare capacity and it treats short and long requests the same. Classic fair queueing does not fit because output length is unknown and requests are batched together on the GPU.

## Mechanism
Fairness is defined by a cost function over prompt and output tokens processed. The Virtual Token Counter (VTC) keeps one counter per client, serves the client with the lowest counter, and lifts the counter of a client that rejoins after being idle. It sits on continuous batching and is work-conserving. Variants: weighted VTC and VTC with length prediction.

## Step budget part
Requests sharing one decode step (batch size). It decides whose requests fill the batch, and keeps the batch full where a rate limit would leave slots empty.

## Evaluated under
- Hardware and models: Llama-2-7b on 1 A10G (24 GB) with a KV memory pool of 10,000 tokens. Ablation: Llama-2-13b on 1 A100 (80 GB) with pools of 35,000 and 65,000 tokens.
- Implementation: about 100 lines on S-LoRA (LightLLM base) with continuous batching and PagedAttention at block size 1.
- Workload: synthetic clients (for example 90 and 180 requests per minute, ON/OFF patterns, Poisson arrivals with varied lengths). Real: LMSYS Chatbot Arena trace with 27 clients, 10 minutes, 210 requests per minute.
- SLO: none. Metric is the difference in service received between clients.
- Baselines: FCFS, request-per-minute limit (RPM), Least Counter First (LCF).

## Results
- Proof: the service difference between two backlogged clients is bounded, with a tight 2x upper bound.
- In experiments the baselines break down under some condition each, and VTC stays fair (no single headline number in the abstract).

## Limits
- No preemption: a request leaves the batch only at EOS or the maximum output length.
- Fairness is over token service, not KV memory or prefix-cache use; no adversarial clients (R01:L63).
- Small single-GPU setups only.

## Stated future work
"we leave an investigation on preemption as an orthogonal future work."

## Engine support
research code only (github.com/Ying1123/VTC-artifact, built on S-LoRA). No ledger row shows VTC in vLLM or SGLang. The paper notes FCFS is the default in vLLM and Hugging Face TGI.

## Sources
- R01:L63
- https://arxiv.org/html/2401.00588 (abstract, Sec. 1, 5.1, 5.3)
