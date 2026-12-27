# R17 frontier: slice `adapt` (changing parallelism while serving)

## 1. Taxonomy

**A. Add or remove whole replicas (autoscaling).** Assumes instances are independent and the cost is cold start. Cost: weight load plus runtime init plus graph capture. Policy work: Chiron (2501.08090), TokenScale (2512.03416), lookahead scaling (2609.20874). Data-plane work: ServerlessLLM (2401.14351), BlitzScale (2412.17246), λScale (2502.09922), HydraServe (2502.15524), PipeBoost (2503.17707). Focus moved from faster weight loading to serving before loading finishes, then to graph capture and runtime state (2604.06664, 2610.18451).

**B. Move live requests between replicas.** Llumnix (2406.03243) copies KV while decoding, so downtime is constant. Portix (2612.31839) reduces handoff time. Both keep the layout fixed.

**C. Resize one instance in place.** Elastic EP: ElasticMoE (2510.02613), FastEEP (2610.18451), vLLM and SGLang engine work (vLLM blog, SGLang blogs). Assumes membership can be a mutable runtime object, and keeps TP fixed or the maximum topology preallocated. Emerging, with engine support in 2026.

**D. Switch layout in place.** TP↔EP: Moebius (2606.26607). TP↔SP: Arctic Shift Parallelism (2507.11830). Prefill↔decode layouts: Seesaw (2503.06433). Elastic DoP: LoongServe (2404.09526). Re-sharded TP degree, energy-driven: DynamoLLM (2408.00741). Assumption: both layouts' state can coexist or be moved faster than the gain. Emerging.

**E. Survive loss.** KV state: DéjàVu (2403.01876), GhostServe (2605.00831), FailSafe (2511.14116), LUMEN (2606.17787), Concordia (2606.23521). Capacity: KevlarFlow (2601.22438), EEP (2605.10670), SGLang Elastic EP. Spot: SpotServe (2311.15566), ShuntServe (2606.18600). SpotServe-style reparallelization has had little follow-up on modern GPUs or MoE.

**Neglected:** a controller that decides when to switch from a real trace and a measured switch cost; gray failures; the memory cost of reserving a maximum topology.

## 2. Answers with numbers

**Cost per reconfiguration (seconds, bytes, lost requests).**
- Full restart of a 16-GPU MoE rank set: 126-293 s; weight load is only 10 s of 126 s (2610.18451). Restart baseline in EP failure: 348 s (2605.10670).
- vLLM Elastic EP, blocking: 36.4-92.0 s (2610.18451); 99.62 s downtime on 16→20 GPUs, GB200 (vLLM blog). With async prep plus NIXL EP and graph reuse: 0.82 s and 1.96 s downtime, but 92.34 s total scale-up time (vLLM blog).
- FastEEP: 4.2-13.4 s; zero-output windows 4.2 s and 7.3 s vs 31 s and 44 s for Elastic EP (2610.18451).
- TP↔EP switch, one 8×H200 node: 215-434 ms; expert reshard 152 ms (2606.26607). KV moves by head between decode steps; no request dropped.
- TP re-shard from NVLink: about 50-100 ms of weight transfer on H100 (2408.00741), versus 1-2 min with stop and reload.
- KV live migration: 20-30 ms downtime regardless of length up to 8k (2406.03243), but a 32K-context 70B migration takes 16.7 s to complete (2612.31839).
- Cold scale-out: Llama-70B from SSD over 30 s; over 1 Gbps over 18 min (2502.09922). ElasticMoE reports up to ~9x lower scale-up latency on Ascend (2510.02613).
- Lost requests: EEP fails in-flight requests and the client retries (2605.10670). Moebius and Llumnix preserve them. SpotServe commits progress per token inside the 30 s spot grace period (2311.15566).

**Break-even.** No source publishes a general formula. Moebius states a switch pays only when it costs less than the work it saves; 93-133 s restarts would make four switches in a 375 s trace "net-negative" (2606.26607). DynamoLLM stores measured costs in an Overhead Table and reconfigures only when energy savings exceed them, at 5-minute (TP) and 30-minute (instances) epochs (2408.00741). BlitzScale gives a bandwidth bar: 220 Gbps per GPU keeps SLO violations under 60% for a 72B model, 576 Gbps for a 500 ms stop (2412.17246). Lookahead over a 2-10 min startup cuts violations from 53% to 0.5% in simulation (2609.20874).

**How often workloads shift.** Production traces show diurnal swings and changing burstiness over 5-minute windows (2505.09999). FastEEP cites BurstGPT for 59% empty ten-second windows and a 25x median-to-p99 swing (2610.18451); I did not find those two numbers in the BurstGPT text (2401.17644). The TP/EP crossover at batch 128-256 is crossed several times in a 375 s synthetic bursty trace (2606.26607). No source I read measures dwell time per regime on a production trace.

**KV reshaping between layouts.** Moebius repartitions KV by head with fused peer-to-peer kernels; when KV heads are fewer than ranks, TP replicates heads and holds less KV (4 KV heads on 8 ranks halves TP capacity), so it switches to TP only if live KV fits (2606.26607). Arctic avoids movement because KV layout is invariant when SP×TP=P, and says TP↔DP layouts are incompatible (2507.11830). Seesaw swaps KV through CPU shared memory (2503.06433). LoongServe writes KV to the final owner during prefill and uses multi-master decode, because migrating a 1M-token request takes seconds (2404.09526). ElasticMoE keeps TP fixed so KV layout stays valid and lists TP change as open (2510.02613).

**In-flight requests on rank failure.**
- EP: failed and retried by client (2605.10670). SGLang's blog reports 6.2-6.8 s interruption for 1 to 16 failed ranks of 32 (SGLang blog).
- TP: KV of the lost shard is gone. Recompute 22 s; host backup 530 ms; plus on-demand weights 120 ms (2511.14116).
- PP: replication to a neighbor gives 1.91x to 1.24x latency effect per failure (2403.01876); rerouting plus replication cut MTTR from ~10 min to ~30 s (2601.22438).
- Replica level: a single worker failure raised mean TTFT 4.0x and TPOT 1.6x across survivors although only 2.7% of requests were on the failed worker (2606.17787).

## 3. Contradictions

1. **What dominates reconfiguration.** FastEEP: weights are 10 s of 126 s, graphs and init dominate (2610.18451); Foundry agrees (2604.06664). BlitzScale and λScale: weight bandwidth dominates (2412.17246, 2502.09922). Difference: SSD/host cold start versus RDMA-from-peer with a running instance.
2. **vLLM Elastic EP cost.** 36-92 s and 31-44 s outage (2610.18451) versus 0.82 s downtime (vLLM blog). Difference: GB200, newer NIXL EP, preparation moved to background; the blog's total scale-up still takes 92 s.
3. **Is switching layouts viable?** Arctic calls TP↔DP switching "not viable" (2507.11830). Moebius and DynamoLLM do TP/EP and TP re-shard in 50-434 ms (2606.26607, 2408.00741). Difference: Arctic's claim is an assertion; the others measured on NVLink nodes with weights movable in the background or a resident second layout.
4. **Request fate.** Preserved (2606.26607, 2406.03243) versus failed (2605.10670). Planned switches can drain at a step boundary; failures cannot.

## 4. Gap leads

1. **Does a trace-driven break-even exist?** Given a switch cost and per-regime gain, what dwell time makes Moebius-style switching pay on ServeGen/BurstGPT-like traces? Evidence: 2606.26607, 2408.00741, 2505.09999. Class H. Closest: Moebius's single 375 s synthetic trace. Killed if regime dwell times are always far longer than switch cost or if the best static layout is within a few percent.
2. **Cross-node TP↔EP switching.** Does the 215-434 ms switch survive a 400 Gbps RoCE hop? Evidence: 2606.26607 (§7 future work), 2605.10670 (cluster). Class B. Killed if the collective fallback costs under about 2 s.
3. **Request outcome after EP rank loss with KV backup.** Combine host KV backup (2511.14116, 2605.00831) with EP repair (2605.10670). Class D. EEP fails in-flight work and reports no retry tail latency. Killed if DP-attention KV loss is small.
4. **KV reshaping when TP degree changes under live load on current GPUs.** Evidence: 2510.02613 (open problem), 2408.00741 (drains). Class C. Closest: Seesaw (offline), Moebius (TP↔EP only). Killed if drain-and-reload stays under SLO budget.
5. **EP-size controller.** FastEEP shows no single EP is best (up to 2.30x at concurrency 256) but evaluates no policy (2610.18451). Class D. Killed if a fixed mid-size EP is within 10% of the oracle on traces.
6. **Lead time versus downtime.** vLLM hides downtime behind 92 s of preparation; combine with lookahead scaling (2609.20874). Class D. Killed if forecast error exceeds preparation time at realistic burst rates.
7. **Memory tax of elasticity.** `max_ep_size` and max-world buffers cut KV capacity (SGLang scaling blog; 2610.18451 Fig.8). Class K. Killed if the loss is under 2% of KV.
8. **Reliability-aware EP width.** Failure blast radius grows with EP size (SGLang blog), while wide EP helps cost. Optimal width given MTBF and a 6-11 s repair? Class C. Killed if repair cost is negligible against failure rate.
9. **Gray failures in EP.** EEP excludes slowdowns (2605.10670). Class L. Killed if timeout detection already catches them.
10. **Spot plus parallelism on modern hardware.** SpotServe (T4, 2023) has no MoE or NVLink successor in what I read; ShuntServe is heterogeneous (2606.18600). Class I. Killed if instance-level migration alone suffices.

## 5. Coverage

`search.py adapt` queries that returned results: `"dynamic parallelism" inference`; `"elastic" "expert parallelism"`; `"live migration" LLM`; `"fault tolerance" LLM serving`; `"autoscaling" LLM`; `"weight loading" LLM serving`; `"elastic" LLM serving`; `"resharding" LLM`; two more on MoE faults and sequence parallelism. Queries that returned nothing or timed out under shared rate limits: `"spot" LLM inference`, `"KV cache" migration`, `"model loading" cold start LLM`, `"elastic" "tensor parallel"`, `"shift parallelism"`, `"parallelism" "reconfiguration" LLM`, adaptive TP degree, `"resharding" inference`. Web searches: vLLM Elastic EP, SGLang partial failure, ServeGen.

Not read in full: vLLM May 2026 Elastic EP post (fetched, not read), GitHub issues and PRs (titles only), OpScale (2608.13499), Rimuru (2610.40305), Shift Parallelism full paper, GhostServe and Concordia beyond abstracts, 2608.13573 (fetched, unread). Some screen records say "not listed in header" for authors.
