# Continuum: Continuum: Efficient and Robust Multi-Turn LLM Agent Scheduling with KV Cache Time-to-Live
- li2025continuum / scheduling / 2025 / arXiv

## Problem
Engines evict a finished request's KV cache when other requests wait. Agents alternate LLM calls with tool calls, so each tool call ends a request and the agent's KV is evicted during the pause. The next turn must recompute or reload it and queue again. Tool call times vary, so a fixed rule is fragile.

## Mechanism
For a request that ends in a tool call, the engine pins its KV cache in GPU memory with a time-to-live (TTL). The TTL is set from the cost to reload or recompute and the queueing delay that eviction would cause. When the TTL ends, the KV can be evicted. Queue order is FCFS by agent program, not by request. Built on vLLM with a tool call handler.

## Step budget part
Idle time. It trades idle KV memory during a tool pause for less waiting and less repeated prefill on the next turn.

## Evaluated under
- Hardware: A100-SXM (Runpod), H100, and B200 servers. An 8 H100 node for a reinforcement-learning rollout test.
- Models: Llama-3.1-8B, Llama-3.1-70B, Gemma-3-12B; GLM-4.5 355B in the abstract.
- Workload: agent traces collected with GPT-5 on SWE-Bench (mini-swe-agent) and BFCL V4 web search (scaled by 0.4), plus OpenHands on multi-SWE-bench. Poisson arrivals of agent programs.
- SLO: none. Metric is job completion time of the whole agent program, and throughput.
- Baselines: vLLM 0.10.2 defaults (chunk size 2048), and vLLM with LMCache 0.3.7 offloading to CPU DRAM (100 GB for A100, 200 GB per GPU for H100 and B200).

## Results
- Average job completion time better by over 8x (abstract); up to 8.18x in latency and throughput in the body.
- Across three hardware and model setups: delay lower by 1.12x to 3.66x and throughput higher by 1.10x to 3.22x.

## Limits
- Optimizes job completion time, not GPU use; pinned KV is idle memory on purpose (R09:L31).
- Robustness is to noise in tool call time, not to agent and non-agent tenants competing for KV (R01:L225).
- TTL is tuned for datacenter GPUs; small-memory devices are not covered (R03:L40, R03:L169).

## Stated future work
not found

## Engine support
research code only (github.com/Hanchenli/vllm-continuum, a vLLM fork). SGLang has an open RFC to pass workflow metadata and TTL into its cache eviction (R03:L164).

## Sources
- R01:L225, R03:L40, R03:L169, R09:L31, R03:L164
- https://arxiv.org/html/2511.02230 (abstract, Sec. 1, 5.3, 6.1, 9)
