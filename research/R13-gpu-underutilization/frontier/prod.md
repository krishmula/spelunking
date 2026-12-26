# R13 · T-04 · Production implementations

**Idle capacity matters when ready requests wait for a resource that could serve them.** The strongest counterexample to optimizing overlap alone comes from vLLM. In an eager DeepSeek-V2-Lite prototype, dual batch overlap hid 69.5% of all-to-all communication, up from 11.4%. Large-prefill throughput rose 4.6%, yet decode slowed by a factor of 2.25. GPU work occupied only 11.8 ms of a 55.6 ms decode step. Splitting the batch doubled CPU launch work on the critical path. Graph replay could change the result [U5]. This is one prototype, with no fleet prevalence estimate.

## Where serving loses capacity

**Host delays and trace errors.** A 2024 vLLM RFC reported 5 to 13 ms gaps waiting on CPU work [U1]. The current runner design already prepares the next step during GPU execution [U2]. In SGLang, a GLM-5.1 speculative verification report separates long host calls from gaps inside replay [U14]. A TensorRT-LLM reporter on H100 revised GPU busy time from about 35% to 86.5% after including graph replays [U17]. Count the union of GPU activity across streams, including replay exactly once. Then check what was queued during gaps. Even a correct busy fraction includes padding and redundant work.

**Memory competes with launch savings.** NVIDIA reports a 4% end-to-end effect from its overlap scheduler on DeepSeek-R1 on Blackwell [U16]. In a separate TensorRT-LLM study, tightening graph spacing from 64 to 8 cost DeepSeek-V3.2 4.86 GB for 210 additional graphs, cut KV capacity 17.2% and reduced throughput by up to 5% near 500 simultaneous requests [U15]. vLLM already offers an admission watermark, disabled by default, to reduce repeated preemption [U3]. llama.cpp explicitly tracks slots preempted under KV pressure [U26]. Capacity reserved for graphs or future KV growth changes which requests can run.

**Placement constrains usable batch size.** A llama.cpp discussion explains why layer splitting can leave GPUs waiting at batch 1 [U23]. Compatible adapter configurations limit which slots can share a forward pass [U24]. A separate issue reports repeated prefill when a matching checkpoint resides on another slot [U25]. Moving work to an available slot can therefore lose prefix reuse. The issue establishes a reported case only. For MoE, vLLM already periodically redistributes experts [U6] and commits updated maps per layer in its asynchronous path [U7]. Dual batch overlap requires every rank to agree and pads to the largest rank [U4]. Expert balance and eligibility for overlap are separate constraints.

**Disaggregation shifts waiting between pools.** SGLang merged pipeline parallelism [U10] and disaggregated prefill with pipeline parallelism [U11]. A later RFC identifies a remaining delay while later stages wait for the result before sending final KV pages. Its proposed early send depends on page deduplication, transfer events and correct auxiliary state ordering [U12]. Another RFC reports 5.04% and 6.28% higher input throughput with HiCache and Mooncake respectively in two local runs per setting at 20 simultaneous requests. P99 gains were inconsistent [U13]. Neither RFC establishes release adoption.

**Borrowing capacity depends on load.** Dynamo already offers scaling based on queue depth and KV pressure [U18]. Its hybrid prefill proposal routes overflow decode to prefill GPUs. The author's follow-up at a fill ratio of 0.8 reports parity at low load and benefit only under decode saturation [U19]. This is directly relevant prior work for overflow routing. It leaves open the cost to new prefill arrivals while long decodes occupy borrowed capacity. The proposal's utilization estimates do not establish how often both conditions coincide in production.

**Interruptions and capacity limits.** A Dynamo deployment reported prefill pauses and queue growth when decode nodes joined or left [U21]. The attributed leak remains a reporter diagnosis. Dynamo documents optional retry after interruption, disabled by default [U20]. That establishes recovery support, leaving proactive live movement of resident KV unverified. vLLM level 1 sleep discards KV [U9]. Expert failure recovery [U8] and Dynamo graph-wide power authorization [U22] are proposals. An apparently idle replica may lack power headroom or usable state.

## Coverage and limits

All 17 catalog lenses were screened. The ledger maps each source to lenses because no candidate IDs were supplied. L-01 and L-03 cover checkpoint locality and preemption. L-04, L-05, L-06, L-10, L-13 and L-16 have implementation and workload evidence. L-08 covers speculative verification. L-11 covers adapter compatibility only. L-12 covers mapping and KV handoff ordering. L-14 and L-15 cover recovery and membership changes. Evidence is indirect for L-02 (reactive retry), L-07 (reservations without lease expiry) and L-09 (overflow routing without stealing in-flight work). L-17 has a power budget proposal only.

For a serving claim, pair useful output throughput and TTFT/TPOT tails with queued compatible work, KV headroom, graph padding and per-rank timelines. Compare matched arrival patterns and model versions. The opened sources do not support a common idle percentage or a cross-engine performance ranking.

Read 2026-12-25. Issue dates refer to opening, PRs to the year shown on the PR. Undated code and documentation follow moving branches. Merged code establishes integration, with no inference about deployment share. No experiments or prior R or E records were used.

## Search queries

- `site:github.com/vllm-project/vllm async scheduling bubbles RFC GPU idle`
- `site:github.com/vllm-project/vllm dual batch overlap performance regression microbatch`
- `site:github.com/sgl-project/sglang overlap scheduler bubble performance slowdown`
- `site:github.com/NVIDIA/TensorRT-LLM CUDA graph padding performance batch idle scheduler`
- `site:github.com/ai-dynamo/dynamo disaggregated prefill decode idle load imbalance RFC`
- `site:github.com/ggml-org/llama.cpp/discussions low GPU utilization parallel batching server`
- `site:github.com/vllm-project/vllm expert load balancing redundant experts performance PR`
- `site:github.com/sgl-project/sglang pipeline parallel bubbles dynamic chunking PR`
- `site:github.com/vllm-project/vllm/pull enable async scheduling by default merged`
- `site:github.com/ai-dynamo/dynamo/pull hybrid overflow prefill merged`
- `site:github.com/vllm-project/vllm sleep mode wake up checkpoint weights gpu memory preemption`
- `site:github.com/ai-dynamo/dynamo GPU power cap idle scaling down KV migration lease admission`
- `site:github.com/ggml-org/llama.cpp server continuous batching slot checkpoint cache prompt processing`
- `site:github.com/ai-dynamo/dynamo live migration inflight request draining KV resumption failover`

Followed SGLang roadmap links to PRs 5724 and 8846 and opened raw code for vLLM scheduling, expert placement and llama.cpp slot state.

[U1]: https://github.com/vllm-project/vllm/issues/6854
[U2]: https://github.com/vllm-project/vllm/blob/main/docs/design/model_runner_v2.md
[U3]: https://raw.githubusercontent.com/vllm-project/vllm/main/vllm/config/scheduler.py
[U4]: https://github.com/vllm-project/vllm/blob/main/docs/design/dbo.md
[U5]: https://github.com/vllm-project/vllm/issues/50738
[U6]: https://github.com/vllm-project/vllm/blob/main/docs/serving/expert_parallel_deployment.md
[U7]: https://raw.githubusercontent.com/vllm-project/vllm/main/vllm/distributed/eplb/eplb_state.py
[U8]: https://github.com/vllm-project/vllm/issues/27774
[U9]: https://github.com/vllm-project/vllm/blob/main/docs/features/sleep_mode.md
[U10]: https://github.com/sgl-project/sglang/pull/5724
[U11]: https://github.com/sgl-project/sglang/pull/8846
[U12]: https://github.com/sgl-project/sglang/issues/45527
[U13]: https://github.com/sgl-project/sglang/issues/44721
[U14]: https://github.com/sgl-project/sglang/issues/29960
[U15]: https://github.com/NVIDIA/TensorRT-LLM/blob/main/docs/source/blogs/tech_blog/blog20_Tuning_CUDA_Graph_Batch_Sizes_for_Higher_Output_Throughput.md
[U16]: https://github.com/NVIDIA/TensorRT-LLM/blob/main/docs/source/blogs/tech_blog/blog03_Optimizing_DeepSeek_R1_Throughput_on_NVIDIA_Blackwell_GPUs.md
[U17]: https://github.com/NVIDIA/TensorRT-LLM/issues/16976
[U18]: https://github.com/ai-dynamo/dynamo/blob/main/docs/fern/pages/reference/components/planner-configuration.mdx
[U19]: https://github.com/ai-dynamo/dynamo/issues/9474
[U20]: https://github.com/ai-dynamo/dynamo/blob/main/docs/fern/pages/kubernetes/fault-tolerance/request-migration.md
[U21]: https://github.com/ai-dynamo/dynamo/issues/6071
[U22]: https://github.com/ai-dynamo/dynamo/issues/13255
[U23]: https://github.com/ggml-org/llama.cpp/discussions/31301
[U24]: https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README-dev.md
[U25]: https://github.com/ggml-org/llama.cpp/issues/22942
[U26]: https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/server-context.cpp
