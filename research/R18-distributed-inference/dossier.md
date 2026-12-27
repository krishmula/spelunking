# Can lost prefix reuse change the best way to split attention?

26 December 2026 · R18-C1 · MEASURE-FIRST · Low confidence in a distinct public gap

## Record and scope

R18, T-08 distributed inference and parallelism. [Constraints](constraints.md) records all 24 lenses, [prior work](prior.md) the earlier R and E records. The [map](landscape.md), [synthesis](synthesis.md) and [coverage](coverage.md) are independent deliverables. No thesis winner yet.

## Summary

Sharding a long history across GPUs can fit more requests. It can also force a returning request to repeat part of a previously processed prompt. The useful question is whether that extra work changes which layout serves the most requests on time. Start with a public trace screen before spending GPU time. The rounding rule is known [L69][L74]. Only its incremental value for a deployment decision is in contention.

## Research question

Can prefix length measured in eligible 16-token units reduce held-out regret in selecting decode context parallelism (DCP) degree on a fixed tensor group over calibrated capacity, load, length and coarse-reuse baselines, after tuning legal page sizes and preserving accuracy and latency targets? If a deterministic rounded-hit baseline captures the gain, a more complex selector fails.

## Background

An attention layer uses earlier keys and values. When ranks duplicate heads, DCP can put distinct time ranges in that space [L36]. On a single sharded cache group, ranks coordinate a logical page across their physical pages [L69][L414]. A later request reuses a matching complete prefix and recomputes the remainder [L34]. A hybrid manager can follow different rules [L21]. The model, positions, tenant and cache identity must agree.

## What prior work already answers

|Work|Established|Residual question|
|---|---|---|
|vLLM and TensorRT-LLM [L69][L61][L83]|Whole logical blocks on specific paths|How often is the lost unit decisive?|
|Partial hits and implementation proposals [L21][L72][L74]|Finer reuse and the rounding bound already exist|Can a supported simpler path erase the effect?|
|Vertumnus [L44] and EvoDP [L40]|Prefix, load and capacity affect prefill CP and decode rank decisions|Does fine alignment add information for fixed-group decode degree?|
|PrefixBench [L411] and PrefixSim [L48][L64]|Aligned page sweep and trace-driven eviction|Do unaligned production prefixes change the winner after tuning?|

## The gap

The reviewed evidence did not establish a repeatable layout reversal caused by prefix rounding under equal hardware and tuned legal blocks. Without a reversal or measurable regret, a cache accounting detail does not justify a planner.

## Why now

Production engines document the mechanism [L61][L69]. Public data now include ordered 16-token identities [L66]. Mooncake's 512-token hashes [L32] cannot recover those boundaries.

## Hypotheses

1. Repeated short extensions to long shared histories can pay a meaningful prefill cost despite little lost capacity.
2. At high load extra capacity may dominate. Long outputs dilute a one-time loss. A legal smaller page may eliminate it.
3. Once eligible base-block counts are observed, a calibrated deterministic rule may suffice. Exact sub-block tokens cannot improve the rounding calculation itself.

## Evidence against

For physical page B and degree d, at identical residency at most (d−1)B eligible positions are lost directly [L74]. With B=16 and d=2 that is 16. The PrefixBench comparison [L411] uses 4096, aligned at all its tested sizes. It cannot resolve the unaligned question. Two reviewers would reject a general predictor already. [Review record](pass2/review.md) explains why only the measurement remains worth screening.

## Experiments already run

None in R18. Earlier E04/E06 found that a scripted scheduling gain almost disappeared on recorded traffic. E07 exposed an attention-backend confound. See [prior work](prior.md). Neither measures this phenomenon.

## Validation plan

[Full design and gates](proposals.md). Reconstruct prior eligible matches at arrival, then bound the lost work before pricing it. Park if fewer than 1% of eligible turns differ and extra prefill attention pairs are below 1% on both traces, subject to the declared tail exception. A zero bound ends the study. Require at least a five-point lower confidence bound on paired regret improvement on two held-out workloads for GO. Stop below two points at the upper bound or if a simple rule matches within one. These are proposed heuristics.

## Compute requirements

Local M5, 16 GiB, for streaming metadata. Two connected GPUs for an MLA pilot, eight for a useful GQA comparison [L400][L401][L413]. Plan 2–4 GPU-hours for compatibility and about 80 for a limited evaluation before repeats beyond the initial design. No confirmed allocation or token-bearing sessions. Confirm legal backend and trace permissions before a hardware request.

## Learning before implementation

Use [reading order](reading.md) steps 1–4 and 7. Distinguish logical page, hash resolution, eligible match, paid tiles and original arrival. It remains uncertain whether a lost suffix consumes an extra kernel tile or changes only accounting.

## Evaluation plan

Compare fixed and native capacity, matched arrivals and live sessions. Include minimum legal page, largest valid degree [L404], calibrated per-degree lookup, direct rounding and a tuned replica plan. Count unique on-time requests, tails, paid work, queue, memory, energy, fairness and equivalence. No future hits as input. Keep a separate held-out workload for transfer.

## Plan

One month for the veto, second month for calibration if justified, then baseline and held-out validation. Expand to a second backend only if the initial evidence clears the gates. [Detailed proposals](proposals.md) include the timeline, scale and negative outcomes.

## Risks and threats

The feature could become obsolete [L74]. Small pages may suffice. Hardware and trace access remain uncertain. This narrow measurement has a lower novelty assessment than the earlier [R17 shortlist](../R17-distributed-parallelism/proposals.md).

## Candidates considered

C2 has greater potential impact but weaker feasibility. First prove that expert copies survive node loss and that overlapped host recovery [L60][L415] still leaves a critical transfer. C3–C15 failed as stated. [Full decisions](candidates.md) and [log](decisions.tsv).

## References

See the linked primary sources below. Author names and posting dates are from the accessed records.

- [L21] [Internal DCP Prefix Hits - vLLM TorchTPU](https://docs.vllm.ai/projects/vllm-torchtpu/en/latest/developers_guide/internal_dcp_fine_prefix/). vLLM.
- [L32] [Mooncake/FAST25-release/README.md at main](https://github.com/kvcache-ai/Mooncake/blob/main/FAST25-release/README.md). GitHub.
- [L34] [Automatic Prefix Caching - vLLM](https://docs.vllm.ai/en/stable/features/automatic_prefix_caching/). vLLM.
- [L36] [Efficient Decode Context Parallelism with vLLM for Long Context Workloads](https://raw.githubusercontent.com/vllm-project/vllm-project.github.io/main/_posts/2026-08-07-decode-context-parallelism.md). vLLM 2026.
- [L40] [EvoDP: Capacity- and Prefix-Aware Decode Rank Scheduling for Disaggregated LLM Serving](https://arxiv.org/abs/2612.26085). Chen, Zuxi / Zhao, Yuhuan / Zhou, Mo / Liang, Jiawei / Chen, Yiting / Wang, Zibo / Wang, Zhibin / Zhong, Sheng / Tian, Chen. arXiv 2026.
- [L44] [Adaptive Context Parallelism for Production LLM Serving](https://arxiv.org/abs/2609.04774). Guo, Jiarui / Wang, Rongle / Huang, Peijun / Lv, Zongwei / Wang, Ziqing / Liu, Kan / Lan, Tao / Qu, Lin / Wang, Xiaolin / Yang, Tong. arXiv 2026.
- [L48] [When Fancy Eviction Fails: Rethinking Cache Replacement For LLM Prefix Reuse](https://arxiv.org/abs/2609.28870). Liu, Yiyu / Yu, Minlan / Yang, Juncheng. arXiv 2026.
- [L60] [Balancing and Beyond: Communication-Centric Optimizations in Expert Parallelism](https://ennanzhai.github.io/pub/sigcomm26-acclep.pdf). Jiamin Cao, Qingxu Li, Yaozhong Liu, Jiaqi Gao, Yan Zhang, Shangfeng Shi, Zian Chen, Yizhi Wang, Jun Zhang, Kunling He, Ennan Zhai, Jianbo Dong, Binzhang Fu, Dennis Cai. SIGCOMM 2026.
- [L61] [Helix Parallelism · TensorRT LLM](https://nvidia.github.io/TensorRT-LLM/1.4.0rc7/features/helix.html). TensorRT-LLM.
- [L64] [PrefixSim](https://raw.githubusercontent.com/cacheMon/PrefixSim/main/README.md). GitHub.
- [L66] [LLM Prefix-Cache Block Traces](https://huggingface.co/datasets/harvardMadsys/2026_prefixcache/raw/main/README.md). Hugging Face.
- [L69] [Context Parallelism Architecture](https://raw.githubusercontent.com/vllm-project/vllm/main/docs/design/context_parallel.md). GitHub.
- [L72] [ROCmDSparkDCP Serve prefix cache hits under DCP for Kimi-K3 by YukioZzz](https://github.com/vllm-project/vllm/issues/53598). GitHub.
- [L74] [Feature: Partial hash hits when the DCP split lives inside the KV cache spec](https://github.com/vllm-project/vllm/issues/71725). GitHub.
- [L83] [Helix Parallelism](https://raw.githubusercontent.com/NVIDIA/TensorRT-LLM/main/docs/source/features/helix.md). GitHub.
- [L400] [DeepSeek-V2-Lite-Chat config.json](https://huggingface.co/deepseek-ai/DeepSeek-V2-Lite-Chat/raw/main/config.json). Hugging Face.
- [L401] [Qwen3-Coder-30B-A3B-Instruct config.json](https://huggingface.co/Qwen/Qwen3-Coder-30B-A3B-Instruct/raw/main/config.json). Hugging Face.
- [L404] [Bug: RFE Decode context parallelism: fail-fast with the valid DCP set, or support `--decode-context-parallel-size auto`](https://github.com/vllm-project/vllm/issues/64938). GitHub.
- [L411] [PrefixBench-H100: Characterizing Prefix Reuse and Time-to-First-Token in H100 LLM Serving](https://arxiv.org/pdf/2609.19657). Omkar Shewale, Deepak Kumar, Divakar Kumar Yadav. arXiv 2026.
- [L413] [Introduction to NVIDIA DGX H100/H200 Systems](https://docs.nvidia.com/dgx/dgxh100-user-guide/introduction-to-dgxh100.html). NVIDIA.
- [L414] [kv_cache_coordinator.py](https://raw.githubusercontent.com/vllm-project/vllm/main/vllm/v1/core/kv_cache_coordinator.py). GitHub.
- [L415] [expert_backup_manager.py](https://raw.githubusercontent.com/sgl-project/sglang/main/python/sglang/srt/elastic_ep/expert_backup_manager.py). GitHub.
