# Sarathi: SARATHI: Efficient LLM Inference by Piggybacking Decodes with Chunked Prefills
- agrawal2023sarathi / chunked-prefill / 2023 / arXiv

## Problem
Prefill fills GPU compute even at small batch sizes. Decode makes one token per request per step and leaves compute unused. Prefill and decode steps also take very different times, which causes pipeline bubbles when the model is split across GPUs with pipeline parallelism.

## Mechanism
Chunked prefill splits one prompt's prefill into equal-size chunks. Decode-maximal batching builds each batch from one prefill chunk and fills the remaining slots with decode requests. The prefill chunk uses the compute and the decode requests "piggyback" at low added cost. Uniform batches also shrink pipeline bubbles.

## Step budget part
Requests sharing one decode step (batch size). Decode tokens ride in a step whose compute is already filled by a prefill chunk.

## Evaluated under
- Hardware and models: LLaMA-13B on 1 A6000 (48 GB), LLaMA-33B on 1 A100 (80 GB), both real runs. GPT-3 on 64 A100 in profile-driven simulation with pipeline parallelism.
- Implementation: nanoGPT codebase with xformers attention.
- Workload: synthetic. Every request in a batch has the same prefill and decode token counts. Sequence lengths up to 3K, prefill:decode ratio (P:D) from 1 to 200, chunk sizes such as 128, 256, 512, batch sizes up to what fits (for example batch 18).
- SLO: none. Metric is decode throughput and end-to-end throughput.
- Baselines: prefill-only and decode-only batches (as FasterTransformer runs); Orca iteration-level scheduling in best case and worst case.

## Results
- LLaMA-13B on A6000: up to 10x decode throughput and up to 1.33x end-to-end throughput.
- LLaMA-33B on A100: up to 4.25x decode throughput and 1.25x end-to-end throughput.
- GPT-3 with pipeline parallelism (simulated): 6.29x fewer bubbles and 1.91x end-to-end throughput.
- Against Orca best case: Sarathi with chunk size 512 peaks at 1.23x over the baseline, Orca best case peaks at 1.11x.
- The paper notes that end-to-end savings are "in the order of 25%" even though decode efficiency improves by up to 10x.

## Limits
Stated in Sec. 6:
- Throughput only. Latency, queueing delay and fairness need new scheduling policies.
- Each request in a batch has the same prefill and decode token counts (except in simulation).
- Sequence lengths up to 3K and P:D of 1 to 200 only. Very long sequences may bring new problems because attention cost grows quadratically.

## Stated future work
"we leave it to future work to explore how to pick an optimal chunk size as it depends on several factors like the hardware, model characteristics, sequence length, and the composition of prefill-decode tokens."

## Engine support
merged in vLLM. Chunked prefill is the default in vLLM V1 (R04:L216). SGLang also has chunked prefill (R09:L118 uses it as the baseline; R05:L97 names "mixed chunked prefill").

## Sources
- R04:L216, R09:L118, R05:L97
- https://arxiv.org/html/2308.16369 (abstract, Sec. 4.5, 5, 5.2, 5.3, 6)
- Not in pool. BibTeX from the arXiv API.
